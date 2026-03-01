"""
Source System Data Models for HKMA Regulatory Reporting.

These models represent the actual data structures that Authorized Institutions (AIs) 
have in their core banking systems. Data from these source tables are aggregated 
to produce the MA(BS)1 regulatory return.
"""
from datetime import datetime, date
from decimal import Decimal
from app import db


class Counterparty(db.Model):
    """
    Counterparties - Banks, customers, and other entities the institution has 
    relationships with. This maps to both on-balance sheet and off-balance sheet exposures.
    """
    __tablename__ = 'counterparties'
    
    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey('mabs1_reports.id'), nullable=False)
    
    # Counterparty Identification
    counterparty_code = db.Column(db.String(50), nullable=False)
    counterparty_name = db.Column(db.String(200), nullable=False)
    counterparty_type = db.Column(db.String(50), nullable=False)  # 'bank', 'non_bank', 'individual', 'corporate', 'government'
    
    # Residency (for Part X breakdown)
    residency_status = db.Column(db.String(30), nullable=False)  # 'hk_resident', 'non_hk_resident'
    country_code = db.Column(db.String(10), nullable=False)  # 'HK', 'CN', 'US', 'JP', 'UK', 'OTH'
    
    # For banks - authorization status
    is_authorized_institution_hk = db.Column(db.Boolean, default=False)
    is_connected_to_reporting_ai = db.Column(db.Boolean, default=False)
    bank_license_type = db.Column(db.String(50), nullable=True)  # 'licensed_bank', 'restricted_licence', 'deposit_taking'
    
    # Address/Location
    address_country = db.Column(db.String(100), nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    loan_accounts = db.relationship('LoanAccount', backref='counterparty', lazy='dynamic')
    deposit_accounts = db.relationship('DepositAccount', backref='counterparty', lazy='dynamic')
    due_from_entries = db.relationship('DueFromBank', backref='counterparty', lazy='dynamic')
    due_to_entries = db.relationship('DueToBank', backref='counterparty', lazy='dynamic')
    
    def __repr__(self):
        return f'<Counterparty {self.counterparty_code}: {self.counterparty_name}>'


class DepositAccount(db.Model):
    """
    Deposit accounts - demand deposits, savings deposits, time deposits.
    Maps to MA(BS)1 Item 6 (Deposits from customers) and Item 8 (Due to banks).
    """
    __tablename__ = 'deposit_accounts'
    
    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey('mabs1_reports.id'), nullable=False)
    counterparty_id = db.Column(db.Integer, db.ForeignKey('counterparties.id'), nullable=True)
    
    # Account Identification
    account_number = db.Column(db.String(50), nullable=False)
    account_type = db.Column(db.String(50), nullable=False)  # 'demand', 'savings', 'time', 'call', 'notice'
    
    # Interest characteristics
    is_interest_bearing = db.Column(db.Boolean, default=True)
    interest_rate = db.Column(db.Numeric(10, 4), nullable=True)
    
    # Currency and Amount
    currency = db.Column(db.String(10), nullable=False)  # 'HKD', 'USD', 'CNY', etc.
    principal_balance = db.Column(db.Numeric(18, 2), default=0)  # Book value
    accrued_interest = db.Column(db.Numeric(18, 2), default=0)
    
    # HK$ equivalent
    hkd_equivalent = db.Column(db.Numeric(18, 2), default=0)
    exchange_rate = db.Column(db.Numeric(18, 8), default=1)
    
    # Maturity information (for time/call/notice deposits)
    original_maturity_date = db.Column(db.Date, nullable=True)
    remaining_maturity_days = db.Column(db.Integer, nullable=True)  # Calculated as of report date
    maturity_bucket = db.Column(db.String(50), nullable=True)  # 'on_demand', 'up_to_1_month', '1_to_3_months', '3_to_12_months', 'over_1_year'
    
    # Account status
    account_status = db.Column(db.String(20), default='active')  # 'active', 'dormant', 'closed'
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<DepositAccount {self.account_number}: {self.principal_balance} {self.currency}>'


