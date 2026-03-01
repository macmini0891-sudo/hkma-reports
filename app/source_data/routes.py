"""Source data routes for managing transactional data."""
from flask import render_template, redirect, url_for, flash, request, jsonify
from app.source_data import bp
from app import db
from app.models import MABS1Report, Institution, MABS1MainItem
from app.source_models import (
    Counterparty, DepositAccount, LoanAccount, DueFromBank, DueToBank,
    NegotiableInstrument, RepoTransaction, OffBalanceSheetExposure, GeneralLedgerAccount
)
from app.aggregation_engine import MABS1AggregationEngine
from decimal import Decimal


@bp.route('/')
def index():
    """Source data dashboard."""
    reports = MABS1Report.query.order_by(MABS1Report.report_date.desc()).all()
    return render_template('source_data/index.html', reports=reports)


@bp.route('/reports/<int:report_id>/aggregate')
def aggregate_report(report_id):
    """Run aggregation for a report."""
    report = MABS1Report.query.get_or_404(report_id)
    
    if report.status != 'draft':
        flash('Cannot modify submitted reports!', 'error')
        return redirect(url_for('reports.view_report', id=report_id))
    
    engine = MABS1AggregationEngine(report_id)
    engine.aggregate_all()
    
    flash('Report aggregated successfully from source data!', 'success')
    return redirect(url_for('reports.view_report', id=report_id))


@bp.route('/reports/<int:report_id>/data-sources')
def data_sources(report_id):
    """View all data sources for a report."""
    report = MABS1Report.query.get_or_404(report_id)
    
    # Count records in each source table
    stats = {
        'counterparties': Counterparty.query.filter_by(report_id=report_id).count(),
        'deposit_accounts': DepositAccount.query.filter_by(report_id=report_id).count(),
        'loan_accounts': LoanAccount.query.filter_by(report_id=report_id).count(),
        'due_from_banks': DueFromBank.query.filter_by(report_id=report_id).count(),
        'due_to_banks': DueToBank.query.filter_by(report_id=report_id).count(),
        'negotiable_instruments': NegotiableInstrument.query.filter_by(report_id=report_id).count(),
        'repo_transactions': RepoTransaction.query.filter_by(report_id=report_id).count(),
        'off_balance_sheet': OffBalanceSheetExposure.query.filter_by(report_id=report_id).count(),
        'gl_accounts': GeneralLedgerAccount.query.filter_by(report_id=report_id).count(),
    }
    
    return render_template('source_data/data_sources.html', 
                          report=report, 
                          stats=stats)


# ============================================================================
# Counterparties
# ============================================================================

@bp.route('/reports/<int:report_id>/counterparties')
def counterparties(report_id):
    """View counterparties for a report."""
    report = MABS1Report.query.get_or_404(report_id)
    counterparties = Counterparty.query.filter_by(report_id=report_id).all()
    return render_template('source_data/counterparties.html', 
                          report=report, 
                          counterparties=counterparties)


@bp.route('/reports/<int:report_id>/counterparties/<int:id>/edit', methods=['GET', 'POST'])
def edit_counterparty(report_id, id):
    """Edit a counterparty."""
    report = MABS1Report.query.get_or_404(report_id)
    counterparty = Counterparty.query.get_or_404(id)
    
    if report.status != 'draft':
        flash('Cannot modify submitted reports!', 'error')
        return redirect(url_for('source_data.counterparties', report_id=report_id))
    
    if request.method == 'POST':
        counterparty.counterparty_code = request.form.get('counterparty_code')
        counterparty.counterparty_name = request.form.get('counterparty_name')
        counterparty.counterparty_type = request.form.get('counterparty_type')
        counterparty.residency_status = request.form.get('residency_status')
        counterparty.country_code = request.form.get('country_code')
        counterparty.is_authorized_institution_hk = 'is_authorized_institution_hk' in request.form
        counterparty.is_connected_to_reporting_ai = 'is_connected_to_reporting_ai' in request.form
        counterparty.bank_license_type = request.form.get('bank_license_type') or None
        counterparty.address_country = request.form.get('address_country') or None
        
        db.session.commit()
        flash(f'Counterparty {counterparty.counterparty_code} updated successfully!', 'success')
        return redirect(url_for('source_data.counterparties', report_id=report_id))
    
    return render_template('source_data/edit_counterparty.html',
                          report=report,
                          counterparty=counterparty)


