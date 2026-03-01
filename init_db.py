#!/usr/bin/env python3
"""Initialize the database with the current schema."""
import os
import sys

# Remove existing database if it exists
db_path = 'instance/hkma_reports.db'
if os.path.exists(db_path):
    print(f"Removing existing database: {db_path}")
    os.remove(db_path)
    print("Database removed.")

# Create new database
from app import create_app, db
from app.models import Institution, MABS1Report, MABS1MainItem, MABS1CountryBreakdown, MABS1ResidencyBreakdown, AdjustmentLog, WorkCollection, WorkCollectionData

app = create_app()

with app.app_context():
    db.create_all()
    print("Database created successfully with all tables!")
    
    # Verify tables
    from sqlalchemy import inspect
    inspector = inspect(db.engine)
    tables = inspector.get_table_names()
    print(f"\nTables created: {tables}")
    
    # Verify columns in mabs1_reports
    columns = inspector.get_columns('mabs1_reports')
    print(f"\nmabs1_reports columns:")
    for col in columns:
        print(f"  - {col['name']}: {col['type']}")

print("\nYou can now run the application with: python3 run.py")
