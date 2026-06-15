#!/bin/bash
set -e

# Default database file path inside the container
DB_FILE="/app/app.db"

# If DATABASE_URL is set, extract the path if it is sqlite
if [ -n "$DATABASE_URL" ]; then
    if [[ "$DATABASE_URL" == sqlite:///* ]]; then
        # Remove sqlite:/// prefix
        DB_FILE="${DATABASE_URL#sqlite:///}"
    else
        # Not a sqlite database, skip file checks
        echo "Using database: $DATABASE_URL"
        DB_FILE=""
    fi
fi

if [ -n "$DB_FILE" ]; then
    DB_DIR=$(dirname "$DB_FILE")
    # Ensure database directory exists
    mkdir -p "$DB_DIR"

    # Check if the database file exists
    if [ ! -f "$DB_FILE" ]; then
        echo "Database not found at $DB_FILE. Initializing database..."
        
        # 1. Initialize DB and create admin user
        flask fab create-db
        flask fab create-admin --username admin --firstname Admin --lastname User --email admin@fab.org --password admin
        
        # 2. Setup custom roles and seeding
        python init_db.py
        python seed_data.py
        
        echo "Database initialized successfully."
    else
        echo "Database already exists at $DB_FILE."
        # If there are migrations, run upgrade, otherwise ignore error
        flask db upgrade || echo "No migrations to run or migration failed."
    fi
else
    # Non-sqlite DB setup
    flask db upgrade || echo "No migrations to run or migration failed."
fi

# Execute the CMD command (e.g. gunicorn)
exec "$@"
