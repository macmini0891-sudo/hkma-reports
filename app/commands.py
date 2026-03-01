"""
Flask CLI commands for HKMA Reporting System.
"""
import click
import random
from flask.cli import with_appcontext
from app import db
from app.models import Institution, MABS1Report
from app.source_models import (
    Counterparty, DepositAccount, LoanAccount, DueFromBank, DueToBank,
    NegotiableInstrument, RepoTransaction, GeneralLedgerAccount,
    ForeignCurrencySwapDeposit, NCDChange, SecuritiesValue, MarketMakerShortPosition,
    ResidentialMortgage, OffBalanceSheetExposure
)
from app.reports.routes import initialize_report_items, initialize_country_breakdowns, initialize_memorandum_items, initialize_residency_breakdowns
from generate_test_data import generate_test_data


@click.command('load-test-data')
@click.argument('report_id', type=int)
@with_appcontext
def load_test_data_command(report_id):
    """Load test data into the source data model for a given report."""
    
    report = MABS1Report.query.get(report_id)
    if not report:
        click.echo(f'Error: Report with ID {report_id} not found.')
        return
    
    click.echo(f'Loading test data for report {report_id} ({report.institution.name} - {report.report_date})...')
    
    # Generate test data
    data = generate_test_data()
    
    # Clear existing source data for this report
    click.echo('Clearing existing source data...')
    Counterparty.query.filter_by(report_id=report_id).delete()
    DepositAccount.query.filter_by(report_id=report_id).delete()
    LoanAccount.query.filter_by(report_id=report_id).delete()
    DueFromBank.query.filter_by(report_id=report_id).delete()
    DueToBank.query.filter_by(report_id=report_id).delete()
    NegotiableInstrument.query.filter_by(report_id=report_id).delete()
    RepoTransaction.query.filter_by(report_id=report_id).delete()
    GeneralLedgerAccount.query.filter_by(report_id=report_id).delete()
    ForeignCurrencySwapDeposit.query.filter_by(report_id=report_id).delete()
    NCDChange.query.filter_by(report_id=report_id).delete()
    SecuritiesValue.query.filter_by(report_id=report_id).delete()
    MarketMakerShortPosition.query.filter_by(report_id=report_id).delete()
    ResidentialMortgage.query.filter_by(report_id=report_id).delete()
    OffBalanceSheetExposure.query.filter_by(report_id=report_id).delete()
    db.session.commit()
    
    # Create counterparty lookup dictionary
    counterparty_map = {}
    
    # Load Counterparties
    click.echo('Loading counterparties...')
    for cp_data in data['counterparties']:
        cp = Counterparty(
            report_id=report_id,
            counterparty_code=cp_data['code'],
            counterparty_name=cp_data['name'],
            counterparty_type=cp_data['type'],
            residency_status=cp_data['residency'],
            country_code=cp_data['country'],
            is_authorized_institution_hk=cp_data.get('is_ai_hk', False),
            is_connected_to_reporting_ai=cp_data.get('is_connected', False),
            bank_license_type=cp_data.get('license_type')
        )
        db.session.add(cp)
        db.session.flush()  # Get the ID
        counterparty_map[cp_data['code']] = cp.id
    
    click.echo(f'  Loaded {len(data["counterparties"])} counterparties')
    
    # Load Deposit Accounts
    click.echo('Loading deposit accounts...')
    for dep_data in data['deposit_accounts']:
        cp_id = counterparty_map.get(dep_data['counterparty_code'])
        if cp_id:
            dep = DepositAccount(
                report_id=report_id,
                counterparty_id=cp_id,
                account_number=dep_data['account_number'],
                account_type=dep_data['account_type'],
                is_interest_bearing=dep_data['is_interest_bearing'],
                currency=dep_data['currency'],
                principal_balance=dep_data['principal_balance'],
                hkd_equivalent=dep_data['hkd_equivalent'],
                exchange_rate=dep_data['exchange_rate'],
                remaining_maturity_days=dep_data['remaining_maturity_days'],
                maturity_bucket=dep_data['maturity_bucket']
            )
            db.session.add(dep)
    
    click.echo(f'  Loaded {len(data["deposit_accounts"])} deposit accounts')
    
    # Load Loan Accounts
    click.echo('Loading loan accounts...')
    for loan_data in data['loan_accounts']:
        cp_id = counterparty_map.get(loan_data['counterparty_code'])
        if cp_id:
            loan = LoanAccount(
                report_id=report_id,
                counterparty_id=cp_id,
                loan_reference=loan_data['loan_reference'],
                facility_type=loan_data['facility_type'],
                loan_purpose=loan_data['loan_purpose'],
                place_of_use=loan_data['place_of_use'],
                currency=loan_data['currency'],
                principal_outstanding=loan_data['principal_outstanding'],
                hkd_equivalent=loan_data['hkd_equivalent'],
                exchange_rate=loan_data['exchange_rate'],
                remaining_maturity_days=loan_data['remaining_maturity_days'],
                maturity_bucket=loan_data['maturity_bucket'],
                is_mainland_china_exposure=loan_data['is_mainland_china_exposure']
            )
            db.session.add(loan)
    
    click.echo(f'  Loaded {len(data["loan_accounts"])} loan accounts')
    
    # Load Due from Banks
    click.echo('Loading due from banks...')
    for df_data in data['due_from_banks']:
        cp_id = counterparty_map.get(df_data['counterparty_code'])
        if cp_id:
            df = DueFromBank(
                report_id=report_id,
                counterparty_id=cp_id,
                placement_reference=df_data['placement_reference'],
                currency=df_data['currency'],
                amount=df_data['amount'],
                hkd_equivalent=df_data['hkd_equivalent'],
                counterparty_category=df_data['counterparty_category'],
                remaining_maturity_days=df_data['remaining_maturity_days'],
                maturity_bucket=df_data['maturity_bucket'],
                is_callable_on_demand=df_data['is_callable_on_demand']
            )
            db.session.add(df)
    
    click.echo(f'  Loaded {len(data["due_from_banks"])} due from bank entries')
    
    # Load Due to Banks
    click.echo('Loading due to banks...')
    for dt_data in data['due_to_banks']:
        cp_id = counterparty_map.get(dt_data['counterparty_code'])
        if cp_id:
            dt = DueToBank(
                report_id=report_id,
                counterparty_id=cp_id,
                borrowing_reference=dt_data['borrowing_reference'],
                currency=dt_data['currency'],
                amount=dt_data['amount'],
                hkd_equivalent=dt_data['hkd_equivalent'],
                counterparty_category=dt_data['counterparty_category'],
                remaining_maturity_days=dt_data['remaining_maturity_days'],
                maturity_bucket=dt_data['maturity_bucket'],
                is_callable_on_demand=dt_data['is_callable_on_demand']
            )
            db.session.add(dt)
    
    click.echo(f'  Loaded {len(data["due_to_banks"])} due to bank entries')
    
    # Load Negotiable Instruments
    click.echo('Loading negotiable instruments...')
    for ni_data in data['negotiable_instruments']:
        ni = NegotiableInstrument(
            report_id=report_id,
            instrument_code=ni_data['instrument_code'],
            instrument_type=ni_data['instrument_type'],
            issuer_type=ni_data['issuer_type'],
            issuer_country=ni_data['issuer_country'],
            holding_status=ni_data['holding_status'],
            currency=ni_data['currency'],
            face_value=ni_data['face_value'],
            book_value=ni_data['book_value'],
            hkd_equivalent=ni_data['hkd_equivalent'],
            remaining_maturity_days=ni_data['remaining_maturity_days'],
            maturity_bucket=ni_data['maturity_bucket']
        )
        db.session.add(ni)
    
    click.echo(f'  Loaded {len(data["negotiable_instruments"])} negotiable instruments')
    
    # Load Repo Transactions
    click.echo('Loading repo transactions...')
    for repo_data in data['repo_transactions']:
        cp_id = counterparty_map.get(repo_data['counterparty_code'])
        if cp_id:
            repo = RepoTransaction(
                report_id=report_id,
                counterparty_id=cp_id,
                transaction_reference=repo_data['transaction_reference'],
                transaction_type=repo_data['transaction_type'],
                counterparty_category=repo_data['counterparty_category'],
                currency=repo_data['currency'],
                principal_amount=repo_data['principal_amount'],
                hkd_equivalent=repo_data['hkd_equivalent'],
                collateral_type=repo_data['collateral_type'],
                trade_date=repo_data['trade_date'],
                settlement_date=repo_data.get('settlement_date'),
                is_open=repo_data['is_open']
            )
            db.session.add(repo)
    
    click.echo(f'  Loaded {len(data["repo_transactions"])} repo transactions')
    
    # Load GL Accounts
    click.echo('Loading GL accounts...')
    for gl_data in data['gl_accounts']:
        gl = GeneralLedgerAccount(
            report_id=report_id,
            gl_account_code=gl_data['gl_account_code'],
            gl_account_name=gl_data['gl_account_name'],
            account_category=gl_data['account_category'],
            currency=gl_data['currency'],
            balance=gl_data['balance'],
            hkd_equivalent=gl_data['hkd_equivalent'],
            is_specific_provision=gl_data['is_specific_provision'],
            is_general_provision=gl_data['is_general_provision']
        )
        db.session.add(gl)
    
    click.echo(f'  Loaded {len(data["gl_accounts"])} GL accounts')
    
    # Load Foreign Currency Swap Deposits
    click.echo('Loading foreign currency swap deposits...')
    for swap_data in data.get('foreign_currency_swaps', []):
        cp_id = counterparty_map.get(swap_data['counterparty_code'])
        if cp_id:
            swap = ForeignCurrencySwapDeposit(
                report_id=report_id,
                counterparty_id=cp_id,
                transaction_reference=swap_data['transaction_reference'],
                currency=swap_data['currency'],
                amount=swap_data['amount'],
                hkd_equivalent=swap_data['hkd_equivalent'],
                swap_type=swap_data.get('swap_type'),
                remaining_maturity_days=swap_data.get('remaining_maturity_days'),
                maturity_bucket=swap_data.get('maturity_bucket')
            )
            db.session.add(swap)
    
    click.echo(f'  Loaded {len(data.get("foreign_currency_swaps", []))} foreign currency swap deposits')
    
    # Load NCD Changes
    click.echo('Loading NCD changes...')
    for ncd_data in data.get('ncd_changes', []):
        ncd = NCDChange(
            report_id=report_id,
            transaction_reference=ncd_data['transaction_reference'],
            change_type=ncd_data['change_type'],
            issuer_type=ncd_data['issuer_type'],
            issuer_country=ncd_data['issuer_country'],
            market_location=ncd_data['market_location'],
            interest_type=ncd_data['interest_type'],
            currency=ncd_data['currency'],
            amount=ncd_data['amount'],
            hkd_equivalent=ncd_data['hkd_equivalent']
        )
        db.session.add(ncd)
    
    click.echo(f'  Loaded {len(data.get("ncd_changes", []))} NCD changes')
    
    # Load Securities Values
    click.echo('Loading securities values...')
    for sec_data in data.get('securities_values', []):
        sec = SecuritiesValue(
            report_id=report_id,
            transaction_reference=sec_data['transaction_reference'],
            transaction_type=sec_data['transaction_type'],
            security_type=sec_data['security_type'],
            issuer_type=sec_data['issuer_type'],
            currency=sec_data['currency'],
            amount=sec_data['amount'],
            hkd_equivalent=sec_data['hkd_equivalent']
        )
        db.session.add(sec)
    
    click.echo(f'  Loaded {len(data.get("securities_values", []))} securities values')
    
    # Load Market Maker Short Positions
    click.echo('Loading market maker short positions...')
    for mm_data in data.get('market_maker_shorts', []):
        cp_id = counterparty_map.get(mm_data['counterparty_code'])
        if cp_id:
            mm = MarketMakerShortPosition(
                report_id=report_id,
                counterparty_id=cp_id,
                position_reference=mm_data.get('position_reference', f'MM{random.randint(100000, 999999)}'),
                currency=mm_data['currency'],
                amount=mm_data.get('amount', mm_data.get('hkd_equivalent')),
                hkd_equivalent=mm_data['hkd_equivalent']
            )
            db.session.add(mm)
    
    click.echo(f'  Loaded {len(data.get("market_maker_shorts", []))} market maker short positions')
    
    # Load Residential Mortgages
    click.echo('Loading residential mortgages...')
    for rm_data in data.get('residential_mortgages', []):
        rm = ResidentialMortgage(
            report_id=report_id,
            loan_reference=rm_data['loan_reference'],
            loan_type=rm_data['loan_type'],
            principal_outstanding=rm_data['principal_outstanding'],
            hkd_equivalent=rm_data['hkd_equivalent'],
            has_collateral=rm_data['has_collateral'],
            loan_to_value_ratio=rm_data['loan_to_value_ratio']
        )
        db.session.add(rm)
    
    click.echo(f'  Loaded {len(data.get("residential_mortgages", []))} residential mortgages')
    
    # Load Off-Balance Sheet Exposures
    click.echo('Loading off-balance sheet exposures...')
    for obs_data in data.get('off_balance_sheet', []):
        cp_id = counterparty_map.get(obs_data['counterparty_code'])
        if cp_id:
            obs = OffBalanceSheetExposure(
                report_id=report_id,
                counterparty_id=cp_id,
                exposure_reference=obs_data['exposure_reference'],
                exposure_type=obs_data['exposure_type'],
                currency=obs_data['currency'],
                principal_amount=obs_data.get('principal_amount', obs_data.get('notional_amount', 0)),
                hkd_equivalent=obs_data['hkd_equivalent']
            )
            db.session.add(obs)
    
    click.echo(f'  Loaded {len(data.get("off_balance_sheet", []))} off-balance sheet exposures')
    
    # Commit all changes
    db.session.commit()
    
    click.echo('')
    click.echo('=' * 60)
    click.echo('TEST DATA LOADED SUCCESSFULLY!')
    click.echo('=' * 60)
    click.echo('')
    click.echo('Next steps:')
    click.echo('1. Go to the report page in the web portal')
    click.echo('2. Click "Aggregate from Source" to generate MA(BS)1 line items')
    click.echo('3. Review and adjust the aggregated results')
    click.echo('4. Export to Excel for submission')


