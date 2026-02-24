# LMS (IT Center)

A Django-based Learning Management System (LMS) built for an IT training center. Features include course management (morning/evening shifts), enrollment, attendance, quizzes, marks, basic finance and reporting.

## Quick start

1. Create a virtualenv and install dependencies

   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt

2. Create a `.env` file from `.env.example` and fill in at minimum `SECRET_KEY`.

3. Run migrations and create a superuser

   python manage.py migrate
   python manage.py createsuperuser

4. Run the development server

   python manage.py runserver

5. Run tests

   python manage.py test

## Security and deployment notes

- Do not commit your real `.env` (use `.env.example` as a template).
- Set `DEBUG=False` and provide a secure `SECRET_KEY` in the environment for production.
- Use a production-ready DB (Postgres) and configure `ALLOWED_HOSTS` appropriately.

## Demo data

Use the included management commands to seed demo data (courses, demo teacher & demo student):

- `python manage.py seed_courses`
- `python manage.py seed_demo`
- `python manage.py seed_all`
- `python manage.py reset_seed_it_center --force` — wipes STUDENT/TEACHER/ADMIN users and Courses, then creates one admin, 6 teachers, 6 courses and 30 students (5 per course). By default it sets simple passwords; recommended options:
  - `--set-random-passwords` to generate secure random passwords and save credentials in `seeded_users.csv`
  - `--send-reset-emails` to email password reset links (requires email backend configuration and `DEFAULT_FROM_EMAIL`)
  - `--admin-password` to set the admin password

There are also scripts under `scripts/` to exercise the site (e.g. `demo_student_walkthrough.py`).

Admin action: you can re-run the destructive `reset_seed_it_center` command from the Django Admin via **Courses** → **Action** → *Reset and seed the IT center (dangerous)* — this action will ask for confirmation before running.

## Next steps

- CI: GitHub Actions workflow added to run tests and flake8 on push/pull requests
- Docker: `Dockerfile` and `docker-compose.yml` added for easy local demo/deployment (uses Postgres service)
- End-to-end tests: Playwright test skeleton added under `tests_e2e/` (see `docs/e2e.md`)

## Running with Docker (demo)

1. Copy `.env.example` to `.env` and set at least `SECRET_KEY` and `DEBUG`.
2. docker compose up --build
3. Visit http://localhost:8000

## Production

See `docs/production.md` for a production checklist and recommended environment variables.

## Payments

A minimal `payments` app is included as a placeholder for payment tracking; see `docs/payments.md` for integration guidance (Stripe recommended).

## License

This project is available under the MIT License. See `LICENSE` for details.

