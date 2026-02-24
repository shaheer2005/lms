# Migrating from SQLite to MySQL

This document contains a safe, repeatable process to migrate the project from SQLite (dev DB) to MySQL (recommended for staging/prod).

**High level summary**
- Backup your SQLite DB
- Stand up a MySQL server (local/Docker) and create DB + user
- Install a Python DB driver (PyMySQL on Windows recommended)
- Dump data from SQLite with `manage.py dumpdata`
- Update `DATABASES` in settings (or create `settings_mysql.py`)
- Run `manage.py migrate` and `manage.py loaddata`
- Run tests and validate app behavior

---

## Files added to this repository
- `lms_core/__init__.py` — installs PyMySQL as MySQLdb when present
- `docker/mysql-service.yml` — example MySQL docker-compose snippet
- `scripts/backup_and_migrate.ps1` — PowerShell script to perform the migration steps on Windows
- `scripts/backup_and_migrate.sh` — Bash equivalent for Linux/macOS
- `scripts/prepare_mysql_settings.py` — small helper to create a `settings_mysql.py` from env vars
- `.gitignore` update suggestion — add sensitive CSVs

---

## Quick runbook (Windows)
1. Backup: `copy db.sqlite3 db.sqlite3.bak`
2. Start MySQL (Docker): `docker compose -f docker/mysql-service.yml up -d`
3. Install PyMySQL locally: `pip install PyMySQL`
4. Create a local settings file for MySQL (or set env vars) — see `scripts/prepare_mysql_settings.py`
5. Dump data from SQLite: `python manage.py dumpdata --natural-primary --natural-foreign --exclude auth.permission --exclude contenttypes --exclude sessions --indent 2 > data.json`
6. Run migrations against MySQL: `python manage.py migrate --settings=lms_core.settings_mysql`
7. Load data: `python manage.py loaddata data.json --settings=lms_core.settings_mysql`
8. Run tests and smoke check: `python manage.py test --settings=lms_core.settings_mysql` and manually check login/dashboard

---

## Notes & recommendations
- Use `utf8mb4` charset. Add `init_command` to set `STRICT_TRANS_TABLES`.
- Prefer email-based password reset instead of distributing CSVs. Remove CSVs from repo and add to `.gitignore`.
- Test the migration on a staging copy first, and do not run destructive steps on production without a backup and rollback plan.

If you want, I can also: create a single-commit branch with these files and a short PR template for you to review, or run the migration on your dev machine.
