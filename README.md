# Smart Faculty Workload & Automatic Syllabus Management System

A Flask web application MVP for managing faculty, subjects, syllabus topics, faculty-subject eligibility, availability, and generating a weekly timetable. The application uses PostgreSQL (Neon-compatible).

## Deploy on Render with Neon

1. Create a PostgreSQL project in Neon.
2. In Neon, open **Connect**, choose the `neondb` database and copy the pooled connection string. Keep it private.
3. Run the SQL in `schema.sql` once in the Neon SQL Editor.
4. Push this project folder to GitHub.
5. In Render, create a **Web Service** from the GitHub repository.
6. Set **Build Command** to `pip install -r requirements.txt`.
7. Set **Start Command** to `gunicorn app:app`.
8. Choose the available Free instance if offered.
9. Add environment variables in Render:
   - `DATABASE_URL`: the Neon pooled PostgreSQL connection string
   - `FLASK_SECRET_KEY`: a long random secret string
10. Deploy the service.

## Local setup (optional)

- Install Python 3.11 or newer.
- Create a virtual environment and install dependencies with `pip install -r requirements.txt`.
- Copy `.env.example` to `.env` and set `DATABASE_URL` and `FLASK_SECRET_KEY`.
- Run `schema.sql` against your PostgreSQL database.
- Start with `python app.py`.

## Important MVP notes

- This is an MVP, not a production-ready college system. It does not yet include user login/roles.
- Weekly subject period requirements are entered manually; deadline-aware priority is used by the scheduler, but period demand is not yet calculated automatically from syllabus deadlines.
- Render free web services may sleep after inactivity and take time to wake. Free-tier limits and availability can change.