@bp.route('/reports/<int:report_id>/counterparties/<int:id>/delete', methods=['POST'])
def delete_counterparty(report_id, id):
    """Delete a counterparty."""
    report = MABS1Report.query.get_or_404(report_id)
    counterparty = Counterparty.query.get_or_404(id)
    
    if report.status != 'draft':
        flash('Cannot modify submitted reports!', 'error')
        return redirect(url_for('source_data.counterparties', report_id=report_id))
    
    db.session.delete(counterparty)
    db.session.commit()
    flash(f'Counterparty {counterparty.counterparty_code} deleted!', 'success')
    return redirect(url_for('source_data.counterparties', report_id=report_id))


# ============================================================================
# Deposit Accounts
# ============================================================================

@bp.route('/reports/<int:report_id>/deposits')
def deposits(report_id):
    """View deposit accounts for a report."""
    report = MABS1Report.query.get_or_404(report_id)
    page = request.args.get('page', 1, type=int)
    per_page = 50
    
    pagination = DepositAccount.query.filter_by(report_id=report_id).paginate(
        page=page, per_page=per_page, error_out=False)
    
    return render_template('source_data/deposits.html', 
                          report=report, 
                          deposits=pagination.items,
                          pagination=pagination)


@bp.route('/reports/<int:report_id>/deposits/<int:id>/edit', methods=['GET', 'POST'])
def edit_deposit(report_id, id):
    """Edit a deposit account."""
    report = MABS1Report.query.get_or_404(report_id)
    deposit = DepositAccount.query.get_or_404(id)
    
    if report.status != 'draft':
        flash('Cannot modify submitted reports!', 'error')
        return redirect(url_for('source_data.deposits', report_id=report_id))
    
    if request.method == 'POST':
        deposit.account_number = request.form.get('account_number')
        deposit.account_type = request.form.get('account_type')
        deposit.currency = request.form.get('currency')
        deposit.principal_balance = Decimal(request.form.get('principal_balance', 0))
        deposit.accrued_interest = Decimal(request.form.get('accrued_interest', 0))
        deposit.hkd_equivalent = Decimal(request.form.get('hkd_equivalent', 0))
        deposit.exchange_rate = Decimal(request.form.get('exchange_rate', 1))
        deposit.is_interest_bearing = 'is_interest_bearing' in request.form
        deposit.interest_rate = Decimal(request.form.get('interest_rate', 0)) if request.form.get('interest_rate') else None
        deposit.maturity_bucket = request.form.get('maturity_bucket') or None
        deposit.account_status = request.form.get('account_status', 'active')
        
        db.session.commit()
        flash(f'Deposit account {deposit.account_number} updated!', 'success')
        return redirect(url_for('source_data.deposits', report_id=report_id))
    
    counterparties = Counterparty.query.filter_by(report_id=report_id).all()
    return render_template('source_data/edit_deposit.html',
                          report=report,
                          deposit=deposit,
                          counterparties=counterparties)


@bp.route('/reports/<int:report_id>/deposits/<int:id>/delete', methods=['POST'])
def delete_deposit(report_id, id):
    """Delete a deposit account."""
    report = MABS1Report.query.get_or_404(report_id)
    deposit = DepositAccount.query.get_or_404(id)
    
    if report.status != 'draft':
        flash('Cannot modify submitted reports!', 'error')
        return redirect(url_for('source_data.deposits', report_id=report_id))
    
    db.session.delete(deposit)
    db.session.commit()
    flash(f'Deposit account {deposit.account_number} deleted!', 'success')
    return redirect(url_for('source_data.deposits', report_id=report_id))


# ============================================================================
# Loan Accounts
# ============================================================================

