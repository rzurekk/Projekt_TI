#!/bin/bash
set -e

# init.sh - Entrypoint script for init container to initialize the database and roles.
echo "=========================================================="
echo "Starting Database & Roles Initialization (Init Container)"
echo "=========================================================="

# Ensure we are in the correct directory
cd "$(dirname "$0")"

# Execute standard Flask-AppBuilder database initialization (create-db)
echo "Running flask fab create-db..."
uv run flask fab create-db

# Create default admin user
echo "Creating default admin user..."
uv run flask fab create-admin --username admin --firstname Admin --lastname User --email admin@fab.org --password admin

# Execute database initialization and role creation script
echo "Running custom roles configuration script..."
uv run python init_db.py

echo "=========================================================="
echo "Database and Roles Initialization Completed Successfully!"
echo "=========================================================="
