# Project package init
# Install PyMySQL as MySQLdb if PyMySQL is available. This makes using
# `ENGINE: django.db.backends.mysql` work without having to install
# the native mysqlclient binding on Windows.
try:
    import pymysql
    pymysql.install_as_MySQLdb()
except Exception:
    # PyMySQL not installed — that's OK, we only import this when using MySQL
    pass