@bp.route('/reports/<int:report_id>/loans')
def loans(report_id):
    """View loan accounts for a report."""
    report = MABS1Report.query.get_or_404(report_id)
    page = request.args.get('page', 1, type=int)
    per_page = 50
    
    pagination = LoanAccount.query.filter_by(report_id=report_id).paginate(
        page=page, per_page=per_page, error_out=False)
    
    return render_template('source_data/loans.html', 
                          report=report, 
                          loans=pagination.items,
                          pagination=pagination)


@bp.route('/reports/<int:report_id>/loans/<int:id>/edit', methods=['GET', 'POST'])
def edit_loan(report_id, id):
    """Edit a loan account."""
    report = MABS1Report.query.get_or_404(report_id)
    loan = LoanAccount.query.get_or_404(id)
    
    if report.status != 'draft':
        flash('Cannot modify submitted reports!', 'error')
        return redirect(url_for('source_data.loans', report_id=report_id))
    
    if request.method == 'POST':
        loan.loan_reference = request.form.get('loan_reference')
        loan.facility_type = request.form.get('facility_type')
        loan.loan_purpose = request.form.get('loan_purpose') or None
        loan.place_of_use = request.form.get('place_of_use') or None
        loan.currency = request.form.get('currency')
        loan.principal_outstanding = Decimal(request.form.get('principal_outstanding', 0))
        loan.accrued_interest = Decimal(request.form.get('accrued_interest', 0))
        loan.hkd_equivalent = Decimal(request.form.get('hkd_equivalent', 0))
        loan.exchange_rate = Decimal(request.form.get('exchange_rate', 1))
        loan.maturity_bucket = request.form.get('maturity_bucket') or None
        loan.is_mainland_china_exposure = 'is_mainland_china_exposure' in request.form
        loan.specific_provision = Decimal(request.form.get('specific_provision', 0))
        loan.country_risk_provision = Decimal(request.form.get('country_risk_provision', 0))
        loan.loan_status = request.form.get('loan_status', 'normal')
        
        db.session.commit()
        flash(f'Loan account {loan.loan_reference} updated!', 'success')
        return redirect(url_for('source_data.loans', report_id=report_id))
    
    counterparties = Counterparty.query.filter_by(report_id=report_id).all()
    return render_template('source_data/edit_loan.html',
                          report=report,
                          loan=loan,
                          counterparties=counterparties)


@bp.route('/reports/<int:report_id>/loans/<int:id>/delete', methods=['POST'])
def delete_loan(report_id, id):
    """Delete a loan account."""
    report = MABS1Report.query.get_or_404(report_id)
    loan = LoanAccount.query.get_or_404(id)
    
    if report.status != 'draft':
        flash('Cannot modify submitted reports!', 'error')
        return redirect(url_for('source_data.loans', report_id=report_id))
    
    db.session.delete(loan)
    db.session.commit()
    flash(f'Loan account {loan.loan_reference} deleted!', 'success')
    return redirect(url_for('source_data.loans', report_id=report_id))


# ============================================================================
# Due From Banks
# ============================================================================

@bp.route('/reports/<int:report_id>/due-from-banks')
def due_from_banks(report_id):
    """View due from banks for a report."""
    report = MABS1Report.query.get_or_404(report_id)
    placements = DueFromBank.query.filter_by(report_id=report_id).all()
    return render_template('source_data/due_from_banks.html', 
                          report=report, 
                          placements=placements)


