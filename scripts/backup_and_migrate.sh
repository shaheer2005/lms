#!/usr/bin/env bash
set -euo pipefail

# Backup sqlite
cp db.sqlite3 db.sqlite3.bak
echo "Backed up db.sqlite3 -> db.sqlite3.bak"

# Dump data
python manage.py dumpdata --natural-primary --natural-foreign --exclude auth.permission --exclude contenttypes --exclude sessions --indent 2 > data.json
echo "Dumped data to data.json"

# Start MySQL (docker-compose)
echo "If you need to start MySQL via Docker: docker compose -f docker/mysql-service.yml up -d"

# Prepare settings file
python scripts/prepare_mysql_settings.py

# Install mysql driver (linux/mac)
# You may prefer mysqlclient on Linux: pip install mysqlclient
pip install PyMySQL || true

# Run migrations
python manage.py migrate --settings=lms_core.settings_mysql

# Load data
python manage.py loaddata data.json --settings=lms_core.settings_mysql

echo "Migration complete. Run tests and manual checks (login, dashboard, admin)."
