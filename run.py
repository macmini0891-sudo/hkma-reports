#!/usr/bin/env python3
"""Run script for HKMA Regulatory Reporting Application."""
import os
import sys

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import Institution
from app.commands import register_commands

app = create_app()
register_commands(app)


@app.shell_context_processor
def make_shell_context():
    """Make database and models available in shell."""
    return {
        'db': db,
        'Institution': Institution,
        'MABS1Report': __import__('app.models').models.MABS1Report,
    }


if __name__ == '__main__':
    # Ensure instance directory exists
    os.makedirs('instance', exist_ok=True)
    
    # Create database tables
    with app.app_context():
        db.create_all()
        print("Database initialized successfully!")
    
    # Run the application
    app.run(debug=True, host='0.0.0.0', port=5000)