class LoanAccount(db.Model):
    """
    Loan accounts - loans and advances to customers.
    Maps to MA(BS)1 Item 15 (Loans and advances to customers).
    """
    __tablename__ = 'loan_accounts'
    
    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey('mabs1_reports.id'), nullable=False)
    counterparty_id = db.Column(db.Integer, db.ForeignKey('counterparties.id'), nullable=True)
    
    # Loan Identification
    loan_reference = db.Column(db.String(50), nullable=False)
    facility_type = db.Column(db.String(100), nullable=False)  # 'overdraft', 'term_loan', 'trade_finance', 'mortgage'
    
    # Loan Purpose (for categorization)
    loan_purpose = db.Column(db.String(100), nullable=True)  # 'import_export', 'merchandising_trade', 'use_in_hk', 'use_outside_hk', 'unknown'
    place_of_use = db.Column(db.String(100), nullable=True)  # 'HK', 'outside_HK', 'unknown'
    
    # Currency and Amounts
    currency = db.Column(db.String(10), nullable=False)
    principal_outstanding = db.Column(db.Numeric(18, 2), default=0)
    accrued_interest = db.Column(db.Numeric(18, 2), default=0)
    
    # HK$ equivalent
    hkd_equivalent = db.Column(db.Numeric(18, 2), default=0)
    exchange_rate = db.Column(db.Numeric(18, 8), default=1)
    
    # Maturity information
    original_maturity_date = db.Column(db.Date, nullable=True)
    remaining_maturity_days = db.Column(db.Integer, nullable=True)
    maturity_bucket = db.Column(db.String(50), nullable=True)  # 'on_demand', 'up_to_1_month', '1_to_3_months', '3_to_12_months', 'over_1_year'
    
    # For Mainland China exposure (Part IX, X, and M5 in other returns)
    is_mainland_china_exposure = db.Column(db.Boolean, default=False)
    mainland_customer_type = db.Column(db.String(50), nullable=True)  # 'public_sector', 'corporates', 'individuals', 'others'
    mainland_purpose = db.Column(db.String(50), nullable=True)  # 'trade_financing', 'project_loans', 'property', 'other_business', 'personal'
    
    # Provisions
    specific_provision = db.Column(db.Numeric(18, 2), default=0)
    country_risk_provision = db.Column(db.Numeric(18, 2), default=0)
    
    # Loan status
    loan_status = db.Column(db.String(20), default='normal')  # 'normal', 'past_due', 'impaired'
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<LoanAccount {self.loan_reference}: {self.principal_outstanding} {self.currency}>'


class DueFromBank(db.Model):
    """
    Amounts due from banks (placements, interbank loans).
    Maps to MA(BS)1 Item 17 (Due from banks).
    """
    __tablename__ = 'due_from_banks'
    
    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey('mabs1_reports.id'), nullable=False)
    counterparty_id = db.Column(db.Integer, db.ForeignKey('counterparties.id'), nullable=True)
    
    # Placement details
    placement_reference = db.Column(db.String(50), nullable=False)
    
    # Currency and Amount
    currency = db.Column(db.String(10), nullable=False)
    amount = db.Column(db.Numeric(18, 2), default=0)
    hkd_equivalent = db.Column(db.Numeric(18, 2), default=0)
    
    # Maturity
    placement_date = db.Column(db.Date, nullable=True)
    maturity_date = db.Column(db.Date, nullable=True)
    remaining_maturity_days = db.Column(db.Integer, nullable=True)
    maturity_bucket = db.Column(db.String(50), nullable=True)
    is_callable_on_demand = db.Column(db.Boolean, default=False)
    
    # Category (for mapping to MA(BS)1 17.1, 17.2, 17.3, 17.4)
    counterparty_category = db.Column(db.String(50), nullable=True)  # 'connected_ai_hk', 'other_ai_hk', 'overseas_office', 'other_bank_outside_hk'
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<DueFromBank {self.placement_reference}: {self.amount} {self.currency}>'


