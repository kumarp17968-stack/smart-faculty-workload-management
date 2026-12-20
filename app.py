import os
from datetime import date
from flask import Flask, render_template, request, redirect, url_for, flash
from dotenv import load_dotenv
from db import get_connection
from scheduler import generate_timetable, DAYS

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-only-change-this-key")

@app.route("/")
def dashboard():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) AS n FROM faculty WHERE active=TRUE")
    faculty_count = cur.fetchone()["n"]
    cur.execute("SELECT COUNT(*) AS n FROM subjects")
    subject_count = cur.fetchone()["n"]
    cur.execute("""
        SELECT COUNT(*) AS total,
               COALESCE(SUM(completed_periods),0) AS completed,
               COALESCE(SUM(estimated_periods),0) AS planned
        FROM syllabus_topics
    """)
    progress = cur.fetchone()
    percent = round((progress["completed"] / progress["planned"]) * 100) if progress["planned"] else 0
    cur.execute("SELECT COUNT(*) AS n FROM timetable_slots")
    slots_count = cur.fetchone()["n"]
    cur.close(); conn.close()
    return render_template("dashboard.html", faculty_count=faculty_count,
        subject_count=subject_count, percent=percent, slots_count=slots_count)

@app.route("/faculty", methods=["GET", "POST"])
def faculty_page():
    conn = get_connection()
    cur = conn.cursor()
    if request.method == "POST":
        cur.execute("""INSERT INTO faculty (faculty_code,name,department,email,max_periods_per_week)
                       VALUES (%s,%s,%s,%s,%s)""",
                    (request.form["faculty_code"], request.form["name"],
                     request.form["department"], request.form.get("email"),
                     int(request.form.get("max_periods_per_week", 18))))
        conn.commit()
        flash("Faculty added successfully.", "success")
        cur.close(); conn.close()
        return redirect(url_for("faculty_page"))
    cur.execute("SELECT * FROM faculty ORDER BY name")
    rows = cur.fetchall()
    cur.close(); conn.close()
    return render_template("faculty.html", faculty=rows)

@app.route("/subjects", methods=["GET", "POST"])
def subjects_page():
    conn = get_connection()
    cur = conn.cursor()
    if request.method == "POST":
        cur.execute("""INSERT INTO subjects (subject_code,name,department,semester,weekly_periods,deadline)
                       VALUES (%s,%s,%s,%s,%s,%s)""",
                    (request.form["subject_code"], request.form["name"],
                     request.form["department"], int(request.form["semester"]),
                     int(request.form["weekly_periods"]), request.form.get("deadline") or None))
        conn.commit()
        flash("Subject added successfully.", "success")
        cur.close(); conn.close()
        return redirect(url_for("subjects_page"))
    cur.execute("SELECT * FROM subjects ORDER BY semester, name")
    rows = cur.fetchall()
    cur.close(); conn.close()
    return render_template("subjects.html", subjects=rows)

@app.route("/syllabus", methods=["GET", "POST"])
def syllabus_page():
    conn = get_connection()
    cur = conn.cursor()
    if request.method == "POST":
        cur.execute("""INSERT INTO syllabus_topics (subject_id,unit_no,topic_name,estimated_periods)
                       VALUES (%s,%s,%s,%s)""",
                    (int(request.form["subject_id"]), int(request.form["unit_no"]),
                     request.form["topic_name"], int(request.form["estimated_periods"])))
        conn.commit()
        flash("Syllabus topic added.", "success")
        cur.close(); conn.close()
        return redirect(url_for("syllabus_page"))
    cur.execute("SELECT id,name,subject_code FROM subjects ORDER BY name")
    subjects = cur.fetchall()
    cur.execute("""SELECT st.*, s.name AS subject_name FROM syllabus_topics st
                   JOIN subjects s ON s.id=st.subject_id ORDER BY s.name, st.unit_no, st.id""")
    topics = cur.fetchall()
    cur.close(); conn.close()
    return render_template("syllabus.html", subjects=subjects, topics=topics)

