"""Configuration for HKMA Regulatory Reporting Application."""
import os

basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Base configuration."""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(basedir, 'instance', 'hkma_reports.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # HKMA Report Settings
    REPORT_MONTHS = [3, 6, 9, 12]  # Quarterly reports
    MA_BS1_CURRENCIES = ['HKD', 'USD', 'CNY', 'Other']
    COUNTRIES = ['Mainland China', 'Japan', 'United States', 'United Kingdom', 'Other']
