# HKMA Regulatory Reporting System

A web application for managing and submitting HKMA (Hong Kong Monetary Authority) regulatory reports, specifically MA(BS)1 - Return of Assets and Liabilities.

## Architecture Overview

This system uses a **transactional data model** that mirrors actual banking source systems:

```
Source Data → Aggregation Engine → MA(BS)1 Report → Export/Submission
```

### Key Features

1. **Source System Data Model**: Import data from core banking systems
   - Counterparties (banks, customers)
   - Deposit Accounts (demand, savings, time deposits)
   - Loan Accounts (with purpose and maturity)
   - Due from/to Banks (interbank placements)
   - Negotiable Instruments (NCDs, bonds, bills)
   - Repo/Reverse Repo Transactions
   - Off-Balance Sheet Exposures
   - General Ledger Accounts

2. **Aggregation Engine**: Automatically aggregates source data into MA(BS)1 line items based on HKMA mapping rules

3. **Interactive Portal**: View aggregated results and make adjustments directly in the web interface

4. **Excel Export**: Export reports to HKMA-compliant Excel format

## Technology Stack

- **Backend**: Flask (Python)
- **Database**: SQLite (can be upgraded to PostgreSQL/MySQL)
- **ORM**: SQLAlchemy
- **Frontend**: Bootstrap 5

## Installation

1. Create a virtual environment:
```bash
cd hkma_reports
python3 -m venv venv
source venv/bin/activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Initialize the database:
```bash
python3 init_db.py
```

4. Run the application:
```bash
python3 run.py
```

5. Open your browser: `http://localhost:5000`

## Usage Workflow

### 1. Setup

1. **Add Institution**: Register your authorized institution
2. **Create Report**: Create a new MA(BS)1 report for a specific month

### 2. Import Source Data

1. Go to "View Source Data" from the report page
2. Import data from your core banking systems:
   - Counterparties (with residency and country)
   - Deposit accounts (with maturity and interest type)
   - Loan accounts (with purpose and place of use)
   - Interbank placements (due from/to banks)
   - NCDs and other negotiable instruments
   - Repo transactions
   - GL accounts (capital, reserves, provisions)

### 3. Run Aggregation

1. Click "Aggregate from Source" to automatically calculate MA(BS)1 line items
2. The aggregation engine applies HKMA mapping rules:
   - Deposits → Item 6 (by type and maturity)
   - Loans → Item 15 (by purpose and maturity)
   - Due from Banks → Item 17 (by counterparty type)
   - NCDs → Items 9 and 18 (by issuer and maturity)
   - And so on...

### 4. Review & Adjust

1. View the aggregated results in Parts I & II
2. Items are marked as:
   - **Aggregated** (blue): Auto-calculated from source data
   - **Adjusted** (yellow): Manually modified
   - **Empty** (gray): No data available
3. Click edit on any line item to make adjustments
4. All adjustments are logged for audit purposes

### 5. Export & Submit

1. View the Summary page for balance validation
2. Export to Excel in HKMA format
3. Submit to HKMA with proper certification

## Data Model

### Source Data Tables

| Table | Description | Maps to MA(BS)1 |
|-------|-------------|-----------------|
| `counterparties` | Banks, customers, entities | Residency, country breakdown |
| `deposit_accounts` | All deposit types | Item 6, Item 8 |
| `loan_accounts` | Loans and advances | Item 15, Part IX |
| `due_from_banks` | Interbank placements | Item 17 |
| `due_to_banks` | Interbank borrowings | Item 8 |
| `negotiable_instruments` | NCDs, bonds, bills | Items 9, 18, 19, Part V |
| `repo_transactions` | Repos and reverse repos | Items 7, 16, Part V |
| `off_balance_sheet` | Contingent items | Part VIII |
| `general_ledger` | GL accounts | Items 1, 10, 12, 22, 24 |

### MA(BS)1 Report Tables

| Table | Description |
|-------|-------------|
| `mabs1_reports` | Report header and metadata |
| `mabs1_main_items` | Parts I-II line items (1-25) |
| `mabs1_country_breakdowns` | Part IX by country |
| `adjustment_logs` | Audit trail of all changes |

## Project Structure

```
hkma_reports/
├── app/
│   ├── __init__.py              # Flask app factory
│   ├── models.py                # MA(BS)1 report models
│   ├── source_models.py         # Source system data models (NEW)
│   ├── aggregation_engine.py    # Aggregation logic (NEW)
│   ├── mabs1_structure.py       # MA(BS)1 item definitions
│   ├── forms.py                 # WTForms
│   ├── main/                    # Main blueprint
│   ├── reports/                 # MA(BS)1 report blueprint
│   └── source_data/             # Source data management (NEW)
├── config.py
├── requirements.txt
├── run.py
└── README.md
```

## Key Design Principles

1. **Source-Driven**: Data starts in source tables that mirror actual banking systems
2. **Automatic Aggregation**: HKMA mapping rules are coded in the aggregation engine
3. **Audit Trail**: All manual adjustments are logged
4. **Validation**: Balance checks ensure Liabilities = Assets - Provisions
5. **Flexibility**: Users can adjust aggregated values while maintaining traceability

## License

For demonstration purposes. Consult with compliance and legal teams before actual use.