@app.route("/eligibility", methods=["GET", "POST"])
def eligibility_page():
    conn = get_connection()
    cur = conn.cursor()
    if request.method == "POST":
        fid, sid = int(request.form["faculty_id"]), int(request.form["subject_id"])
        cur.execute("INSERT INTO faculty_subjects (faculty_id,subject_id) VALUES (%s,%s) ON CONFLICT (faculty_id, subject_id) DO NOTHING", (fid,sid))
        conn.commit()
        flash("Faculty-subject eligibility saved.", "success")
        cur.close(); conn.close()
        return redirect(url_for("eligibility_page"))
    cur.execute("SELECT id,name FROM faculty WHERE active=TRUE ORDER BY name")
    faculty = cur.fetchall()
    cur.execute("SELECT id,name,subject_code FROM subjects ORDER BY name")
    subjects = cur.fetchall()
    cur.execute("""SELECT f.name AS faculty_name, s.name AS subject_name
                   FROM faculty_subjects fs JOIN faculty f ON f.id=fs.faculty_id
                   JOIN subjects s ON s.id=fs.subject_id ORDER BY f.name""")
    mappings = cur.fetchall()
    cur.close(); conn.close()
    return render_template("eligibility.html", faculty=faculty, subjects=subjects, mappings=mappings)

@app.route("/availability", methods=["GET", "POST"])
def availability_page():
    conn = get_connection()
    cur = conn.cursor()
    if request.method == "POST":
        fid = int(request.form["faculty_id"])
        cur.execute("DELETE FROM faculty_availability WHERE faculty_id=%s", (fid,))
        for day in DAYS:
            for period in range(1, 7):
                if request.form.get(f"{day}_{period}") == "on":
                    cur.execute("""INSERT INTO faculty_availability
                                   (faculty_id,day_name,period_no,is_available)
                                   VALUES (%s,%s,%s,TRUE)""", (fid,day,period))
        conn.commit()
        flash("Availability saved. Tick all periods when the faculty member is available.", "success")
        cur.close(); conn.close()
        return redirect(url_for("availability_page"))
    cur.execute("SELECT id,name FROM faculty WHERE active=TRUE ORDER BY name")
    faculty = cur.fetchall()
    cur.execute("SELECT faculty_id,day_name,period_no FROM faculty_availability WHERE is_available=TRUE")
    selected = {(r["faculty_id"],r["day_name"],r["period_no"]) for r in cur.fetchall()}
    cur.close(); conn.close()
    return render_template("availability.html", faculty=faculty, days=DAYS, selected=selected)

@app.route("/generate", methods=["POST"])
def generate():
    conn = get_connection()
    try:
        count = generate_timetable(conn, periods_per_day=6, class_name=request.form.get("class_name","CSE"))
        flash(f"Timetable generated: {count} periods allocated. Review it for any unallocated requirements.", "success")
    except Exception as exc:
        conn.rollback()
        flash(f"Could not generate timetable: {exc}", "error")
    finally:
        conn.close()
    return redirect(url_for("timetable_page"))

@app.route("/timetable")
def timetable_page():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""SELECT ts.day_name, ts.period_no, ts.class_name, ts.room_name,
                          s.name AS subject_name, f.name AS faculty_name
                   FROM timetable_slots ts JOIN subjects s ON s.id=ts.subject_id
                   JOIN faculty f ON f.id=ts.faculty_id
                   ORDER BY CASE ts.day_name WHEN 'Monday' THEN 1 WHEN 'Tuesday' THEN 2 WHEN 'Wednesday' THEN 3 WHEN 'Thursday' THEN 4 WHEN 'Friday' THEN 5 WHEN 'Saturday' THEN 6 END, ts.period_no""")
    rows = cur.fetchall()
    cur.close(); conn.close()
    timetable = {(r["day_name"],r["period_no"]): r for r in rows}
    return render_template("timetable.html", timetable=timetable, days=DAYS, periods=range(1,7))

if __name__ == "__main__":
    app.run(debug=True)
