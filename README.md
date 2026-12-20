# Smart Faculty Workload & Syllabus Management System

A Flask + MySQL MVP for faculty records, subjects, syllabus topics, faculty-subject eligibility,
faculty availability, and automatic weekly timetable generation.

## What this MVP currently does
- Add faculty members and weekly maximum teaching periods.
- Add subjects, weekly period requirements, and syllabus deadlines.
- Enter syllabus topics with estimated periods.
- Map faculty members to subjects they are eligible to teach.
- Record faculty availability by weekday and period.
- Generate a weekly class timetable while checking faculty eligibility, faculty availability,
  faculty weekly limits, faculty clashes, and class clashes.
- Print the generated timetable or save it as PDF from the browser.

## Important scheduling note
This is a first working MVP scheduler, not a full university-grade optimization engine.
It creates one class/section timetable (default CSE-A), supports six periods per day,
and uses each subject's `weekly_periods` as its weekly scheduling demand. Syllabus deadlines
and remaining topic periods influence subject priority, but do not yet automatically derive
weekly demand from the deadline. That is a planned next iteration. Room capacity, labs,
multiple sections, lunch breaks, holidays, and advanced fairness optimization also need
to be configured before production use.

## Local setup
1. Install Python 3.11+ and MySQL Server.
2. Create a MySQL database by running `schema.sql` in MySQL Workbench.
3. Copy `.env.example` to `.env` and enter your MySQL credentials.
4. In a terminal, from this folder:
   ```bash
   python -m venv venv
   ```
   Windows PowerShell:
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```
   Then:
   ```bash
   pip install -r requirements.txt
   python app.py
   ```
5. Open http://127.0.0.1:5000

## First-time data entry
1. Add faculty.
2. Add subjects and weekly periods/deadlines.
3. Add syllabus topics and estimated periods.
4. Map faculty to the subjects they can teach.
5. Set faculty availability. If a faculty member has no availability records, the MVP
   temporarily treats all timetable slots as available for that person.
6. Generate the timetable.

## Online deployment
The app is structured for deployment with Gunicorn. A public website needs a hosting provider
and a managed MySQL database. Configure the environment variables from `.env.example` in the
hosting provider, run `schema.sql` against the hosted MySQL database, and use:
`gunicorn app:app`

Do not upload your `.env` file or expose database passwords publicly. Before real college use,
add authentication/roles, CSRF protection, audit logs, backups, secure secret management,
and full timetable validation.
