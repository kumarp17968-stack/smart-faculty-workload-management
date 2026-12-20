from datetime import date

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]

def generate_timetable(conn, periods_per_day=6, class_name="CSE"):
    """
    Simple constraint-aware MVP scheduler.
    Priority: earliest deadline, then most remaining syllabus periods.
    It respects faculty subject eligibility, availability (when rows exist),
    faculty weekly maximum, faculty slot clashes, and class slot clashes.
    """
    cur = conn.cursor(dictionary=True)
    cur.execute("DELETE FROM timetable_slots WHERE class_name=%s", (class_name,))

    cur.execute("""
        SELECT s.id, s.name, s.weekly_periods, s.deadline,
               COALESCE(SUM(st.estimated_periods - st.completed_periods), 0) AS remaining
        FROM subjects s
        LEFT JOIN syllabus_topics st ON st.subject_id=s.id
        GROUP BY s.id, s.name, s.weekly_periods, s.deadline
        ORDER BY (s.deadline IS NULL), s.deadline,
                 remaining DESC, s.name
    """)
    subjects = cur.fetchall()

    cur.execute("""
        SELECT f.id, f.name, f.max_periods_per_week,
               fs.subject_id
        FROM faculty f
        JOIN faculty_subjects fs ON fs.faculty_id=f.id
        WHERE f.active=1
        ORDER BY f.id
    """)
    eligibility_rows = cur.fetchall()
    eligible = {}
    faculty = {}
    for row in eligibility_rows:
        faculty[row["id"]] = {
            "name": row["name"],
            "max": row["max_periods_per_week"]
        }
        eligible.setdefault(row["subject_id"], []).append(row["id"])

    # Include active faculty even if no subject mapping exists.
    cur.execute("SELECT id, name, max_periods_per_week FROM faculty WHERE active=1")
    for row in cur.fetchall():
        faculty.setdefault(row["id"], {"name": row["name"], "max": row["max_periods_per_week"]})

    cur.execute("SELECT faculty_id, day_name, period_no FROM faculty_availability WHERE is_available=1")
    availability_rows = cur.fetchall()
    has_availability = {}
    available_slots = set()
    for row in availability_rows:
        has_availability[row["faculty_id"]] = True
        available_slots.add((row["faculty_id"], row["day_name"], row["period_no"]))

    # If a faculty member has no availability rows, treat all slots as available
    # for easier first-time setup. Once rows exist, only marked slots are used.
    faculty_load = {fid: 0 for fid in faculty}
    used_faculty = set()
    used_class = set()
    result = []

    for subject in subjects:
        need = int(subject["weekly_periods"])
        candidates = eligible.get(subject["id"], [])
        if not candidates:
            continue
        for _ in range(need):
            placed = False
            # Lower current load first; stable tie-break by faculty id.
            candidates_sorted = sorted(candidates, key=lambda fid: (faculty_load.get(fid, 0), fid))
            for fid in candidates_sorted:
                if faculty_load[fid] >= faculty[fid]["max"]:
                    continue
                for day in DAYS:
                    for period in range(1, periods_per_day + 1):
                        slot = (day, period)
                        if (fid, day, period) in used_faculty or slot in used_class:
                            continue
                        if has_availability.get(fid) and (fid, day, period) not in available_slots:
                            continue
                        used_faculty.add((fid, day, period))
                        used_class.add(slot)
                        faculty_load[fid] += 1
                        result.append((day, period, subject["id"], fid, class_name, "Room 1"))
                        placed = True
                        break
                    if placed:
                        break
                if placed:
                    break
            if not placed:
                break

    if result:
        cur.executemany("""
            INSERT INTO timetable_slots
            (day_name, period_no, subject_id, faculty_id, class_name, room_name)
            VALUES (%s,%s,%s,%s,%s,%s)
        """, result)
    conn.commit()
    cur.close()
    return len(result)