class DueToBank(db.Model):
    """
    Amounts due to banks (takings, interbank borrowings).
    Maps to MA(BS)1 Item 8 (Due to banks).
    """
    __tablename__ = 'due_to_banks'
    
    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey('mabs1_reports.id'), nullable=False)
    counterparty_id = db.Column(db.Integer, db.ForeignKey('counterparties.id'), nullable=True)
    
    # Borrowing details
    borrowing_reference = db.Column(db.String(50), nullable=False)
    
    # Currency and Amount
    currency = db.Column(db.String(10), nullable=False)
    amount = db.Column(db.Numeric(18, 2), default=0)
    hkd_equivalent = db.Column(db.Numeric(18, 2), default=0)
    
    # Maturity
    borrowing_date = db.Column(db.Date, nullable=True)
    maturity_date = db.Column(db.Date, nullable=True)
    remaining_maturity_days = db.Column(db.Integer, nullable=True)
    maturity_bucket = db.Column(db.String(50), nullable=True)
    is_callable_on_demand = db.Column(db.Boolean, default=False)
    
    # Category (for mapping to MA(BS)1 8.1, 8.2, 8.3, 8.4)
    counterparty_category = db.Column(db.String(50), nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<DueToBank {self.borrowing_reference}: {self.amount} {self.currency}>'


class NegotiableInstrument(db.Model):
    """
    Negotiable debt instruments - NCDs, bills, bonds held or issued.
    Maps to MA(BS)1 Items 9 (issued), 18 (NCDs held), 19 (other debt instruments held).
    """
    __tablename__ = 'negotiable_instruments'
    
    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey('mabs1_reports.id'), nullable=False)
    
    # Instrument Identification
    instrument_code = db.Column(db.String(50), nullable=False)
    instrument_type = db.Column(db.String(50), nullable=False)  # 'ncd', 'government_bond', 'floating_rate_note', 'commercial_paper', 'acceptance', 'bill'
    
    # Issuer information
    issuer_type = db.Column(db.String(50), nullable=False)  # 'licensed_bank_hk', 'rlb_hk', 'dtc_hk', 'bank_outside_hk', 'non_bank_hk', 'non_bank_outside_hk', 'government'
    issuer_country = db.Column(db.String(10), nullable=False)
    
    # Holding status
    holding_status = db.Column(db.String(20), nullable=False)  # 'issued_by_ai', 'held_by_ai'
    
    # Currency and Amount
    currency = db.Column(db.String(10), nullable=False)
    face_value = db.Column(db.Numeric(18, 2), default=0)
    book_value = db.Column(db.Numeric(18, 2), default=0)
    hkd_equivalent = db.Column(db.Numeric(18, 2), default=0)
    
    # Maturity
    issue_date = db.Column(db.Date, nullable=True)
    maturity_date = db.Column(db.Date, nullable=True)
    remaining_maturity_days = db.Column(db.Integer, nullable=True)
    maturity_bucket = db.Column(db.String(50), nullable=True)
    
    # For repos/reverse repos (Part V)
    is_under_repo = db.Column(db.Boolean, default=False)  # Sold under repo
    is_under_reverse_repo = db.Column(db.Boolean, default=False)  # Acquired under reverse repo
    is_unmatured_purchase = db.Column(db.Boolean, default=False)
    is_unmatured_sale = db.Column(db.Boolean, default=False)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<NegotiableInstrument {self.instrument_code}: {self.book_value} {self.currency}>'


