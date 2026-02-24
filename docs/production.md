Production checklist

- Set `SECRET_KEY` in environment (do NOT commit it to repo). Use a secure, random secret.
- Set `DEBUG=False` and configure `ALLOWED_HOSTS`.
- Use a production-ready database (Postgres recommended). Set `DATABASE_URL` and update `DATABASES` accordingly.
- Use HTTPS (TLS), configure your reverse proxy (nginx) and set secure headers.
- Configure static file serving (e.g., `collectstatic`, use WhiteNoise or serve from an object store / CDN).
- Configure environment variables for email (SMTP), payment gateway keys, and any third-party services.
- Add backups for the database and uploaded media.
- Add logging/monitoring (Sentry, Prometheus) and enforce sensible log rotation.
- Run the test suite and add CI for automated checks.
- Use a secrets manager for production secrets when possible.

Example minimal environment variables in `.env`:

SECRET_KEY=your-secret
DEBUG=False
DATABASE_URL=postgres://user:pass@db:5432/lms
ALLOWED_HOSTS=example.com,www.example.com

