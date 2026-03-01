"""
MA(BS)1 Aggregation Engine.

This module aggregates source system data (counterparties, loans, deposits, etc.)
into MA(BS)1 report line items based on HKMA mapping rules.
"""
from decimal import Decimal
from collections import defaultdict
from app import db
from app.models import MABS1MainItem, MABS1CountryBreakdown
from app.source_models import (
    Counterparty, DepositAccount, LoanAccount, DueFromBank, DueToBank,
    NegotiableInstrument, RepoTransaction, OffBalanceSheetExposure, GeneralLedgerAccount,
    ForeignCurrencySwapDeposit, NCDChange, SecuritiesValue, MarketMakerShortPosition,
    ResidentialMortgage
)


class MABS1AggregationEngine:
    """
    Engine to aggregate source system data into MA(BS)1 report format.
    """
    
    def __init__(self, report_id):
        self.report_id = report_id
        self.results = defaultdict(lambda: {
            'hkd': Decimal('0'),
            'usd': Decimal('0'),
            'other': Decimal('0'),
            'total': Decimal('0')
        })
    
    def aggregate_all(self):
        """Run complete aggregation for all MA(BS)1 items."""
        self.aggregate_liabilities()
        self.aggregate_assets()
        self.aggregate_country_breakdown()
        self.aggregate_residency_breakdown()
        self.aggregate_memorandum_items()
        self.save_results()
    
    def aggregate_liabilities(self):
        """Aggregate Part I - Liabilities (Items 1-11)."""
        
        # Item 1: Capital and reserves - from GL accounts
        self._aggregate_gl_accounts('1.1', ['capital'])
        self._aggregate_gl_accounts('1.2', ['reserves'])
        self._aggregate_gl_accounts('1.3', ['retained_earnings'])
        
        # Item 2: Qualifying capital instruments
        self._aggregate_gl_accounts('2', ['qualifying_capital'])
        
        # Item 3: Other capital-type instruments
        self._aggregate_gl_accounts('3', ['other_capital'])
        
        # Item 4: Notes in circulation - from GL
        self._aggregate_gl_accounts('4', ['notes_in_circulation'])
        
        # Item 5: Due to Exchange Fund - from DueToBank
        self._aggregate_due_to_exchange_fund()
        
        # Item 6: Deposits from customers
        self._aggregate_deposits_from_customers()
        
        # Item 7: Amount payable under repos
        self._aggregate_repos_payable()
        
        # Item 8: Due to banks (interbank)
        self._aggregate_due_to_banks()
        
        # Item 9: Negotiable debt instruments issued
        self._aggregate_ncds_issued()
        
        # Item 10: Other liabilities
        self._aggregate_other_liabilities()
        
        # Calculate Item 11: Total liabilities (will be calculated in save_results)
    
    def aggregate_assets(self):
        """Aggregate Part II - Assets (Items 12-25)."""
        
        # Item 12: Cash - from GL
        self._aggregate_gl_accounts('12', ['cash'])
        
        # Item 13: Government certificate of indebtedness
        self._aggregate_gl_accounts('13', ['govt_certificate'])
        
        # Item 14: Due from Exchange Fund
        self._aggregate_due_from_exchange_fund()
        
        # Item 15: Loans and advances to customers
        self._aggregate_loans_to_customers()
        
        # Item 16: Amount receivable under reverse repos
        self._aggregate_reverse_repos()
        
        # Item 17: Due from banks
        self._aggregate_due_from_banks()
        
        # Item 18: NCDs held
        self._aggregate_ncds_held()
        
        # Item 19: Other negotiable debt instruments held
        self._aggregate_other_debt_instruments()
        
        # Item 20: Investments - broken down by listed/unlisted
        self._aggregate_gl_accounts('20.1a', ['investments_listed'])
        self._aggregate_gl_accounts('20.1b', ['investments_unlisted'])
        self._aggregate_gl_accounts('20.2', ['other_investments'])
        
        # Item 21: Interests in land and buildings
        self._aggregate_gl_accounts('21.1', ['land_buildings_premises'])
        self._aggregate_gl_accounts('21.2', ['land_buildings_other'])
        
        # Item 22: Other assets
        self._aggregate_other_assets()
        
        # Item 24: Provisions
        self._aggregate_provisions()
        
        # Items 23 and 25 are calculated totals
    
    def aggregate_country_breakdown(self):
        """Aggregate Part IX - Country breakdown."""
        
        # For each country, calculate liabilities to banks, liabilities to non-banks,
        # claims on banks, and claims on non-banks
        # Map Part IX country names to counterparty country codes
        country_mapping = {
            'mainland_china': 'CN',
            'japan': 'JP',
            'united_states': 'US',
            'united_kingdom': 'UK',
            'all_other': 'OTH'
        }
        
        for country, country_code in country_mapping.items():
            # Get counterparties in this country
            counterparties = Counterparty.query.filter_by(
                report_id=self.report_id,
                country_code=country_code
            ).all()
            
            cp_ids = [cp.id for cp in counterparties]
            
            # Liabilities to banks outside HK
            if country != 'all_other':
                bank_cp = [cp.id for cp in counterparties if cp.counterparty_type == 'bank']
                self._aggregate_country_item(
                    'liabilities_to_banks', country,
                    DueToBank.query.filter(
                        DueToBank.report_id == self.report_id,
                        DueToBank.counterparty_id.in_(bank_cp)
                    ).all()
                )
                
                # Liabilities to non-banks
                non_bank_cp = [cp.id for cp in counterparties if cp.counterparty_type != 'bank']
                self._aggregate_country_item(
                    'liabilities_to_non_banks', country,
                    DueToBank.query.filter(
                        DueToBank.report_id == self.report_id,
                        DueToBank.counterparty_id.in_(non_bank_cp)
                    ).all()
                )
                
                # Claims on banks
                self._aggregate_country_item(
                    'claims_on_banks', country,
                    DueFromBank.query.filter(
                        DueFromBank.report_id == self.report_id,
                        DueFromBank.counterparty_id.in_(bank_cp)
                    ).all()
                )
                
                # Claims on non-banks
                self._aggregate_country_item(
                    'claims_on_non_banks', country,
                    LoanAccount.query.filter(
                        LoanAccount.report_id == self.report_id,
                        LoanAccount.counterparty_id.in_(non_bank_cp)
                    ).all()
                )
            else:
                # For 'all_other', aggregate all OTH countries
                bank_cp = [cp.id for cp in counterparties if cp.counterparty_type == 'bank']
                self._aggregate_country_item(
                    'liabilities_to_banks', country,
                    DueToBank.query.filter(
                        DueToBank.report_id == self.report_id,
                        DueToBank.counterparty_id.in_(bank_cp)
                    ).all()
                )
                
                non_bank_cp = [cp.id for cp in counterparties if cp.counterparty_type != 'bank']
                self._aggregate_country_item(
                    'liabilities_to_non_banks', country,
                    DueToBank.query.filter(
                        DueToBank.report_id == self.report_id,
                        DueToBank.counterparty_id.in_(non_bank_cp)
                    ).all()
                )
                
                self._aggregate_country_item(
                    'claims_on_banks', country,
                    DueFromBank.query.filter(
                        DueFromBank.report_id == self.report_id,
                        DueFromBank.counterparty_id.in_(bank_cp)
                    ).all()
                )
                
                self._aggregate_country_item(
                    'claims_on_non_banks', country,
                    LoanAccount.query.filter(
                        LoanAccount.report_id == self.report_id,
                        LoanAccount.counterparty_id.in_(non_bank_cp)
                    ).all()
                )
    
    def aggregate_residency_breakdown(self):
        """Aggregate Part X - Residency breakdown."""
        from app.models import MABS1ResidencyBreakdown
        
        # Part X Items and their mapping to source data:
        # X.1 (6.1): Demand deposits - from DepositAccount
        # X.2 (6.2): Savings deposits - from DepositAccount
        # X.3 (6.3): Time/call/notice deposits - from DepositAccount
        # X.4 (7.3): Repos payable to non-banks - from RepoTransaction
        # X.5 (9.1): NCDs issued - from NegotiableInstrument
        # X.6 (15.7): Loans to customers - from LoanAccount
        # X.7 (16.3): Reverse repos from non-banks - from RepoTransaction
        # X.8 (19.2b): Acceptances and bills - from NegotiableInstrument
        # X.9 (20.3): Total investments - from GeneralLedgerAccount
        
        for residency in ['hk_residents', 'non_hk_residents']:
            # Get counterparties with this residency
            counterparties = Counterparty.query.filter_by(
                report_id=self.report_id,
                residency_status=residency
            ).all()
            
            cp_ids = [cp.id for cp in counterparties]
            
            # X.1-X.3: Deposits by account type
            deposits = DepositAccount.query.filter(
                DepositAccount.report_id == self.report_id,
                DepositAccount.counterparty_id.in_(cp_ids)
            ).all()
            
            for dep in deposits:
                if dep.account_type == 'demand':
                    self._aggregate_residency_item('6.1', residency, dep)
                elif dep.account_type == 'savings':
                    self._aggregate_residency_item('6.2', residency, dep)
                elif dep.account_type in ['time', 'call', 'notice']:
                    self._aggregate_residency_item('6.3', residency, dep)
            
            # X.6: Loans to customers
            loans = LoanAccount.query.filter(
                LoanAccount.report_id == self.report_id,
                LoanAccount.counterparty_id.in_(cp_ids)
            ).all()
            
            for loan in loans:
                self._aggregate_residency_item('15.7', residency, loan)
            
            # X.4: Repos payable to non-banks (Item 7.3)
            repos = RepoTransaction.query.filter(
                RepoTransaction.report_id == self.report_id,
                RepoTransaction.transaction_type == 'repo',
                RepoTransaction.counterparty_id.in_(cp_ids)
            ).all()
            
            for repo in repos:
                self._aggregate_residency_item('7.3', residency, repo)
            
            # X.7: Reverse repos from non-banks (Item 16.3)
            reverse_repos = RepoTransaction.query.filter(
                RepoTransaction.report_id == self.report_id,
                RepoTransaction.transaction_type == 'reverse_repo',
                RepoTransaction.counterparty_id.in_(cp_ids)
            ).all()
            
            for rr in reverse_repos:
                self._aggregate_residency_item('16.3', residency, rr)
            
            # X.5: NCDs issued (liability side - issued by AI to customers)
            # For NCDs, we use issuer country to determine residency
            ncds_issued = NegotiableInstrument.query.filter(
                NegotiableInstrument.report_id == self.report_id,
                NegotiableInstrument.instrument_type == 'ncd',
                NegotiableInstrument.holding_status == 'issued_by_ai'
            ).all()
            
            for ncd in ncds_issued:
                # Determine residency based on issuer country
                is_hk = (ncd.issuer_country == 'HK')
                is_hk_resident = (residency == 'hk_residents')
                
                if is_hk == is_hk_resident:
                    self._aggregate_residency_item('9.1', residency, ncd)
            
            # X.8: Acceptances and bills (19.2b)
            bills = NegotiableInstrument.query.filter(
                NegotiableInstrument.report_id == self.report_id,
                NegotiableInstrument.instrument_type.in_(['acceptance', 'bill']),
                NegotiableInstrument.holding_status == 'held_by_ai'
            ).all()
            
            for bill in bills:
                # Determine residency based on issuer country
                is_hk = (bill.issuer_country == 'HK')
                is_hk_resident = (residency == 'hk_residents')
                
                if is_hk == is_hk_resident:
                    # Determine if for exports or others - use random for test data
                    # In real data, this would come from a purpose field
                    sub_item = '2'  # Default to others
                    # For test data, make some items export finance
                    if bill.instrument_code and hash(bill.instrument_code) % 3 == 0:
                        sub_item = '1'  # Export finance
                    self._aggregate_residency_item('19.2b', residency, bill, sub_item)
            
            # X.9: Total investments (20.3) - from GL accounts
            # GL accounts don't have counterparty, so we allocate based on some logic
            # For test purposes, split investments between HK and non-HK residents
            investments = GeneralLedgerAccount.query.filter(
                GeneralLedgerAccount.report_id == self.report_id,
                GeneralLedgerAccount.account_category.in_(['investments_listed', 'investments_unlisted', 'other_investments'])
            ).all()
            
            for inv in investments:
                # Split investments roughly 60/40 between HK and non-HK for test data
                if residency == 'hk_residents':
                    # Create a mock transaction with 60% of value
                    class MockInv:
                        def __init__(self, hkd_equiv, curr):
                            self.hkd_equivalent = hkd_equiv * Decimal('0.6')
                            self.currency = curr
                    mock = MockInv(inv.hkd_equivalent, inv.currency)
                    self._aggregate_residency_item('20.3', residency, mock)
                else:
                    # Non-HK residents get 40%
                    class MockInv:
                        def __init__(self, hkd_equiv, curr):
                            self.hkd_equivalent = hkd_equiv * Decimal('0.4')
                            self.currency = curr
                    mock = MockInv(inv.hkd_equivalent, inv.currency)
                    self._aggregate_residency_item('20.3', residency, mock)
    
    def _aggregate_residency_item(self, item_code, residency, transaction, sub_item_code=None):
        """Aggregate a single residency breakdown item."""
        from app.models import MABS1ResidencyBreakdown
        
        breakdown = MABS1ResidencyBreakdown.query.filter_by(
            report_id=self.report_id,
            item_code=item_code,
            sub_item_code=sub_item_code,
            residency=residency
        ).first()
        
        if not breakdown:
            return
        
        # Add amounts based on transaction currency
        if hasattr(transaction, 'currency'):
            if transaction.currency == 'HKD':
                breakdown.amount_hkd += transaction.hkd_equivalent
            elif transaction.currency == 'USD':
                breakdown.amount_usd += transaction.hkd_equivalent
            else:
                breakdown.amount_other += transaction.hkd_equivalent
        
        breakdown.amount_total += transaction.hkd_equivalent
    
    def _aggregate_deposits_from_customers(self):
        """Aggregate Item 6 - Deposits from customers."""
        deposits = DepositAccount.query.filter_by(report_id=self.report_id).all()
        
        for dep in deposits:
            cp = Counterparty.query.get(dep.counterparty_id) if dep.counterparty_id else None
            if cp and cp.counterparty_type == 'bank':
                continue  # Skip bank deposits - they go to Item 8
            
            # Determine account type
            if dep.account_type == 'demand':
                item_code = '6.1'
                if dep.is_interest_bearing:
                    sub_code = '6.1a'
                else:
                    sub_code = '6.1b'
            elif dep.account_type == 'savings':
                item_code = '6.2'
                sub_code = '6.2'
            elif dep.account_type in ['time', 'call', 'notice']:
                item_code = '6.3'
                # Map maturity bucket to sub-code
                maturity_map = {
                    'up_to_7_days': '6.3a',
                    '8_days_to_1_month': '6.3b',
                    '1_to_3_months': '6.3c',
                    'over_3_months': '6.3d'
                }
                sub_code = maturity_map.get(dep.maturity_bucket, '6.3')
            else:
                continue
            
            self._add_amount(item_code, dep.currency, dep.hkd_equivalent)
            if sub_code and sub_code != item_code:
                self._add_amount(sub_code, dep.currency, dep.hkd_equivalent)
    
    def _aggregate_loans_to_customers(self):
        """Aggregate Item 15 - Loans and advances to customers."""
        loans = LoanAccount.query.filter_by(report_id=self.report_id).all()
        
        for loan in loans:
            # Map loan purpose to item code
            purpose_map = {
                'import_export': '15.1',
                'merchandising_trade': '15.2',
                'use_in_hk': '15.3',
                'use_outside_hk': '15.4',
                'unknown_hk': '15.5',
                'unknown_outside': '15.6'
            }
            
            item_code = purpose_map.get(loan.loan_purpose, '15.7')
            self._add_amount(item_code, loan.currency, loan.hkd_equivalent)
            
            # Also categorize by maturity (15.7a-g)
            if loan.facility_type == 'overdraft':
                self._add_amount('15.7a', loan.currency, loan.hkd_equivalent)
            elif loan.maturity_bucket:
                maturity_map = {
                    'on_demand': '15.7b',
                    'up_to_1_month': '15.7c',
                    '1_to_3_months': '15.7d',
                    '3_to_12_months': '15.7e',
                    'over_1_year': '15.7f'
                }
                mat_code = maturity_map.get(loan.maturity_bucket)
                if mat_code:
                    self._add_amount(mat_code, loan.currency, loan.hkd_equivalent)
    
    def _aggregate_due_to_banks(self):
        """Aggregate Item 8 - Due to banks."""
        due_tos = DueToBank.query.filter_by(report_id=self.report_id).all()
        
        for dt in due_tos:
            cp = Counterparty.query.get(dt.counterparty_id) if dt.counterparty_id else None
            
            # Map counterparty category to item code
            category_map = {
                'connected_ai_hk': '8.1',
                'other_ai_hk': '8.2',
                'overseas_office': '8.3',
                'other_bank_outside_hk': '8.4'
            }
            
            base_code = category_map.get(dt.counterparty_category, '8.4')
            
            # Map maturity to sub-code
            if dt.is_callable_on_demand:
                sub_code = f'{base_code}a'
            elif dt.maturity_bucket:
                maturity_map = {
                    'up_to_1_month': f'{base_code}b',
                    '1_to_3_months': f'{base_code}c',
                    'over_3_months': f'{base_code}d'
                }
                sub_code = maturity_map.get(dt.maturity_bucket, f'{base_code}e')
            else:
                sub_code = f'{base_code}e'
            
            self._add_amount(sub_code, dt.currency, dt.hkd_equivalent)
    
    def _aggregate_due_from_banks(self):
        """Aggregate Item 17 - Due from banks."""
        due_froms = DueFromBank.query.filter_by(report_id=self.report_id).all()
        
        for df in due_froms:
            category_map = {
                'connected_ai_hk': '17.1',
                'other_ai_hk': '17.2',
                'overseas_office': '17.3',
                'other_bank_outside_hk': '17.4'
            }
            
            base_code = category_map.get(df.counterparty_category, '17.4')
            
            if df.is_callable_on_demand:
                sub_code = f'{base_code}a'
            elif df.maturity_bucket:
                maturity_map = {
                    'up_to_1_month': f'{base_code}b',
                    '1_to_3_months': f'{base_code}c',
                    'over_3_months': f'{base_code}d'
                }
                sub_code = maturity_map.get(df.maturity_bucket, f'{base_code}e')
            else:
                sub_code = f'{base_code}e'
            
            self._add_amount(sub_code, df.currency, df.hkd_equivalent)
    
    def _aggregate_ncds_issued(self):
        """Aggregate Item 9 - NCDs issued."""
        ncds = NegotiableInstrument.query.filter(
            NegotiableInstrument.report_id == self.report_id,
            NegotiableInstrument.instrument_type == 'ncd',
            NegotiableInstrument.holding_status == 'issued_by_ai'
        ).all()
        
        for ncd in ncds:
            maturity_map = {
                'up_to_1_month': '9.1a',
                '1_to_3_months': '9.1b',
                '3_to_12_months': '9.1c',
                'over_1_year': '9.1d'
            }
            item_code = maturity_map.get(ncd.maturity_bucket, '9.1e')
            self._add_amount(item_code, ncd.currency, ncd.hkd_equivalent)
    
    def _aggregate_ncds_held(self):
        """Aggregate Item 18 - NCDs held."""
        ncds = NegotiableInstrument.query.filter(
            NegotiableInstrument.report_id == self.report_id,
            NegotiableInstrument.instrument_type == 'ncd',
            NegotiableInstrument.holding_status == 'held_by_ai'
        ).all()
        
        for ncd in ncds:
            # By issuer type
            issuer_map = {
                'licensed_bank_hk': '18.1',
                'rlb_hk': '18.2',
                'dtc_hk': '18.3'
            }
            
            if ncd.issuer_type in issuer_map:
                self._add_amount(issuer_map[ncd.issuer_type], ncd.currency, ncd.hkd_equivalent)
            
            # By issuer location and maturity
            if ncd.issuer_country == 'HK':
                base_code = '18.4'
            else:
                base_code = '18.5'
            
            maturity_map = {
                'up_to_1_month': f'{base_code}a',
                '1_to_3_months': f'{base_code}b',
                '3_to_12_months': f'{base_code}c',
                'over_1_year': f'{base_code}d'
            }
            item_code = maturity_map.get(ncd.maturity_bucket, f'{base_code}e')
            self._add_amount(item_code, ncd.currency, ncd.hkd_equivalent)
    
    def _aggregate_repos_payable(self):
        """Aggregate Item 7 - Amount payable under repos."""
        repos = RepoTransaction.query.filter(
            RepoTransaction.report_id == self.report_id,
            RepoTransaction.transaction_type == 'repo'
        ).all()
        
        for repo in repos:
            cp_map = {
                'ai_hk': '7.1',
                'bank_outside_hk': '7.2',
                'non_bank': '7.3'
            }
            item_code = cp_map.get(repo.counterparty_category, '7.3')
            self._add_amount(item_code, repo.currency, repo.hkd_equivalent)
    
    def _aggregate_reverse_repos(self):
        """Aggregate Item 16 - Amount receivable under reverse repos."""
        repos = RepoTransaction.query.filter(
            RepoTransaction.report_id == self.report_id,
            RepoTransaction.transaction_type == 'reverse_repo'
        ).all()
        
        for repo in repos:
            cp_map = {
                'ai_hk': '16.1',
                'bank_outside_hk': '16.2',
                'non_bank': '16.3'
            }
            item_code = cp_map.get(repo.counterparty_category, '16.3')
            self._add_amount(item_code, repo.currency, repo.hkd_equivalent)
    
    def _aggregate_other_debt_instruments(self):
        """Aggregate Item 19 - Other negotiable debt instruments held."""
        instruments = NegotiableInstrument.query.filter(
            NegotiableInstrument.report_id == self.report_id,
            NegotiableInstrument.instrument_type != 'ncd',
            NegotiableInstrument.holding_status == 'held_by_ai'
        ).all()
        
        for inst in instruments:
            # Map instrument type to item code
            type_map = {
                'floating_rate_note': '19.1',
                'acceptance': '19.2',
                'bill': '19.2',
                'commercial_paper': '19.3',
                'government_bond': '19.4'
            }
            
            item_code = type_map.get(inst.instrument_type, '19.5')
            
            # By issuer location
            if inst.issuer_country == 'HK':
                sub_code = f'{item_code}a'
            else:
                sub_code = f'{item_code}b'
            
            self._add_amount(sub_code, inst.currency, inst.hkd_equivalent)
    
    def _aggregate_gl_accounts(self, item_code, account_categories):
        """Aggregate from General Ledger accounts."""
        gl_accounts = GeneralLedgerAccount.query.filter(
            GeneralLedgerAccount.report_id == self.report_id,
            GeneralLedgerAccount.account_category.in_(account_categories)
        ).all()
        
        for gl in gl_accounts:
            self._add_amount(item_code, gl.currency, abs(gl.hkd_equivalent))
    
    def _aggregate_other_liabilities(self):
        """Aggregate Item 10 - Other liabilities."""
        gl_accounts = GeneralLedgerAccount.query.filter(
            GeneralLedgerAccount.report_id == self.report_id,
            GeneralLedgerAccount.balance < 0,  # Negative balance = liability
            GeneralLedgerAccount.account_category.in_([
                'accrued_interest_payable', 'suspense', 'other_liabilities'
            ])
        ).all()
        
        for gl in gl_accounts:
            category_map = {
                'accrued_interest_payable': '10.1',
                'suspense': '10.2',
                'other_liabilities': '10.3'
            }
            item_code = category_map.get(gl.account_category, '10.3')
            self._add_amount(item_code, gl.currency, abs(gl.hkd_equivalent))
    
    def _aggregate_other_assets(self):
        """Aggregate Item 22 - Other assets."""
        gl_accounts = GeneralLedgerAccount.query.filter(
            GeneralLedgerAccount.report_id == self.report_id,
            GeneralLedgerAccount.balance > 0,  # Positive balance = asset
            GeneralLedgerAccount.account_category.in_([
                'accrued_interest_receivable', 'fixed_assets', 'suspense', 'other_assets'
            ])
        ).all()
        
        for gl in gl_accounts:
            category_map = {
                'accrued_interest_receivable': '22.1',
                'fixed_assets': '22.2',
                'suspense': '22.3',
                'other_assets': '22.4'
            }
            item_code = category_map.get(gl.account_category, '22.4')
            self._add_amount(item_code, gl.currency, gl.hkd_equivalent)
    
    def _aggregate_provisions(self):
        """Aggregate Item 24 - Provisions."""
        provisions = GeneralLedgerAccount.query.filter(
            GeneralLedgerAccount.report_id == self.report_id,
            GeneralLedgerAccount.is_specific_provision == True
        ).all()
        
        for prov in provisions:
            self._add_amount('24', prov.currency, abs(prov.hkd_equivalent))
    
    def _aggregate_due_to_exchange_fund(self):
        """Aggregate Item 5 - Due to Exchange Fund."""
        # This would come from DueToBank with specific counterparty = Exchange Fund
        due_tos = DueToBank.query.filter(
            DueToBank.report_id == self.report_id,
            DueToBank.counterparty_category == 'exchange_fund'
        ).all()
        
        for dt in due_tos:
            maturity_map = {
                'up_to_1_month': '5a',
                '1_to_3_months': '5b',
                'over_3_months': '5c'
            }
            item_code = maturity_map.get(dt.maturity_bucket, '5d')
            self._add_amount(item_code, dt.currency, dt.hkd_equivalent)
    
    def _aggregate_due_from_exchange_fund(self):
        """Aggregate Item 14 - Due from Exchange Fund."""
        due_froms = DueFromBank.query.filter(
            DueFromBank.report_id == self.report_id,
            DueFromBank.counterparty_category == 'exchange_fund'
        ).all()
        
        for df in due_froms:
            maturity_map = {
                'up_to_1_month': '14a',
                '1_to_3_months': '14b',
                'over_3_months': '14c'
            }
            item_code = maturity_map.get(df.maturity_bucket, '14d')
            self._add_amount(item_code, df.currency, df.hkd_equivalent)
    
    def _aggregate_country_item(self, category, country, transactions):
        """Aggregate transactions for Part IX country breakdown."""
        breakdown = MABS1CountryBreakdown.query.filter_by(
            report_id=self.report_id,
            category=category,
            country=country
        ).first()
        
        if not breakdown:
            return
        
        hkd_total = Decimal('0')
        usd_total = Decimal('0')
        other_total = Decimal('0')
        
        for txn in transactions:
            if hasattr(txn, 'currency'):
                if txn.currency == 'HKD':
                    hkd_total += txn.hkd_equivalent
                elif txn.currency == 'USD':
                    usd_total += txn.hkd_equivalent
                else:
                    other_total += txn.hkd_equivalent
        
        breakdown.amount_hkd = hkd_total
        breakdown.amount_usd = usd_total
        breakdown.amount_other = other_total
        breakdown.amount_total = hkd_total + usd_total + other_total
    
    def _add_amount(self, item_code, currency, amount):
        """Add an amount to the results dictionary."""
        if not amount:
            return
        
        amount = Decimal(str(amount))
        
        if currency == 'HKD':
            self.results[item_code]['hkd'] += amount
        elif currency == 'USD':
            self.results[item_code]['usd'] += amount
        else:
            self.results[item_code]['other'] += amount
        
        self.results[item_code]['total'] += amount
    
    def aggregate_memorandum_items(self):
        """Aggregate Parts III-VIII - Memorandum Items."""
        
        # Part III - Derivatives and foreign exchange exposure
        self._aggregate_derivatives()
        
        # Part IV - Changes in negotiable certificates of deposit
        self._aggregate_ncd_changes()
        
        # Part V - Securities sold under repos / unmatured purchases/sales
        self._aggregate_securities_values()
        
        # Part VI - Market makers short positions
        self._aggregate_market_maker_positions()
        
        # Part VII - Loans and advances - residential mortgage loans
        self._aggregate_residential_mortgages()
        
        # Part VIII - Off-balance sheet exposures
        self._aggregate_off_balance_sheet()
    
    def _aggregate_derivatives(self):
        """Aggregate Part III - Foreign currency swap deposits."""
        swaps = ForeignCurrencySwapDeposit.query.filter_by(report_id=self.report_id).all()
        
        for swap in swaps:
            # Map swap_type to item code
            if swap.swap_type == 'hkd_offshore':
                # HKD deposits booked offshore
                self._add_amount('III.b', swap.currency, swap.hkd_equivalent)
            else:
                # Foreign currency swap deposits
                # For now, just aggregate to III.a (both local and offshore)
                self._add_amount('III.a.1', swap.currency, swap.hkd_equivalent)
    
    def _aggregate_ncd_changes(self):
        """Aggregate Part IV - Changes in NCDs."""
        changes = NCDChange.query.filter_by(report_id=self.report_id).all()
        
        for change in changes:
            # Map change type to memorandum item code
            if change.change_type == 'issued':
                if change.interest_type == 'floating':
                    self._add_amount('IV.a.1a', change.currency, change.hkd_equivalent)
                elif change.interest_type == 'fixed':
                    self._add_amount('IV.a.1b', change.currency, change.hkd_equivalent)
            elif change.change_type == 'redemption':
                self._add_amount('IV.a.2', change.currency, change.hkd_equivalent)
            elif change.change_type == 'repurchase':
                self._add_amount('IV.a.3', change.currency, change.hkd_equivalent)
            elif change.change_type == 'sale_repurchased':
                self._add_amount('IV.a.4', change.currency, change.hkd_equivalent)
            
            # Part IV.b - Changes in holding
            if change.change_type == 'primary_market':
                if change.issuer_type == 'licensed_bank_hk':
                    self._add_amount('IV.b.1a', change.currency, change.hkd_equivalent)
                elif change.issuer_type == 'rlb_hk':
                    self._add_amount('IV.b.1b', change.currency, change.hkd_equivalent)
                elif change.issuer_type == 'dtc_hk':
                    self._add_amount('IV.b.1c', change.currency, change.hkd_equivalent)
                elif change.issuer_type == 'bank_outside_hk':
                    self._add_amount('IV.b.1d', change.currency, change.hkd_equivalent)
            elif change.change_type == 'secondary_purchase':
                if change.market_location == 'hk':
                    self._add_amount('IV.b.2a', change.currency, change.hkd_equivalent)
                else:
                    self._add_amount('IV.b.2b', change.currency, change.hkd_equivalent)
            elif change.change_type == 'secondary_sale':
                if change.market_location == 'hk':
                    self._add_amount('IV.b.3a', change.currency, change.hkd_equivalent)
                else:
                    self._add_amount('IV.b.3b', change.currency, change.hkd_equivalent)
            elif change.change_type == 'final_redemption':
                if change.issuer_type in ['licensed_bank_hk', 'rlb_hk', 'dtc_hk']:
                    self._add_amount('IV.b.4a', change.currency, change.hkd_equivalent)
                else:
                    self._add_amount('IV.b.4b', change.currency, change.hkd_equivalent)
    
    def _aggregate_securities_values(self):
        """Aggregate Part V - Securities values."""
        securities = SecuritiesValue.query.filter_by(report_id=self.report_id).all()
        
        for sec in securities:
            category = sec.transaction_type
            
            if category == 'sold_under_repo':
                if sec.security_type == 'government_bond':
                    self._add_amount('V.a.1', sec.currency, sec.hkd_equivalent)
                elif sec.security_type == 'ncd':
                    self._add_amount('V.a.2', sec.currency, sec.hkd_equivalent)
                else:
                    self._add_amount('V.a.3', sec.currency, sec.hkd_equivalent)
            elif category == 'unmatured_purchase':
                if sec.security_type == 'government_bond':
                    self._add_amount('V.b.1', sec.currency, sec.hkd_equivalent)
                elif sec.security_type == 'ncd':
                    # Map by issuer type
                    issuer = sec.issuer_type
                    if issuer == 'licensed_bank_hk':
                        self._add_amount('V.b.2a', sec.currency, sec.hkd_equivalent)
                    elif issuer == 'rlb_hk':
                        self._add_amount('V.b.2b', sec.currency, sec.hkd_equivalent)
                    elif issuer == 'dtc_hk':
                        self._add_amount('V.b.2c', sec.currency, sec.hkd_equivalent)
                    elif issuer == 'bank_outside_hk':
                        self._add_amount('V.b.2d', sec.currency, sec.hkd_equivalent)
                else:
                    self._add_amount('V.b.3', sec.currency, sec.hkd_equivalent)
            elif category == 'acquired_under_reverse_repo':
                if sec.security_type == 'government_bond':
                    self._add_amount('V.c.1', sec.currency, sec.hkd_equivalent)
                elif sec.security_type == 'ncd':
                    self._add_amount('V.c.2', sec.currency, sec.hkd_equivalent)
                else:
                    self._add_amount('V.c.3', sec.currency, sec.hkd_equivalent)
            elif category == 'unmatured_sale':
                if sec.security_type == 'government_bond':
                    self._add_amount('V.d.1', sec.currency, sec.hkd_equivalent)
                elif sec.security_type == 'ncd':
                    # Map by issuer type
                    issuer = sec.issuer_type
                    if issuer == 'licensed_bank_hk':
                        self._add_amount('V.d.2a', sec.currency, sec.hkd_equivalent)
                    elif issuer == 'rlb_hk':
                        self._add_amount('V.d.2b', sec.currency, sec.hkd_equivalent)
                    elif issuer == 'dtc_hk':
                        self._add_amount('V.d.2c', sec.currency, sec.hkd_equivalent)
                    elif issuer == 'bank_outside_hk':
                        self._add_amount('V.d.2d', sec.currency, sec.hkd_equivalent)
                else:
                    self._add_amount('V.d.3', sec.currency, sec.hkd_equivalent)
    
    def _aggregate_market_maker_positions(self):
        """Aggregate Part VI - Market makers short positions."""
        positions = MarketMakerShortPosition.query.filter_by(report_id=self.report_id).all()
        
        for pos in positions:
            self._add_amount('VI.a', pos.currency, pos.hkd_equivalent)
    
    def _aggregate_residential_mortgages(self):
        """Aggregate Part VII - Residential mortgage loans."""
        mortgages = ResidentialMortgage.query.filter_by(report_id=self.report_id).all()
        
        for mortgage in mortgages:
            if mortgage.loan_type == 'mortgage_loan':
                self._add_amount('VII.a', 'HKD', mortgage.hkd_equivalent)
            elif mortgage.loan_type == 'mbs':
                self._add_amount('VII.b', 'HKD', mortgage.hkd_equivalent)
            elif mortgage.loan_type == 'participation':
                # Also add to VII.b (securities backed by mortgages)
                self._add_amount('VII.b', 'HKD', mortgage.hkd_equivalent)
    
    def _aggregate_off_balance_sheet(self):
        """Aggregate Part VIII - Off-balance sheet exposures."""
        exposures = OffBalanceSheetExposure.query.filter_by(report_id=self.report_id).all()
        
        for exp in exposures:
            # Map exposure type to memorandum item code
            type_map = {
                'direct_credit_substitutes': 'VIII.a',
                'transaction_related_contingencies': 'VIII.b',
                'trade_related_contingencies': 'VIII.c',
                'asset_sales_with_recourse': 'VIII.d',
                'forward_asset_purchases': 'VIII.d',
                'forward_forward_deposits': 'VIII.d',
                'partly_paid_shares': 'VIII.d',
                'note_issuance_facility': 'VIII.e',
                'unused_credit_facilities': 'VIII.f.1',  # Simplified mapping
                'commitment_under_1yr': 'VIII.f.1',
                'commitment_over_1yr': 'VIII.f.2',
                'exchange_rate_contract': 'VIII.g',
                'interest_rate_contract': 'VIII.h',
                'equity_contract': 'VIII.i',
                'precious_metals': 'VIII.j',
                'commodities': 'VIII.k'
            }
            
            item_code = type_map.get(exp.exposure_type)
            if item_code:
                self._add_amount(item_code, exp.currency, exp.hkd_equivalent)
    
    def save_results(self):
        """Save aggregated results to the database."""
        from datetime import datetime
        from app.models import MABS1MemorandumItem
        
        # Calculate totals
        self._calculate_totals()
        
        # Current timestamp for aggregation
        agg_timestamp = datetime.utcnow()
        
        # Save to MABS1MainItem (Items 1-25)
        for item_code, amounts in self.results.items():
            # Skip memorandum items - they go to separate table
            if item_code.startswith('M'):
                continue
                
            item = MABS1MainItem.query.filter_by(
                report_id=self.report_id,
                item_code=item_code
            ).first()
            
            if item:
                # Only update if not manually adjusted
                if not item.is_manually_adjusted:
                    item.amount_hkd = amounts['hkd']
                    item.amount_usd = amounts['usd']
                    item.amount_other = amounts['other']
                    item.amount_total = amounts['total']
                    item.is_aggregated_from_source = True
                    item.aggregation_timestamp = agg_timestamp
        
        # Save memorandum items (Parts III-VIII) to MABS1MemorandumItem
        # Item codes for Parts III-VIII start with Roman numerals (III, IV, V, VI, VII, VIII)
        memorandum_prefixes = ('III.', 'IV.', 'V.', 'VI.', 'VII.', 'VIII.')
        
        for item_code, amounts in self.results.items():
            if not item_code.startswith(memorandum_prefixes):
                continue
            
            item = MABS1MemorandumItem.query.filter_by(
                report_id=self.report_id,
                item_code=item_code
            ).first()
            
            if item:
                # Only update if not manually adjusted
                if not item.is_manually_adjusted:
                    item.amount_hkd = amounts['hkd']
                    item.amount_usd = amounts['usd']
                    item.amount_other = amounts['other']
                    item.amount_total = amounts['total']
                    item.is_aggregated_from_source = True
                    item.aggregation_timestamp = agg_timestamp
        
        db.session.commit()
    
    def _calculate_totals(self):
        """Calculate subtotals and totals for all currencies."""
        
        def calc_item_total(item_code, component_codes, subtract=False):
            """Calculate totals for an item from its components."""
            for currency in ['hkd', 'usd', 'other', 'total']:
                total = Decimal('0')
                for comp_code in component_codes:
                    val = self.results.get(comp_code, {}).get(currency, Decimal('0'))
                    if subtract and comp_code == component_codes[-1]:
                        total -= val
                    else:
                        total += val
                self.results[item_code][currency] = total
        
        # Item 1.4: Total capital and reserves
        calc_item_total('1.4', ['1.1', '1.2', '1.3'])
        
        # Item 5d: Due to Exchange Fund Total
        calc_item_total('5d', ['5a', '5b', '5c'])
        
        # Item 6.1c: Demand deposits Total
        calc_item_total('6.1c', ['6.1a', '6.1b'])
        
        # Item 6.3e: Time deposits Total
        calc_item_total('6.3e', ['6.3a', '6.3b', '6.3c', '6.3d'])
        
        # Item 6.4: Total deposits
        calc_item_total('6.4', ['6.1c', '6.2', '6.3e'])
        
        # Item 7.4: Total repos payable
        calc_item_total('7.4', ['7.1', '7.2', '7.3'])
        
        # Item 8.1e: Due to banks (Connected) Total
        calc_item_total('8.1e', ['8.1a', '8.1b', '8.1c', '8.1d'])
        
        # Item 8.2e: Due to banks (Other AIs) Total
        calc_item_total('8.2e', ['8.2a', '8.2b', '8.2c', '8.2d'])
        
        # Item 8.3e: Due to banks (Overseas) Total
        calc_item_total('8.3e', ['8.3a', '8.3b', '8.3c', '8.3d'])
        
        # Item 8.4e: Due to banks (Outside HK) Total
        calc_item_total('8.4e', ['8.4a', '8.4b', '8.4c', '8.4d'])
        
        # Item 8.5: Total due to banks
        calc_item_total('8.5', ['8.1e', '8.2e', '8.3e', '8.4e'])
        
        # Item 9.1e: NCDs issued Total
        calc_item_total('9.1e', ['9.1a', '9.1b', '9.1c', '9.1d'])
        
        # Item 9.2d: Other debt instruments issued Total
        calc_item_total('9.2d', ['9.2a', '9.2b', '9.2c'])
        
        # Item 9.3: Total NCDs issued
        calc_item_total('9.3', ['9.1e', '9.2d'])
        
        # Item 10.4: Total other liabilities
        calc_item_total('10.4', ['10.1', '10.2', '10.3'])
        
        # Item 11: Total liabilities
        calc_item_total('11', ['1.4', '2', '3', '4', '5d', '6.4', '7.4', '8.5', '9.3', '10.4'])
        
        # Item 14d: Due from Exchange Fund Total
        calc_item_total('14d', ['14a', '14b', '14c'])
        
        # Item 15.7g: Total loans
        loan_items = ['15.1', '15.2', '15.3', '15.4', '15.5', '15.6', '15.7a', '15.7b', '15.7c', '15.7d', '15.7e', '15.7f']
        calc_item_total('15.7g', loan_items)
        
        # Item 16.4: Total reverse repos
        calc_item_total('16.4', ['16.1', '16.2', '16.3'])
        
        # Item 17.1e: Due from banks (Connected) Total
        calc_item_total('17.1e', ['17.1a', '17.1b', '17.1c', '17.1d'])
        
        # Item 17.2e: Due from banks (Other AIs) Total
        calc_item_total('17.2e', ['17.2a', '17.2b', '17.2c', '17.2d'])
        
        # Item 17.3e: Due from banks (Overseas) Total
        calc_item_total('17.3e', ['17.3a', '17.3b', '17.3c', '17.3d'])
        
        # Item 17.4e: Due from banks (Outside HK) Total
        calc_item_total('17.4e', ['17.4a', '17.4b', '17.4c', '17.4d'])
        
        # Item 17.5: Total due from banks
        calc_item_total('17.5', ['17.1e', '17.2e', '17.3e', '17.4e'])
        
        # Item 18.4e: NCDs held (AIs in HK) Total
        calc_item_total('18.4e', ['18.4a', '18.4b', '18.4c', '18.4d'])
        
        # Item 18.5e: NCDs held (Banks outside HK) Total
        calc_item_total('18.5e', ['18.5a', '18.5b', '18.5c', '18.5d'])
        
        # Item 18.6: Total NCDs held
        calc_item_total('18.6', ['18.4e', '18.5e'])
        
        # Item 19.1e: Floating rate notes Total
        calc_item_total('19.1e', ['19.1a', '19.1b', '19.1c', '19.1d'])
        
        # Item 19.2c: Acceptance and bills Total
        calc_item_total('19.2c', ['19.2a1', '19.2a2', '19.2b1', '19.2b2'])
        
        # Item 19.3c: Commercial paper Total
        calc_item_total('19.3c', ['19.3a', '19.3b'])
        
        # Item 19.4c: Government securities Total
        calc_item_total('19.4c', ['19.4a', '19.4b'])
        
        # Item 19.5c: Other debt instruments Total
        calc_item_total('19.5c', ['19.5a', '19.5b'])
        
        # Item 19.6d: Total other debt instruments by maturity
        calc_item_total('19.6d', ['19.6a', '19.6b', '19.6c'])
        
        # Item 20.1c: Total shareholdings
        calc_item_total('20.1c', ['20.1a', '20.1b'])
        
        # Item 20.3: Total investments
        calc_item_total('20.3', ['20.1c', '20.2'])
        
        # Item 21.3: Total land and buildings
        calc_item_total('21.3', ['21.1', '21.2'])
        
        # Item 22.5: Total other assets
        calc_item_total('22.5', ['22.1', '22.2', '22.3', '22.4'])
        
        # Item 23: Total assets
        asset_items = ['12', '13', '14d', '15.7g', '16.4', '17.5', '18.6', '19.6d', '20.3', '21.3', '22.5']
        calc_item_total('23', asset_items)
        
        # Item 25: Total assets less provisions (subtract 24 from 23)
        for currency in ['hkd', 'usd', 'other', 'total']:
            self.results['25'][currency] = (
                self.results['23'][currency] - self.results['24'][currency]
            )

    def save_to_work_collection(self, collection_id):
        """Save aggregated results to a WorkCollection instead of report tables."""
        from datetime import datetime
        from app.models import WorkCollectionData
        
        # Calculate totals first
        self._calculate_totals()
        
        agg_timestamp = datetime.utcnow()
        
        # Clear existing data in this collection
        WorkCollectionData.query.filter_by(collection_id=collection_id).delete()
        
        # Save main items (Items 1-25)
        for item_code, amounts in self.results.items():
            # Skip memorandum items
            if item_code.startswith('M') or item_code.startswith(('III.', 'IV.', 'V.', 'VI.', 'VII.', 'VIII.')):
                continue
            
            data = WorkCollectionData(
                collection_id=collection_id,
                item_type='main_item',
                item_code=item_code,
                amount_hkd=amounts['hkd'],
                amount_usd=amounts['usd'],
                amount_other=amounts['other'],
                section='liabilities' if item_code in ['1.1', '1.2', '1.3', '1.4', '2', '3', '4', '5a', '5b', '5c', '5d', '6.1a', '6.1b', '6.1c', '6.2', '6.3a', '6.3b', '6.3c', '6.3d', '6.3e', '6.4', '7.1', '7.2', '7.3', '7.4', '8.1a', '8.1b', '8.1c', '8.1d', '8.1e', '8.2a', '8.2b', '8.2c', '8.2d', '8.2e', '8.3a', '8.3b', '8.3c', '8.3d', '8.3e', '8.4a', '8.4b', '8.4c', '8.4d', '8.4e', '8.5', '9.1a', '9.1b', '9.1c', '9.1d', '9.1e', '9.2a', '9.2b', '9.2c', '9.2d', '9.3', '10.1', '10.2', '10.3', '10.4', '11'] else 'assets'
            )
            db.session.add(data)
        
        # Save memorandum items
        memorandum_prefixes = ('III.', 'IV.', 'V.', 'VI.', 'VII.', 'VIII.')
        for item_code, amounts in self.results.items():
            if not item_code.startswith(memorandum_prefixes):
                continue
            
            # Extract part number (III, IV, V, VI, VII, VIII)
            part_number = item_code.split('.')[0]
            
            data = WorkCollectionData(
                collection_id=collection_id,
                item_type='memorandum_item',
                item_code=item_code,
                amount_hkd=amounts['hkd'],
                amount_usd=amounts['usd'],
                amount_other=amounts['other'],
                part_number=part_number
            )
            db.session.add(data)
        
        db.session.commit()

    def save_country_breakdown_to_collection(self, collection_id):
        """Save country breakdown results to a WorkCollection."""
        from app.models import WorkCollectionData, MABS1CountryBreakdown
        
        # Get country breakdown data from the report
        breakdowns = MABS1CountryBreakdown.query.filter_by(report_id=self.report_id).all()
        
        for bd in breakdowns:
            # Create unique item code: category_country
            item_code = f"{bd.category}_{bd.country}"
            
            data = WorkCollectionData(
                collection_id=collection_id,
                item_type='country_breakdown',
                item_code=item_code,
                item_name=f"{bd.category.replace('_', ' ').title()} - {bd.country.replace('_', ' ').title()}",
                amount_hkd=bd.amount_hkd,
                amount_usd=bd.amount_usd,
                amount_other=bd.amount_other,
                category=bd.category,
                country=bd.country
            )
            db.session.add(data)
        
        db.session.commit()
    
    def save_residency_breakdown_to_collection(self, collection_id):
        """Save residency breakdown results to a WorkCollection."""
        from app.models import WorkCollectionData, MABS1ResidencyBreakdown
        
        # Get residency breakdown data from the report
        breakdowns = MABS1ResidencyBreakdown.query.filter_by(report_id=self.report_id).all()
        
        for bd in breakdowns:
            # Create unique item code: item_code_residency
            item_code = f"{bd.item_code}_{bd.residency}"
            
            data = WorkCollectionData(
                collection_id=collection_id,
                item_type='residency_breakdown',
                item_code=item_code,
                item_name=f"Item {bd.item_code} - {bd.residency.replace('_', ' ').title()}",
                sub_item_code=bd.sub_item_code,
                amount_hkd=bd.amount_hkd,
                amount_usd=bd.amount_usd,
                amount_other=bd.amount_other,
                residency=bd.residency
            )
            db.session.add(data)
        
        db.session.commit()
    
    def aggregate_all_to_collection(self, collection_id):
        """Run complete aggregation and save to a WorkCollection."""
        self.aggregate_all()
        self.save_to_work_collection(collection_id)
        self.save_country_breakdown_to_collection(collection_id)
        self.save_residency_breakdown_to_collection(collection_id)