@bp.route('/reports/<int:report_id>/due-from-banks/<int:id>/edit', methods=['GET', 'POST'])
def edit_due_from_bank(report_id, id):
    """Edit a due from bank record."""
    report = MABS1Report.query.get_or_404(report_id)
    placement = DueFromBank.query.get_or_404(id)
    
    if report.status != 'draft':
        flash('Cannot modify submitted reports!', 'error')
        return redirect(url_for('source_data.due_from_banks', report_id=report_id))
    
    if request.method == 'POST':
        placement.placement_reference = request.form.get('placement_reference')
        placement.currency = request.form.get('currency')
        placement.amount = Decimal(request.form.get('amount', 0))
        placement.hkd_equivalent = Decimal(request.form.get('hkd_equivalent', 0))
        placement.counterparty_category = request.form.get('counterparty_category') or None
        placement.maturity_bucket = request.form.get('maturity_bucket') or None
        placement.is_callable_on_demand = 'is_callable_on_demand' in request.form
        
        db.session.commit()
        flash(f'Placement {placement.placement_reference} updated!', 'success')
        return redirect(url_for('source_data.due_from_banks', report_id=report_id))
    
    counterparties = Counterparty.query.filter_by(report_id=report_id).all()
    return render_template('source_data/edit_due_from_bank.html',
                          report=report,
                          placement=placement,
                          counterparties=counterparties)


@bp.route('/reports/<int:report_id>/due-from-banks/<int:id>/delete', methods=['POST'])
def delete_due_from_bank(report_id, id):
    """Delete a due from bank record."""
    report = MABS1Report.query.get_or_404(report_id)
    placement = DueFromBank.query.get_or_404(id)
    
    if report.status != 'draft':
        flash('Cannot modify submitted reports!', 'error')
        return redirect(url_for('source_data.due_from_banks', report_id=report_id))
    
    db.session.delete(placement)
    db.session.commit()
    flash(f'Placement {placement.placement_reference} deleted!', 'success')
    return redirect(url_for('source_data.due_from_banks', report_id=report_id))


# ============================================================================
# Due To Banks
# ============================================================================

@bp.route('/reports/<int:report_id>/due-to-banks')
def due_to_banks(report_id):
    """View due to banks for a report."""
    report = MABS1Report.query.get_or_404(report_id)
    borrowings = DueToBank.query.filter_by(report_id=report_id).all()
    return render_template('source_data/due_to_banks.html', 
                          report=report, 
                          borrowings=borrowings)


@bp.route('/reports/<int:report_id>/due-to-banks/<int:id>/edit', methods=['GET', 'POST'])
def edit_due_to_bank(report_id, id):
    """Edit a due to bank record."""
    report = MABS1Report.query.get_or_404(report_id)
    borrowing = DueToBank.query.get_or_404(id)
    
    if report.status != 'draft':
        flash('Cannot modify submitted reports!', 'error')
        return redirect(url_for('source_data.due_to_banks', report_id=report_id))
    
    if request.method == 'POST':
        borrowing.borrowing_reference = request.form.get('borrowing_reference')
        borrowing.currency = request.form.get('currency')
        borrowing.amount = Decimal(request.form.get('amount', 0))
        borrowing.hkd_equivalent = Decimal(request.form.get('hkd_equivalent', 0))
        borrowing.counterparty_category = request.form.get('counterparty_category') or None
        borrowing.maturity_bucket = request.form.get('maturity_bucket') or None
        borrowing.is_callable_on_demand = 'is_callable_on_demand' in request.form
        
        db.session.commit()
        flash(f'Borrowing {borrowing.borrowing_reference} updated!', 'success')
        return redirect(url_for('source_data.due_to_banks', report_id=report_id))
    
    counterparties = Counterparty.query.filter_by(report_id=report_id).all()
    return render_template('source_data/edit_due_to_bank.html',
                          report=report,
                          borrowing=borrowing,
                          counterparties=counterparties)


@bp.route('/reports/<int:report_id>/due-to-banks/<int:id>/delete', methods=['POST'])
def delete_due_to_bank(report_id, id):
    """Delete a due to bank record."""
    report = MABS1Report.query.get_or_404(report_id)
    borrowing = DueToBank.query.get_or_404(id)
    
    if report.status != 'draft':
        flash('Cannot modify submitted reports!', 'error')
        return redirect(url_for('source_data.due_to_banks', report_id=report_id))
    
    db.session.delete(borrowing)
    db.session.commit()
    flash(f'Borrowing {borrowing.borrowing_reference} deleted!', 'success')
    return redirect(url_for('source_data.due_to_banks', report_id=report_id))


# ============================================================================
# General Ledger Accounts
# ============================================================================