class RepoTransaction(db.Model):
    """
    Repo and reverse repo transactions.
    Maps to MA(BS)1 Items 7 (payable under repos), 16 (receivable under reverse repos), and Part V.
    """
    __tablename__ = 'repo_transactions'
    
    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey('mabs1_reports.id'), nullable=False)
    counterparty_id = db.Column(db.Integer, db.ForeignKey('counterparties.id'), nullable=True)
    
    # Transaction details
    transaction_reference = db.Column(db.String(50), nullable=False)
    transaction_type = db.Column(db.String(20), nullable=False)  # 'repo', 'reverse_repo'
    
    # Counterparty category for mapping
    counterparty_category = db.Column(db.String(50), nullable=False)  # 'ai_hk', 'bank_outside_hk', 'non_bank'
    
    # Currency and Amount
    currency = db.Column(db.String(10), nullable=False)
    principal_amount = db.Column(db.Numeric(18, 2), default=0)
    hkd_equivalent = db.Column(db.Numeric(18, 2), default=0)
    
    # Collateral securities
    collateral_type = db.Column(db.String(50), nullable=True)  # 'government_bond', 'ncd', 'other_debt'
    collateral_value = db.Column(db.Numeric(18, 2), default=0)
    
    # Dates
    trade_date = db.Column(db.Date, nullable=False)
    settlement_date = db.Column(db.Date, nullable=False)
    maturity_date = db.Column(db.Date, nullable=True)
    
    # Status
    is_open = db.Column(db.Boolean, default=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<RepoTransaction {self.transaction_reference}: {self.transaction_type} {self.principal_amount}>'


class OffBalanceSheetExposure(db.Model):
    """
    Off-balance sheet exposures.
    Maps to MA(BS)1 Part VIII.
    """
    __tablename__ = 'off_balance_sheet_exposures'
    
    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey('mabs1_reports.id'), nullable=False)
    counterparty_id = db.Column(db.Integer, db.ForeignKey('counterparties.id'), nullable=True)
    
    # Exposure details
    exposure_reference = db.Column(db.String(50), nullable=False)
    exposure_type = db.Column(db.String(100), nullable=False)
    # 'direct_credit_substitute', 'transaction_contingent', 'trade_contingent', 
    # 'repo_agreement', 'note_issuance_facility', 'commitment_under_1yr', 'commitment_over_1yr',
    # 'exchange_rate_contract', 'interest_rate_contract', 'equity_contract', 'precious_metals', 'commodities'
    
    # Principal amount
    currency = db.Column(db.String(10), nullable=False)
    principal_amount = db.Column(db.Numeric(18, 2), default=0)
    hkd_equivalent = db.Column(db.Numeric(18, 2), default=0)
    
    # Credit conversion factor applied
    credit_conversion_factor = db.Column(db.Numeric(5, 2), default=1.0)
    credit_risk_equivalent = db.Column(db.Numeric(18, 2), default=0)
    
    # Original maturity (for commitments)
    original_maturity_months = db.Column(db.Integer, nullable=True)
    is_cancellable = db.Column(db.Boolean, default=False)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<OffBalanceSheetExposure {self.exposure_reference}: {self.exposure_type} {self.principal_amount}>'


class GeneralLedgerAccount(db.Model):
    """
    General Ledger accounts for capital, reserves, fixed assets, etc.
    Maps to MA(BS)1 Items 1 (Capital), 10 (Other liabilities), 22 (Other assets), etc.
    """
    __tablename__ = 'general_ledger_accounts'
    
    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey('mabs1_reports.id'), nullable=False)
    
    # GL Account details
    gl_account_code = db.Column(db.String(50), nullable=False)
    gl_account_name = db.Column(db.String(200), nullable=False)
    
    # Account type for MA(BS)1 mapping
    account_category = db.Column(db.String(100), nullable=False)
    # 'capital', 'reserves', 'retained_earnings', 'qualifying_capital', 'other_capital',
    # 'accrued_interest_receivable', 'accrued_interest_payable', 'suspense',
    # 'fixed_assets', 'bank_premises', 'investments', 'provisions'
    
    # Balance
    currency = db.Column(db.String(10), nullable=False)
    balance = db.Column(db.Numeric(18, 2), default=0)  # Positive for assets, negative for liabilities
    hkd_equivalent = db.Column(db.Numeric(18, 2), default=0)
    
    # Specific categorization
    is_specific_provision = db.Column(db.Boolean, default=False)
    is_country_risk_provision = db.Column(db.Boolean, default=False)
    is_general_provision = db.Column(db.Boolean, default=False)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<GLAccount {self.gl_account_code}: {self.balance} {self.currency}>'