@click.command('init-report')
@click.argument('institution_id', type=int)
@click.argument('report_date')
@with_appcontext
def init_report_command(institution_id, report_date):
    """Initialize a new MA(BS)1 report with all structures."""
    from datetime import datetime
    
    institution = Institution.query.get(institution_id)
    if not institution:
        click.echo(f'Error: Institution with ID {institution_id} not found.')
        return
    
    # Parse report date
    try:
        rep_date = datetime.strptime(report_date, '%Y-%m-%d').date()
    except ValueError:
        click.echo('Error: Date format should be YYYY-MM-DD')
        return
    
    # Check if report already exists
    existing = MABS1Report.query.filter_by(
        institution_id=institution_id,
        report_date=rep_date
    ).first()
    
    if existing:
        click.echo(f'Report already exists with ID: {existing.id}')
        return
    
    # Create report
    report = MABS1Report(
        institution_id=institution_id,
        report_date=rep_date,
        status='draft',
        parts_i_to_viii_reported=True,
        parts_ix_to_x_reported=True
    )
    db.session.add(report)
    db.session.commit()
    
    click.echo(f'Created report ID: {report.id}')
    
    # Initialize main items
    initialize_report_items(report.id)
    click.echo('Initialized main items (Parts I-II)')
    
    # Initialize memorandum items
    initialize_memorandum_items(report.id)
    click.echo('Initialized memorandum items (Parts III-VIII)')
    
    # Initialize country breakdowns
    initialize_country_breakdowns(report.id)
    click.echo('Initialized country breakdown (Part IX)')
    
    # Initialize residency breakdowns
    initialize_residency_breakdowns(report.id)
    click.echo('Initialized residency breakdown (Part X)')
    
    click.echo('')
    click.echo(f'Report ready! You can now load test data with:')
    click.echo(f'  flask load-test-data {report.id}')


