#!/usr/bin/env python3
"""Standalone script to set up test data for HKMA MA(BS)1 reporting."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import Institution, MABS1Report
from app.source_models import (
    Counterparty, DepositAccount, LoanAccount, DueFromBank, DueToBank,
    NegotiableInstrument, RepoTransaction, GeneralLedgerAccount
)
from app.reports.routes import initialize_report_items, initialize_country_breakdowns
from app.aggregation_engine import MABS1AggregationEngine
from generate_test_data import generate_test_data


def setup_test_data():
    """Main function to set up test data."""
    app = create_app()
    
    with app.app_context():
        db.create_all()
        print("✓ Database initialized")
        
        # Create institution
        institution = Institution.query.filter_by(institution_code='TEST001').first()
        if not institution:
            institution = Institution(
                name='Test Bank Limited',
                institution_code='TEST001'
            )
            db.session.add(institution)
            db.session.commit()
            print(f"✓ Created institution: {institution.name}")
        else:
            print(f"✓ Using existing institution: {institution.name}")
        
        # Create report
        from datetime import date
        report_date = date(2024, 3, 31)
        
        report = MABS1Report.query.filter_by(
            institution_id=institution.id,
            report_date=report_date
        ).first()
        
        if not report:
            report = MABS1Report(
                institution_id=institution.id,
                report_date=report_date,
                status='draft',
                parts_i_to_viii_reported=True,
                parts_ix_to_x_reported=True
            )
            db.session.add(report)
            db.session.commit()
            print(f"✓ Created report ID: {report.id}")
            
            initialize_report_items(report.id)
            initialize_country_breakdowns(report.id)
            print("✓ Initialized MA(BS)1 structures")
        else:
            print(f"✓ Using existing report ID: {report.id}")
        
        # Clear existing data
        print("\nClearing existing source data...")
        Counterparty.query.filter_by(report_id=report.id).delete()
        DepositAccount.query.filter_by(report_id=report.id).delete()
        LoanAccount.query.filter_by(report_id=report.id).delete()
        DueFromBank.query.filter_by(report_id=report.id).delete()
        DueToBank.query.filter_by(report_id=report.id).delete()
        NegotiableInstrument.query.filter_by(report_id=report.id).delete()
        RepoTransaction.query.filter_by(report_id=report.id).delete()
        GeneralLedgerAccount.query.filter_by(report_id=report.id).delete()
        db.session.commit()
        
        # Load test data
        print("\nLoading test data...")
        data = generate_test_data()
        counterparty_map = {}
        
        for cp_data in data['counterparties']:
            cp = Counterparty(
                report_id=report.id,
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
            db.session.flush()
            counterparty_map[cp_data['code']] = cp.id
        
        for dep_data in data['deposit_accounts']:
            cp_id = counterparty_map.get(dep_data['counterparty_code'])
            if cp_id:
                dep = DepositAccount(
                    report_id=report.id, counterparty_id=cp_id,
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
        
        for loan_data in data['loan_accounts']:
            cp_id = counterparty_map.get(loan_data['counterparty_code'])
            if cp_id:
                loan = LoanAccount(
                    report_id=report.id, counterparty_id=cp_id,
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
        
        for df_data in data['due_from_banks']:
            cp_id = counterparty_map.get(df_data['counterparty_code'])
            if cp_id:
                df = DueFromBank(
                    report_id=report.id, counterparty_id=cp_id,
                    placement_reference=df_data['placement_reference'],
                    currency=df_data['currency'], amount=df_data['amount'],
                    hkd_equivalent=df_data['hkd_equivalent'],
                    counterparty_category=df_data['counterparty_category'],
                    remaining_maturity_days=df_data['remaining_maturity_days'],
                    maturity_bucket=df_data['maturity_bucket'],
                    is_callable_on_demand=df_data['is_callable_on_demand']
                )
                db.session.add(df)
        
        for dt_data in data['due_to_banks']:
            cp_id = counterparty_map.get(dt_data['counterparty_code'])
            if cp_id:
                dt = DueToBank(
                    report_id=report.id, counterparty_id=cp_id,
                    borrowing_reference=dt_data['borrowing_reference'],
                    currency=dt_data['currency'], amount=dt_data['amount'],
                    hkd_equivalent=dt_data['hkd_equivalent'],
                    counterparty_category=dt_data['counterparty_category'],
                    remaining_maturity_days=dt_data['remaining_maturity_days'],
                    maturity_bucket=dt_data['maturity_bucket'],
                    is_callable_on_demand=dt_data['is_callable_on_demand']
                )
                db.session.add(dt)
        
        for ni_data in data['negotiable_instruments']:
            ni = NegotiableInstrument(
                report_id=report.id, instrument_code=ni_data['instrument_code'],
                instrument_type=ni_data['instrument_type'],
                issuer_type=ni_data['issuer_type'], issuer_country=ni_data['issuer_country'],
                holding_status=ni_data['holding_status'], currency=ni_data['currency'],
                face_value=ni_data['face_value'], book_value=ni_data['book_value'],
                hkd_equivalent=ni_data['hkd_equivalent'],
                remaining_maturity_days=ni_data['remaining_maturity_days'],
                maturity_bucket=ni_data['maturity_bucket']
            )
            db.session.add(ni)
        
        for repo_data in data['repo_transactions']:
            cp_id = counterparty_map.get(repo_data['counterparty_code'])
            if cp_id:
                repo = RepoTransaction(
                    report_id=report.id, counterparty_id=cp_id,
                    transaction_reference=repo_data['transaction_reference'],
                    transaction_type=repo_data['transaction_type'],
                    counterparty_category=repo_data['counterparty_category'],
                    currency=repo_data['currency'],
                    principal_amount=repo_data['principal_amount'],
                    hkd_equivalent=repo_data['hkd_equivalent'],
                    collateral_type=repo_data['collateral_type'],
                    trade_date=repo_data['trade_date'],
                    settlement_date=repo_data['settlement_date'],
                    is_open=repo_data['is_open']
                )
                db.session.add(repo)
        
        for gl_data in data['gl_accounts']:
            gl = GeneralLedgerAccount(
                report_id=report.id, gl_account_code=gl_data['gl_account_code'],
                gl_account_name=gl_data['gl_account_name'],
                account_category=gl_data['account_category'],
                currency=gl_data['currency'], balance=gl_data['balance'],
                hkd_equivalent=gl_data['hkd_equivalent'],
                is_specific_provision=gl_data['is_specific_provision'],
                is_general_provision=gl_data['is_general_provision']
            )
            db.session.add(gl)
        
        db.session.commit()
        print(f"✓ Loaded {len(data['counterparties'])} counterparties")
        print(f"✓ Loaded {len(data['deposit_accounts'])} deposits")
        print(f"✓ Loaded {len(data['loan_accounts'])} loans")
        print(f"✓ Loaded {len(data['due_from_banks'])} due from banks")
        print(f"✓ Loaded {len(data['due_to_banks'])} due to banks")
        print(f"✓ Loaded {len(data['negotiable_instruments'])} instruments")
        print(f"✓ Loaded {len(data['repo_transactions'])} repos")
        print(f"✓ Loaded {len(data['gl_accounts'])} GL accounts")
        
        # Run aggregation
        print("\n" + "="*60)
        print("RUNNING AGGREGATION ENGINE")
        print("="*60)
        engine = MABS1AggregationEngine(report.id)
        engine.aggregate_all()
        print("✓ Aggregation complete!")
        
        print("\n" + "="*60)
        print("SETUP COMPLETE!")
        print("="*60)
        print(f"\nAccess the report at: http://localhost:5000/reports/{report.id}")


if __name__ == '__main__':
    setup_test_data()
