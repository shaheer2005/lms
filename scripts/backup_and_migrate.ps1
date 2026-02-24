# PowerShell script: backup_and_migrate.ps1
# Usage (PowerShell):
#   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
#   .\scripts\backup_and_migrate.ps1

# 1) Backup sqlite
Copy-Item -Path db.sqlite3 -Destination db.sqlite3.bak -Force
Write-Host 'Backed up db.sqlite3 -> db.sqlite3.bak'

# 2) Dump data to JSON
python manage.py dumpdata --natural-primary --natural-foreign --exclude auth.permission --exclude contenttypes --exclude sessions --indent 2 > data.json
Write-Host 'Dumped data to data.json'

# 3) Start MySQL via docker-compose example if not running (optional)
Write-Host 'If you need to start MySQL via Docker, run: docker compose -f docker/mysql-service.yml up -d'

# 4) Prepare settings file (reads env vars)
python scripts/prepare_mysql_settings.py

# 5) Install PyMySQL (if not installed)
python -m pip install PyMySQL

# 6) Run migrations using the MySQL settings
python manage.py migrate --settings=lms_core.settings_mysql

# 7) Load data into MySQL
python manage.py loaddata data.json --settings=lms_core.settings_mysql

Write-Host 'Migration complete. Run tests and manual checks (login, dashboard, admin).' -ForegroundColor Green