@click.command('reset-aggregation')
@click.argument('report_id', type=int)
@with_appcontext
def reset_aggregation_command(report_id):
    """Reset aggregation results for a report while keeping source data."""
    from app.models import MABS1MainItem, MABS1CountryBreakdown, AdjustmentLog
    from decimal import Decimal
    
    report = MABS1Report.query.get(report_id)
    if not report:
        click.echo(f'Error: Report with ID {report_id} not found.')
        return
    
    if report.status != 'draft':
        click.echo(f'Error: Cannot reset submitted reports.')
        return
    
    click.echo(f'Resetting aggregation results for report {report_id}...')
    
    # Reset main items (Parts I & II)
    main_items = MABS1MainItem.query.filter_by(report_id=report_id).all()
    reset_count = 0
    for item in main_items:
        # Only reset if it has data or is marked as aggregated/adjusted
        if (item.amount_hkd != 0 or item.amount_usd != 0 or 
            item.amount_other != 0 or item.is_aggregated_from_source or 
            item.is_manually_adjusted):
            item.amount_hkd = Decimal('0')
            item.amount_usd = Decimal('0')
            item.amount_other = Decimal('0')
            item.is_aggregated_from_source = False
            item.is_manually_adjusted = False
            item.aggregation_timestamp = None
            reset_count += 1
    
    click.echo(f'  Reset {reset_count} MA(BS)1 line items')
    
    # Reset country breakdowns (Part IX)
    country_items = MABS1CountryBreakdown.query.filter_by(report_id=report_id).all()
    country_reset_count = 0
    for item in country_items:
        if (item.amount_hkd != 0 or item.amount_usd != 0 or 
            item.amount_other != 0 or item.amount_total != 0):
            item.amount_hkd = Decimal('0')
            item.amount_usd = Decimal('0')
            item.amount_other = Decimal('0')
            item.amount_total = Decimal('0')
            country_reset_count += 1
    
    click.echo(f'  Reset {country_reset_count} country breakdown entries')
    
    # Clear adjustment logs
    adjustment_count = AdjustmentLog.query.filter_by(report_id=report_id).count()
    AdjustmentLog.query.filter_by(report_id=report_id).delete()
    click.echo(f'  Cleared {adjustment_count} adjustment log entries')
    
    db.session.commit()
    
    click.echo('')
    click.echo('=' * 60)
    click.echo('AGGREGATION RESULTS RESET SUCCESSFULLY!')
    click.echo('=' * 60)
    click.echo('')
    click.echo('Source data is preserved:')
    click.echo(f'  - Counterparties, Loans, Deposits, Repos, etc.')
    click.echo('')
    click.echo('Next steps:')
    click.echo('1. Go to the report page in the web portal')
    click.echo('2. Click "Aggregate from Source" to regenerate MA(BS)1 line items')
    click.echo('3. Review and adjust the aggregated results')


def register_commands(app):
    """Register CLI commands with the Flask app."""
    app.cli.add_command(load_test_data_command)
    app.cli.add_command(init_report_command)
    app.cli.add_command(reset_aggregation_command)