class ForeignCurrencySwapDeposit(db.Model):
    """
    Foreign currency swap deposits from customers.
    Maps to MA(BS)1 Part III.
    """
    __tablename__ = 'foreign_currency_swap_deposits'
    
    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey('mabs1_reports.id'), nullable=False)
    counterparty_id = db.Column(db.Integer, db.ForeignKey('counterparties.id'), nullable=True)
    
    # Swap details
    transaction_reference = db.Column(db.String(50), nullable=False)
    
    # Currency and amounts
    currency = db.Column(db.String(10), nullable=False)
    amount = db.Column(db.Numeric(18, 2), default=0)
    hkd_equivalent = db.Column(db.Numeric(18, 2), default=0)
    
    # Swap type for aggregation
    swap_type = db.Column(db.String(50), nullable=True)  # 'fx_swap', 'hkd_offshore'
    
    # Maturity information
    remaining_maturity_days = db.Column(db.Integer, nullable=True)
    maturity_bucket = db.Column(db.String(50), nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class NCDChange(db.Model):
    """
    Changes in NCDs during the month.
    Maps to MA(BS)1 Part IV.
    """
    __tablename__ = 'ncd_changes'
    
    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey('mabs1_reports.id'), nullable=False)
    
    # Transaction reference
    transaction_reference = db.Column(db.String(50), nullable=False)
    
    # Change type
    change_type = db.Column(db.String(50), nullable=False)
    # 'issued', 'redemption', 'repurchase', 'sale_repurchased', 'secondary_purchase', 'secondary_sale', 'final_redemption'
    
    # Issuer information
    issuer_type = db.Column(db.String(50), nullable=False)  # 'licensed_bank_hk', 'rlb_hk', 'dtc_hk', 'bank_outside_hk'
    issuer_country = db.Column(db.String(10), nullable=True)
    
    # Market location
    market_location = db.Column(db.String(50), nullable=True)  # 'hk', 'outside_hk'
    
    # Interest type
    interest_type = db.Column(db.String(20), nullable=True)  # 'floating', 'fixed'
    
    # Amount
    currency = db.Column(db.String(10), nullable=False)
    amount = db.Column(db.Numeric(18, 2), default=0)
    hkd_equivalent = db.Column(db.Numeric(18, 2), default=0)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class SecuritiesValue(db.Model):
    """
    Values of securities for Part V.
    Maps to MA(BS)1 Part V.
    """
    __tablename__ = 'securities_values'
    
    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey('mabs1_reports.id'), nullable=False)
    
    # Transaction reference
    transaction_reference = db.Column(db.String(50), nullable=False)
    
    # Transaction type
    transaction_type = db.Column(db.String(100), nullable=False)
    # 'sold_under_repo', 'unmatured_purchase', 'acquired_under_reverse_repo', 'unmatured_sale'
    
    # Security type
    security_type = db.Column(db.String(50), nullable=False)  # 'government_bond', 'ncd', 'other_debt'
    
    # For NCDs - issuer
    issuer_type = db.Column(db.String(50), nullable=True)  # 'licensed_bank_hk', 'rlb_hk', 'dtc_hk', 'bank_outside_hk'
    
    # Amount
    currency = db.Column(db.String(10), nullable=False)
    amount = db.Column(db.Numeric(18, 2), default=0)
    hkd_equivalent = db.Column(db.Numeric(18, 2), default=0)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class MarketMakerShortPosition(db.Model):
    """
    Market makers' short positions in HK Government securities.
    Maps to MA(BS)1 Part VI.
    """
    __tablename__ = 'market_maker_short_positions'
    
    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey('mabs1_reports.id'), nullable=False)
    counterparty_id = db.Column(db.Integer, db.ForeignKey('counterparties.id'), nullable=True)
    
    # Position reference
    position_reference = db.Column(db.String(50), nullable=False)
    
    # Short position amount
    currency = db.Column(db.String(10), nullable=False)
    amount = db.Column(db.Numeric(18, 2), default=0)
    hkd_equivalent = db.Column(db.Numeric(18, 2), default=0)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class ResidentialMortgage(db.Model):
    """
    Residential mortgage loans.
    Maps to MA(BS)1 Part VII.
    """
    __tablename__ = 'residential_mortgages'
    
    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey('mabs1_reports.id'), nullable=False)
    
    # Loan reference
    loan_reference = db.Column(db.String(50), nullable=False)
    
    # Loan type
    loan_type = db.Column(db.String(50), nullable=False)  # 'mortgage_loan', 'mbs', 'participation'
    
    # Principal outstanding
    principal_outstanding = db.Column(db.Numeric(18, 2), default=0)
    hkd_equivalent = db.Column(db.Numeric(18, 2), default=0)
    
    # Collateral info
    has_collateral = db.Column(db.Boolean, default=False)
    loan_to_value_ratio = db.Column(db.Numeric(5, 2), nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
