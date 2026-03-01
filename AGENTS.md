# HKMA Regulatory Reporting System - Agent Guide

## Project Overview

This is a web application for managing and submitting HKMA (Hong Kong Monetary Authority) regulatory reports, specifically **MA(BS)1 - Return of Assets and Liabilities**. The system uses a transactional data model that mirrors actual banking source systems:

```
Source Data → Aggregation Engine → MA(BS)1 Report → Export/Submission
```

### Key Features

1. **Source System Data Model**: Import data from core banking systems (counterparties, deposits, loans, interbank placements, NCDs, repos, off-balance sheet items, GL accounts)
2. **Aggregation Engine**: Automatically aggregates source data into MA(BS)1 line items based on HKMA mapping rules
3. **Interactive Portal**: View aggregated results and make adjustments with full audit trail
4. **Excel Export**: Export reports to HKMA-compliant Excel format

## Technology Stack

| Component | Technology |
|-----------|------------|
| Backend Framework | Flask 2.3.3 (Python) |
| Database | SQLite (configurable for PostgreSQL/MySQL) |
| ORM | SQLAlchemy 2.0.21 |
| Form Handling | Flask-WTF 1.1.1 + WTForms 3.0.1 |
| Frontend | Bootstrap 5 (Jinja2 templates) |
| Excel Export | openpyxl 3.1.2 |
| Data Processing | pandas 2.0.3 |

## Project Structure

```
hkma_reports/
├── app/                          # Main application package
│   ├── __init__.py              # Flask app factory, initializes db and blueprints
│   ├── models.py                # MA(BS)1 report models (report tables)
│   ├── source_models.py         # Source system data models (transactional data)
│   ├── aggregation_engine.py    # Core aggregation logic (HKMA mapping rules)
│   ├── mabs1_structure.py       # MA(BS)1 item definitions and structure
│   ├── forms.py                 # WTForms for all user inputs
│   ├── commands.py              # Flask CLI commands
│   ├── drill_down.py            # Drill-down analysis functionality
│   ├── main/                    # Main blueprint (dashboard, institutions, reports list)
│   │   ├── __init__.py
│   │   └── routes.py
│   ├── reports/                 # MA(BS)1 report blueprint (view, edit, submit, export)
│   │   ├── __init__.py
│   │   ├── routes.py
│   │   └── excel_export.py
│   ├── source_data/             # Source data management blueprint
│   │   ├── __init__.py
│   │   └── routes.py
│   ├── static/                  # CSS, JS files
│   └── templates/               # Jinja2 HTML templates
├── instance/                    # SQLite database location (created at runtime)
├── migrations/                  # Database migration scripts (if using Alembic)
├── references/                  # HKMA reference documents (PDFs)
├── config.py                    # Application configuration
├── requirements.txt             # Python dependencies
├── run.py                       # Application entry point
├── init_db.py                   # Database initialization script
└── generate_test_data.py        # Test data generator
```

## Build and Run Commands

### Initial Setup

```bash
# Navigate to project directory
cd hkma_reports

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Initialize database (removes existing DB if present)
python3 init_db.py
```

### Run the Application

```bash
# Start the development server
python3 run.py

# Access the application at http://localhost:5000
```

### Flask CLI Commands

The application registers custom CLI commands:

```bash
# Initialize a new MA(BS)1 report
flask init-report <institution_id> <YYYY-MM-DD>

# Load test data into a report
flask load-test-data <report_id>
```

## Database Models

### MA(BS)1 Report Models (`app/models.py`)

| Model | Purpose |
|-------|---------|
| `Institution` | Authorized institution information |
| `MABS1Report` | Report header and metadata for a specific month |
| `MABS1MainItem` | Parts I & II line items (Items 1-25) with currency breakdowns |
| `MABS1MemorandumItem` | Parts III-VIII memorandum items |
| `MABS1CountryBreakdown` | Part IX: Country breakdown by category |
| `MABS1ResidencyBreakdown` | Part X: Residency breakdown |
| `AdjustmentLog` | Audit trail of all manual adjustments |

### Source Data Models (`app/source_models.py`)

| Model | Maps to MA(BS)1 |
|-------|-----------------|
| `Counterparty` | Residency, country breakdown |
| `DepositAccount` | Item 6 (deposits), Item 8 (due to banks) |
| `LoanAccount` | Item 15 (loans), Part IX/X |
| `DueFromBank` | Item 17 (due from banks) |
| `DueToBank` | Item 8 (due to banks) |
| `NegotiableInstrument` | Items 9, 18, 19, Part V |
| `RepoTransaction` | Items 7, 16, Part V |
| `OffBalanceSheetExposure` | Part VIII |
| `GeneralLedgerAccount` | Items 1, 10, 12, 22, 24 |

## Key Modules

### Aggregation Engine (`app/aggregation_engine.py`)

The `MABS1AggregationEngine` class maps source data to MA(BS)1 line items:

```python
engine = MABS1AggregationEngine(report_id)
engine.aggregate_all()  # Aggregates all items
```

Key methods:
- `aggregate_liabilities()` - Part I (Items 1-11)
- `aggregate_assets()` - Part II (Items 12-25)
- `aggregate_country_breakdown()` - Part IX

### MA(BS)1 Structure (`app/mabs1_structure.py`)

Contains the complete MA(BS)1 form structure:
- `MAIN_ITEMS` - Parts I & II item definitions with codes and names
- `MEMORANDUM_ITEMS` - Parts III-VIII definitions
- `PART_IX_COUNTRIES` - Country list for Part IX
- `PART_X_ITEMS` - Items requiring residency breakdown

### Calculated Items

Some MA(BS)1 items are calculated from other items (defined in `MABS1MainItem.CALCULATED_ITEMS`):
- Item 1.4 = 1.1 + 1.2 + 1.3 (Total capital)
- Item 11 = Sum of all liability items
- Item 23 = Total assets
- Item 25 = 23 - 24 (Assets less provisions)

## Development Conventions

### Code Style

- Follow PEP 8 for Python code
- Use type hints where appropriate
- Document classes and methods with docstrings
- Import order: stdlib, third-party, local application

### Database Conventions

- All monetary amounts stored as `Numeric(18, 2)` in HKD'000
- Currency breakdowns: HKD, USD, Other (stored), Total (calculated)
- Timestamps: `created_at`, `updated_at` on all tables
- Soft deletes: Use status flags rather than hard deletes

### Blueprint Organization

- `main` - Dashboard, institutions, report creation/listing
- `reports` - Report viewing, editing, submission, Excel export
- `source_data` - Source data management and aggregation

### Form Handling

All forms use Flask-WTF with CSRF protection:
- `InstitutionForm` - Add/edit institutions
- `ReportForm` - Create new reports
- `MainItemForm` - Edit MA(BS)1 line items
- `SubmitReportForm` - Report submission with certification

## Testing Strategy

### Test Data Generation

The `generate_test_data.py` module creates realistic banking data:
- 10+ counterparties (banks, corporates, individuals)
- 50+ deposit accounts across currencies and maturity buckets
- 30+ loan accounts with various purposes
- Interbank placements and borrowings
- NCDs and negotiable instruments
- Repo transactions
- GL accounts

Load test data via CLI:
```bash
flask load-test-data <report_id>
```

### Manual Testing Workflow

1. Create an institution
2. Create a report for a specific month
3. Load test data: `flask load-test-data <id>`
4. Click "Aggregate from Source" on the report page
5. Review aggregated results
6. Make manual adjustments (logged automatically)
7. Export to Excel
8. Submit report

## Security Considerations

### Current Configuration

- **SECRET_KEY**: Hardcoded in `config.py` as `'dev-secret-key-change-in-production'`
  - **MUST be changed** in production via `SECRET_KEY` environment variable
- **CSRF Protection**: Enabled via Flask-WTF
- **SQL Injection Protection**: SQLAlchemy ORM used throughout (parameterized queries)

### Production Checklist

- [ ] Set `SECRET_KEY` environment variable to a cryptographically secure random string
- [ ] Change database from SQLite to PostgreSQL/MySQL
- [ ] Set `DATABASE_URL` environment variable
- [ ] Disable debug mode in `run.py`
- [ ] Implement authentication/authorization (currently none)
- [ ] Add HTTPS/TLS termination
- [ ] Review and harden file upload paths (if implementing data import)

### Data Sensitivity

This application handles simulated banking data. In production:
- Apply data classification (confidential financial data)
- Implement access controls and audit logging
- Encrypt data at rest
- Secure backup procedures

## Common Development Tasks

### Adding a New Report Item

1. Add item definition to `mabs1_structure.py` in `MAIN_ITEMS`
2. If calculated, add to `MABS1MainItem.CALCULATED_ITEMS` in `models.py`
3. Update aggregation logic in `aggregation_engine.py` if sourced from source data
4. Run `init_db.py` to recreate database schema (or create Alembic migration)

### Adding a New Source Data Type

1. Create model in `source_models.py`
2. Add relationship to `MABS1Report` if needed
3. Create routes in `source_data/routes.py`
4. Add aggregation method in `aggregation_engine.py`
5. Update templates for UI

### Modifying the Aggregation Logic

The aggregation engine uses helper methods like:
- `_aggregate_gl_accounts()` - Maps GL account categories to line items
- `_aggregate_deposits_from_customers()` - Categorizes deposits by type and maturity
- `_aggregate_loans_to_customers()` - Categorizes loans by purpose

Each method populates `self.results[item_code]` with currency amounts.

## External References

- HKMA MA(BS)1 Form (Rev.06/2021) in `references/MA(BS)1_202203.pdf`
- Return Completion Instructions in `references/MA(BS)1_ABH_CI_202203.pdf`