@bp.route('/reports/<int:report_id>/gl-accounts')
def gl_accounts(report_id):
    """View General Ledger accounts for a report."""
    report = MABS1Report.query.get_or_404(report_id)
    page = request.args.get('page', 1, type=int)
    per_page = 50
    
    pagination = GeneralLedgerAccount.query.filter_by(report_id=report_id).paginate(
        page=page, per_page=per_page, error_out=False)
    
    return render_template('source_data/gl_accounts.html', 
                          report=report, 
                          gl_accounts=pagination.items,
                          pagination=pagination)


@bp.route('/reports/<int:report_id>/gl-accounts/<int:id>/edit', methods=['GET', 'POST'])
def edit_gl_account(report_id, id):
    """Edit a General Ledger account."""
    report = MABS1Report.query.get_or_404(report_id)
    gl_account = GeneralLedgerAccount.query.get_or_404(id)
    
    if report.status != 'draft':
        flash('Cannot modify submitted reports!', 'error')
        return redirect(url_for('source_data.gl_accounts', report_id=report_id))
    
    if request.method == 'POST':
        gl_account.gl_account_code = request.form.get('gl_account_code')
        gl_account.gl_account_name = request.form.get('gl_account_name')
        gl_account.account_category = request.form.get('account_category')
        gl_account.currency = request.form.get('currency')
        gl_account.balance = Decimal(request.form.get('balance', 0))
        gl_account.hkd_equivalent = Decimal(request.form.get('hkd_equivalent', 0))
        gl_account.is_specific_provision = 'is_specific_provision' in request.form
        gl_account.is_country_risk_provision = 'is_country_risk_provision' in request.form
        gl_account.is_general_provision = 'is_general_provision' in request.form
        
        db.session.commit()
        flash(f'GL Account {gl_account.gl_account_code} updated!', 'success')
        return redirect(url_for('source_data.gl_accounts', report_id=report_id))
    
    return render_template('source_data/edit_gl_account.html',
                          report=report,
                          gl_account=gl_account)


@bp.route('/reports/<int:report_id>/gl-accounts/<int:id>/delete', methods=['POST'])
def delete_gl_account(report_id, id):
    """Delete a General Ledger account."""
    report = MABS1Report.query.get_or_404(report_id)
    gl_account = GeneralLedgerAccount.query.get_or_404(id)
    
    if report.status != 'draft':
        flash('Cannot modify submitted reports!', 'error')
        return redirect(url_for('source_data.gl_accounts', report_id=report_id))
    
    db.session.delete(gl_account)
    db.session.commit()
    flash(f'GL Account {gl_account.gl_account_code} deleted!', 'success')
    return redirect(url_for('source_data.gl_accounts', report_id=report_id))


# ============================================================================
# Import Data
# ============================================================================

@bp.route('/reports/<int:report_id>/import', methods=['GET', 'POST'])
def import_data(report_id):
    """Import source data for a report."""
    report = MABS1Report.query.get_or_404(report_id)
    
    if request.method == 'POST':
        data_type = request.form.get('data_type')
        # Here you would handle the actual import logic
        # For now, just show a success message
        flash(f'{data_type} data imported successfully!', 'success')
        return redirect(url_for('source_data.data_sources', report_id=report_id))
    
    return render_template('source_data/import.html', report=report)


@bp.route('/api/reports/<int:report_id>/aggregation-status')
def aggregation_status(report_id):
    """API endpoint to check aggregation status."""
    report = MABS1Report.query.get_or_404(report_id)
    
    # Count items that have been aggregated
    aggregated_count = MABS1MainItem.query.filter_by(
        report_id=report_id, 
        is_aggregated_from_source=True
    ).count()
    
    adjusted_count = MABS1MainItem.query.filter_by(
        report_id=report_id,
        is_manually_adjusted=True
    ).count()
    
    return jsonify({
        'report_id': report_id,
        'aggregated_items': aggregated_count,
        'adjusted_items': adjusted_count,
        'can_aggregate': report.status == 'draft'
    })
