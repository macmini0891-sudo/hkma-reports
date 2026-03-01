#!/usr/bin/env python3
"""
Generate comprehensive test data for HKMA MA(BS)1 reporting system.

This script creates realistic test data that covers most MA(BS)1 line items
for testing the aggregation engine.
"""
import random
from datetime import datetime, timedelta
from decimal import Decimal

def generate_test_data():
    """Generate comprehensive test data for MA(BS)1 reporting."""
    
    report_date = datetime(2024, 3, 31).date()  # End of March 2024
    
    data = {
        'counterparties': [],
        'deposit_accounts': [],
        'loan_accounts': [],
        'due_from_banks': [],
        'due_to_banks': [],
        'negotiable_instruments': [],
        'repo_transactions': [],
        'off_balance_sheet': [],
        'gl_accounts': [],
        'foreign_currency_swaps': [],
        'ncd_changes': [],
        'securities_values': [],
        'market_maker_shorts': [],
        'residential_mortgages': []
    }
    
    # Generate Counterparties
    # Banks in Hong Kong - including connected and non-connected
    hk_banks = [
        {'code': 'HK001', 'name': 'HSBC Hong Kong', 'type': 'bank', 'country': 'HK', 'residency': 'hk_residents', 
         'is_ai_hk': True, 'license_type': 'licensed_bank', 'is_connected': False},
        {'code': 'HK002', 'name': 'Bank of China HK', 'type': 'bank', 'country': 'HK', 'residency': 'hk_residents',
         'is_ai_hk': True, 'license_type': 'licensed_bank', 'is_connected': True},
        {'code': 'HK003', 'name': 'Hang Seng Bank', 'type': 'bank', 'country': 'HK', 'residency': 'hk_residents',
         'is_ai_hk': True, 'license_type': 'licensed_bank', 'is_connected': False},
        {'code': 'HK004', 'name': 'Standard Chartered HK', 'type': 'bank', 'country': 'HK', 'residency': 'hk_residents',
         'is_ai_hk': True, 'license_type': 'licensed_bank', 'is_connected': False},
        {'code': 'HK005', 'name': 'OCBC Wing Hang', 'type': 'bank', 'country': 'HK', 'residency': 'hk_residents',
         'is_ai_hk': True, 'license_type': 'licensed_bank', 'is_connected': True},
        {'code': 'RL001', 'name': 'Restricted Bank A', 'type': 'bank', 'country': 'HK', 'residency': 'hk_residents',
         'is_ai_hk': True, 'license_type': 'restricted_licence_bank', 'is_connected': False},
        {'code': 'DTC001', 'name': 'Deposit Taking Co A', 'type': 'bank', 'country': 'HK', 'residency': 'hk_residents',
         'is_ai_hk': True, 'license_type': 'deposit_taking_company', 'is_connected': False},
    ]
    
    # Banks outside Hong Kong by country
    overseas_banks = [
        {'code': 'CN001', 'name': 'Bank of China Beijing', 'type': 'bank', 'country': 'CN', 'residency': 'non_hk_residents',
         'is_ai_hk': False, 'license_type': None, 'is_connected': False},
        {'code': 'CN002', 'name': 'ICBC Shanghai', 'type': 'bank', 'country': 'CN', 'residency': 'non_hk_residents',
         'is_ai_hk': False, 'license_type': None, 'is_connected': False},
        {'code': 'JP001', 'name': 'Mitsubishi UFJ Bank', 'type': 'bank', 'country': 'JP', 'residency': 'non_hk_residents',
         'is_ai_hk': False, 'license_type': None, 'is_connected': False},
        {'code': 'JP002', 'name': 'Sumitomo Mitsui Bank', 'type': 'bank', 'country': 'JP', 'residency': 'non_hk_residents',
         'is_ai_hk': False, 'license_type': None, 'is_connected': False},
        {'code': 'US001', 'name': 'CitiBank New York', 'type': 'bank', 'country': 'US', 'residency': 'non_hk_residents',
         'is_ai_hk': False, 'license_type': None, 'is_connected': False},
        {'code': 'US002', 'name': 'JP Morgan Chase', 'type': 'bank', 'country': 'US', 'residency': 'non_hk_residents',
         'is_ai_hk': False, 'license_type': None, 'is_connected': False},
        {'code': 'UK001', 'name': 'Barclays London', 'type': 'bank', 'country': 'UK', 'residency': 'non_hk_residents',
         'is_ai_hk': False, 'license_type': None, 'is_connected': False},
        {'code': 'UK002', 'name': 'HSBC London', 'type': 'bank', 'country': 'UK', 'residency': 'non_hk_residents',
         'is_ai_hk': False, 'license_type': None, 'is_connected': False},
        {'code': 'SG001', 'name': 'DBS Singapore', 'type': 'bank', 'country': 'OTH', 'residency': 'non_hk_residents',
         'is_ai_hk': False, 'license_type': None, 'is_connected': False},
        {'code': 'DE001', 'name': 'Deutsche Bank Frankfurt', 'type': 'bank', 'country': 'OTH', 'residency': 'non_hk_residents',
         'is_ai_hk': False, 'license_type': None, 'is_connected': False},
    ]
    
    # Non-bank customers - mix of HK and overseas
    customers = [
        {'code': 'CUST001', 'name': 'ABC Trading Ltd', 'type': 'corporate', 'country': 'HK', 'residency': 'hk_residents'},
        {'code': 'CUST002', 'name': 'XYZ Manufacturing', 'type': 'corporate', 'country': 'CN', 'residency': 'non_hk_residents'},
        {'code': 'CUST003', 'name': 'John Smith', 'type': 'individual', 'country': 'HK', 'residency': 'hk_residents'},
        {'code': 'CUST004', 'name': 'Japan Export Co', 'type': 'corporate', 'country': 'JP', 'residency': 'non_hk_residents'},
        {'code': 'CUST005', 'name': 'US Investments LLC', 'type': 'corporate', 'country': 'US', 'residency': 'non_hk_residents'},
        {'code': 'CUST006', 'name': 'Mary Johnson', 'type': 'individual', 'country': 'HK', 'residency': 'hk_residents'},
        {'code': 'CUST007', 'name': 'UK Trading Group', 'type': 'corporate', 'country': 'UK', 'residency': 'non_hk_residents'},
        {'code': 'CUST008', 'name': 'Singapore Corp', 'type': 'corporate', 'country': 'OTH', 'residency': 'non_hk_residents'},
        {'code': 'CUST009', 'name': 'Peter Wong', 'type': 'individual', 'country': 'HK', 'residency': 'hk_residents'},
        {'code': 'CUST010', 'name': 'Shanghai Imports', 'type': 'corporate', 'country': 'CN', 'residency': 'non_hk_residents'},
        {'code': 'CUST011', 'name': 'Tokyo Trading', 'type': 'corporate', 'country': 'JP', 'residency': 'non_hk_residents'},
        {'code': 'CUST012', 'name': 'Sarah Lee', 'type': 'individual', 'country': 'HK', 'residency': 'hk_residents'},
    ]
    
    # Exchange Fund - special counterparty for Items 5 and 14
    exchange_fund = {'code': 'HKMA001', 'name': 'Hong Kong Exchange Fund', 'type': 'central_bank', 'country': 'HK', 
                     'residency': 'hk_residents', 'is_ai_hk': False, 'license_type': None, 'is_connected': False}
    
    all_counterparties = hk_banks + overseas_banks + customers + [exchange_fund]
    data['counterparties'] = all_counterparties
    
    # Generate Deposit Accounts - comprehensive coverage
    deposit_types = ['demand', 'savings', 'time', 'call', 'notice']
    currencies = ['HKD', 'USD', 'CNY', 'EUR', 'JPY']
    
    deposit_id = 1
    for cust in customers:
        num_deposits = random.randint(1, 4)
        for _ in range(num_deposits):
            dep_type = random.choice(deposit_types)
            currency = random.choice(currencies)
            
            # Generate realistic amounts based on type
            if dep_type == 'demand':
                amount = Decimal(random.randint(50000, 50000000))
            elif dep_type == 'savings':
                amount = Decimal(random.randint(25000, 25000000))
            else:  # time, call, notice
                amount = Decimal(random.randint(100000, 100000000))
            
            # Exchange rates
            rates = {'HKD': Decimal('1.0'), 'USD': Decimal('7.8'), 'CNY': Decimal('1.1'), 
                     'EUR': Decimal('8.5'), 'JPY': Decimal('0.052')}
            rate = rates.get(currency, Decimal('1.0'))
            hkd_equiv = amount * rate
            
            # Maturity bucket
            if dep_type in ['time', 'call', 'notice']:
                maturity_days = random.choice([5, 15, 30, 45, 60, 90, 180, 365])
                if maturity_days <= 7:
                    bucket = 'up_to_7_days'
                elif maturity_days <= 30:
                    bucket = '8_days_to_1_month'
                elif maturity_days <= 90:
                    bucket = '1_to_3_months'
                else:
                    bucket = 'over_3_months'
            else:
                maturity_days = 0
                bucket = 'on_demand'
            
            data['deposit_accounts'].append({
                'account_number': f'DEP{deposit_id:06d}',
                'counterparty_code': cust['code'],
                'account_type': dep_type,
                'currency': currency,
                'principal_balance': amount,
                'hkd_equivalent': hkd_equiv,
                'exchange_rate': rate,
                'is_interest_bearing': dep_type != 'demand' or random.choice([True, False]),
                'remaining_maturity_days': maturity_days,
                'maturity_bucket': bucket
            })
            deposit_id += 1
    
    # Generate Loan Accounts - comprehensive coverage
    loan_purposes = ['import_export', 'use_in_hk', 'use_outside_hk', 'merchandising_trade', 'unknown_hk', 'unknown_outside']
    loan_types = ['overdraft', 'term_loan', 'trade_finance', 'revolving_credit']
    
    loan_id = 1
    for cust in customers:
        num_loans = random.randint(1, 3)
        for _ in range(num_loans):
            currency = random.choice(currencies)
            purpose = random.choice(loan_purposes)
            loan_type = random.choice(loan_types)
            
            # Amount based on customer type
            if cust['type'] == 'individual':
                amount = Decimal(random.randint(200000, 20000000))
            else:
                amount = Decimal(random.randint(500000, 500000000))
            
            rates = {'HKD': Decimal('1.0'), 'USD': Decimal('7.8'), 'CNY': Decimal('1.1'), 
                     'EUR': Decimal('8.5'), 'JPY': Decimal('0.052')}
            rate = rates.get(currency, Decimal('1.0'))
            hkd_equiv = amount * rate
            
            # Maturity
            maturity_days = random.choice([7, 15, 30, 45, 60, 90, 180, 365, 730, 1095])
            if maturity_days <= 30:
                bucket = 'up_to_1_month'
            elif maturity_days <= 90:
                bucket = '1_to_3_months'
            elif maturity_days <= 365:
                bucket = '3_to_12_months'
            else:
                bucket = 'over_1_year'
            
            data['loan_accounts'].append({
                'loan_reference': f'LOAN{loan_id:06d}',
                'counterparty_code': cust['code'],
                'facility_type': loan_type,
                'loan_purpose': purpose,
                'place_of_use': 'HK' if purpose in ['use_in_hk', 'unknown_hk'] else 'outside_HK',
                'currency': currency,
                'principal_outstanding': amount,
                'hkd_equivalent': hkd_equiv,
                'exchange_rate': rate,
                'remaining_maturity_days': maturity_days,
                'maturity_bucket': bucket,
                'is_mainland_china_exposure': cust['country'] == 'CN'
            })
            loan_id += 1
    
    # Generate Due from Exchange Fund (Item 14) - specific entries
    due_from_id = 1
    # Add specific placements with Exchange Fund
    for i, (maturity_days, bucket, suffix) in enumerate([
        (15, 'up_to_1_month', 'a'),
        (45, '1_to_3_months', 'b'),
        (120, 'over_3_months', 'c')
    ]):
        currency = random.choice(['HKD', 'USD'])
        amount = Decimal(random.randint(500000000, 2000000000))
        rates = {'HKD': Decimal('1.0'), 'USD': Decimal('7.8')}
        hkd_equiv = amount * rates.get(currency, Decimal('1.0'))
        
        data['due_from_banks'].append({
            'placement_reference': f'EFP{due_from_id:06d}',
            'counterparty_code': 'HKMA001',
            'currency': currency,
            'amount': amount,
            'hkd_equivalent': hkd_equiv,
            'counterparty_category': 'exchange_fund',
            'remaining_maturity_days': maturity_days,
            'maturity_bucket': bucket,
            'is_callable_on_demand': False
        })
        due_from_id += 1
    
    # Generate Due from Banks - comprehensive coverage
    for bank in hk_banks + overseas_banks:
        num_placements = random.randint(1, 3)
        for _ in range(num_placements):
            currency = random.choice(['HKD', 'USD', 'CNY'])
            amount = Decimal(random.randint(5000000, 1000000000))
            
            rates = {'HKD': Decimal('1.0'), 'USD': Decimal('7.8'), 'CNY': Decimal('1.1')}
            hkd_equiv = amount * rates.get(currency, Decimal('1.0'))
            
            # Determine category
            if bank['code'] == 'HKMA001':
                category = 'exchange_fund'
            elif bank['is_connected']:
                category = 'connected_ai_hk'
            elif bank['country'] == 'HK':
                category = 'other_ai_hk'
            elif bank['is_ai_hk']:
                category = 'overseas_office'
            else:
                category = 'other_bank_outside_hk'
            
            maturity_days = random.choice([1, 7, 15, 30, 45, 60, 90, 180])
            if maturity_days <= 1:
                bucket = 'on_demand'
            elif maturity_days <= 30:
                bucket = 'up_to_1_month'
            elif maturity_days <= 90:
                bucket = '1_to_3_months'
            else:
                bucket = 'over_3_months'
            
            data['due_from_banks'].append({
                'placement_reference': f'PLM{due_from_id:06d}',
                'counterparty_code': bank['code'],
                'currency': currency,
                'amount': amount,
                'hkd_equivalent': hkd_equiv,
                'counterparty_category': category,
                'remaining_maturity_days': maturity_days,
                'maturity_bucket': bucket,
                'is_callable_on_demand': maturity_days <= 1
            })
            due_from_id += 1
    
    # Generate Due to Exchange Fund (Item 5) - specific entries
    due_to_id = 1
    # Add specific borrowings from Exchange Fund
    for i, (maturity_days, bucket, suffix) in enumerate([
        (20, 'up_to_1_month', 'a'),
        (60, '1_to_3_months', 'b'),
        (180, 'over_3_months', 'c')
    ]):
        currency = random.choice(['HKD', 'USD'])
        amount = Decimal(random.randint(300000000, 1500000000))
        rates = {'HKD': Decimal('1.0'), 'USD': Decimal('7.8')}
        hkd_equiv = amount * rates.get(currency, Decimal('1.0'))
        
        data['due_to_banks'].append({
            'borrowing_reference': f'EFB{due_to_id:06d}',
            'counterparty_code': 'HKMA001',
            'currency': currency,
            'amount': amount,
            'hkd_equivalent': hkd_equiv,
            'counterparty_category': 'exchange_fund',
            'remaining_maturity_days': maturity_days,
            'maturity_bucket': bucket,
            'is_callable_on_demand': False
        })
        due_to_id += 1
    
    # Generate Due to Banks - comprehensive coverage
    for bank in hk_banks + overseas_banks:
        num_borrowings = random.randint(1, 2)
        for _ in range(num_borrowings):
            currency = random.choice(['HKD', 'USD', 'CNY'])
            amount = Decimal(random.randint(2500000, 500000000))
            
            rates = {'HKD': Decimal('1.0'), 'USD': Decimal('7.8'), 'CNY': Decimal('1.1')}
            hkd_equiv = amount * rates.get(currency, Decimal('1.0'))
            
            if bank['code'] == 'HKMA001':
                category = 'exchange_fund'
            elif bank['is_connected']:
                category = 'connected_ai_hk'
            elif bank['country'] == 'HK':
                category = 'other_ai_hk'
            elif bank['is_ai_hk']:
                category = 'overseas_office'
            else:
                category = 'other_bank_outside_hk'
            
            maturity_days = random.choice([1, 7, 15, 30, 45, 60, 90])
            if maturity_days <= 1:
                bucket = 'on_demand'
            elif maturity_days <= 30:
                bucket = 'up_to_1_month'
            elif maturity_days <= 90:
                bucket = '1_to_3_months'
            else:
                bucket = 'over_3_months'
            
            data['due_to_banks'].append({
                'borrowing_reference': f'BOR{due_to_id:06d}',
                'counterparty_code': bank['code'],
                'currency': currency,
                'amount': amount,
                'hkd_equivalent': hkd_equiv,
                'counterparty_category': category,
                'remaining_maturity_days': maturity_days,
                'maturity_bucket': bucket,
                'is_callable_on_demand': maturity_days <= 1
            })
            due_to_id += 1
    
    # Generate NCDs - comprehensive coverage for both issued and held
    ncd_id = 1
    issuer_types = ['licensed_bank_hk', 'rlb_hk', 'dtc_hk', 'bank_outside_hk']
    
    for _ in range(25):  # 25 NCDs for better coverage
        is_issued = random.choice([True, False])
        currency = random.choice(['HKD', 'USD'])
        face_value = Decimal(random.randint(5000000, 200000000))
        
        rates = {'HKD': Decimal('1.0'), 'USD': Decimal('7.8')}
        hkd_equiv = face_value * rates.get(currency, Decimal('1.0'))
        
        issuer = random.choice(issuer_types)
        issuer_country = 'HK' if issuer != 'bank_outside_hk' else random.choice(['CN', 'US', 'JP', 'UK'])
        
        maturity_days = random.choice([15, 30, 45, 60, 90, 180, 270, 365, 545, 730])
        if maturity_days <= 30:
            bucket = 'up_to_1_month'
        elif maturity_days <= 90:
            bucket = '1_to_3_months'
        elif maturity_days <= 365:
            bucket = '3_to_12_months'
        else:
            bucket = 'over_1_year'
        
        data['negotiable_instruments'].append({
            'instrument_code': f'NCD{ncd_id:06d}',
            'instrument_type': 'ncd',
            'issuer_type': issuer,
            'issuer_country': issuer_country,
            'holding_status': 'issued_by_ai' if is_issued else 'held_by_ai',
            'currency': currency,
            'face_value': face_value,
            'book_value': face_value,
            'hkd_equivalent': hkd_equiv,
            'remaining_maturity_days': maturity_days,
            'maturity_bucket': bucket
        })
        ncd_id += 1
    
    # Generate Other Debt Instruments for Item 19
    debt_types = ['floating_rate_note', 'acceptance', 'bill', 'commercial_paper', 'government_bond', 'corporate_bond']
    
    for _ in range(20):
        inst_type = random.choice(debt_types)
        currency = random.choice(['HKD', 'USD', 'CNY'])
        face_value = Decimal(random.randint(1000000, 100000000))
        
        rates = {'HKD': Decimal('1.0'), 'USD': Decimal('7.8'), 'CNY': Decimal('1.1')}
        hkd_equiv = face_value * rates.get(currency, Decimal('1.0'))
        
        issuer_country = random.choice(['HK', 'CN', 'US', 'JP', 'UK', 'OTH'])
        issuer_type = 'licensed_bank_hk' if issuer_country == 'HK' and random.random() > 0.5 else 'other'
        
        maturity_days = random.choice([15, 30, 45, 60, 90, 180, 270, 365])
        if maturity_days <= 30:
            bucket = 'up_to_1_month'
        elif maturity_days <= 90:
            bucket = '1_to_3_months'
        else:
            bucket = 'over_3_months'
        
        data['negotiable_instruments'].append({
            'instrument_code': f'DBT{ncd_id:06d}',
            'instrument_type': inst_type,
            'issuer_type': issuer_type,
            'issuer_country': issuer_country,
            'holding_status': 'held_by_ai',
            'currency': currency,
            'face_value': face_value,
            'book_value': face_value,
            'hkd_equivalent': hkd_equiv,
            'remaining_maturity_days': maturity_days,
            'maturity_bucket': bucket
        })
        ncd_id += 1
    
    # Generate Repo Transactions - comprehensive coverage
    repo_id = 1
    for _ in range(15):
        txn_type = random.choice(['repo', 'reverse_repo'])
        currency = random.choice(['HKD', 'USD'])
        amount = Decimal(random.randint(25000000, 500000000))
        
        rates = {'HKD': Decimal('1.0'), 'USD': Decimal('7.8')}
        hkd_equiv = amount * rates.get(currency, Decimal('1.0'))
        
        cp = random.choice(hk_banks + customers[:6])
        if cp['type'] == 'bank':
            if cp.get('is_ai_hk'):
                cp_category = 'ai_hk'
            else:
                cp_category = 'bank_outside_hk'
        else:
            cp_category = 'non_bank'
        
        data['repo_transactions'].append({
            'transaction_reference': f'REPO{repo_id:06d}',
            'transaction_type': txn_type,
            'counterparty_code': cp['code'],
            'counterparty_category': cp_category,
            'currency': currency,
            'principal_amount': amount,
            'hkd_equivalent': hkd_equiv,
            'collateral_type': random.choice(['government_bond', 'ncd', 'corporate_bond']),
            'trade_date': report_date - timedelta(days=random.randint(1, 30)),
            'settlement_date': report_date - timedelta(days=random.randint(1, 30)),
            'is_open': random.choice([True, False])
        })
        repo_id += 1
    
    # Generate GL Accounts - comprehensive coverage for all items
    gl_accounts = [
        # Capital and reserves - Items 1.1, 1.2, 1.3
        {'code': '1001', 'name': 'Paid-up Capital', 'category': 'capital', 'balance': Decimal('5000000000'), 'currency': 'HKD'},
        {'code': '1002', 'name': 'Retained Earnings', 'category': 'reserves', 'balance': Decimal('2500000000'), 'currency': 'HKD'},
        {'code': '1003', 'name': 'Current Year Profit', 'category': 'retained_earnings', 'balance': Decimal('800000000'), 'currency': 'HKD'},
        
        # Qualifying capital instruments (Item 2)
        {'code': '1101', 'name': 'Additional Tier 1 Capital', 'category': 'qualifying_capital', 'balance': Decimal('1000000000'), 'currency': 'HKD'},
        {'code': '1102', 'name': 'Tier 2 Capital Instruments', 'category': 'qualifying_capital', 'balance': Decimal('800000000'), 'currency': 'HKD'},
        
        # Other capital-type instruments (Item 3)
        {'code': '1201', 'name': 'Perpetual Subordinated Debt', 'category': 'other_capital', 'balance': Decimal('500000000'), 'currency': 'HKD'},
        
        # Notes in circulation (Item 4)
        {'code': '1301', 'name': 'Bank Notes in Circulation', 'category': 'notes_in_circulation', 'balance': Decimal('2000000000'), 'currency': 'HKD'},
        
        # Cash (Item 12)
        {'code': '2001', 'name': 'Cash on Hand', 'category': 'cash', 'balance': Decimal('150000000'), 'currency': 'HKD'},
        {'code': '2002', 'name': 'Balances with HKMA', 'category': 'cash', 'balance': Decimal('8000000000'), 'currency': 'HKD'},
        
        # Government certificate (Item 13)
        {'code': '2101', 'name': 'Govt Certificate for Notes', 'category': 'govt_certificate', 'balance': Decimal('2000000000'), 'currency': 'HKD'},
        
        # Investments (Item 20) - broken down
        {'code': '3001', 'name': 'Listed Shares - Hong Kong', 'category': 'investments_listed', 'balance': Decimal('400000000'), 'currency': 'HKD'},
        {'code': '3002', 'name': 'Listed Shares - Overseas', 'category': 'investments_listed', 'balance': Decimal('200000000'), 'currency': 'HKD'},
        {'code': '3003', 'name': 'Unlisted Shares', 'category': 'investments_unlisted', 'balance': Decimal('250000000'), 'currency': 'HKD'},
        {'code': '3004', 'name': 'Investment Funds', 'category': 'other_investments', 'balance': Decimal('350000000'), 'currency': 'HKD'},
        
        # Land and buildings (Item 21) - broken down
        {'code': '4001', 'name': 'Bank Premises - Head Office', 'category': 'land_buildings_premises', 'balance': Decimal('800000000'), 'currency': 'HKD'},
        {'code': '4002', 'name': 'Bank Premises - Branches', 'category': 'land_buildings_premises', 'balance': Decimal('400000000'), 'currency': 'HKD'},
        {'code': '4003', 'name': 'Investment Properties', 'category': 'land_buildings_other', 'balance': Decimal('300000000'), 'currency': 'HKD'},
        {'code': '4004', 'name': 'Properties Under Development', 'category': 'land_buildings_other', 'balance': Decimal('150000000'), 'currency': 'HKD'},
        
        # Fixed assets (Item 22.2)
        {'code': '5001', 'name': 'Equipment and Fixtures', 'category': 'fixed_assets', 'balance': Decimal('150000000'), 'currency': 'HKD'},
        {'code': '5002', 'name': 'Furniture and Fittings', 'category': 'fixed_assets', 'balance': Decimal('50000000'), 'currency': 'HKD'},
        {'code': '5003', 'name': 'Computer Equipment', 'category': 'fixed_assets', 'balance': Decimal('80000000'), 'currency': 'HKD'},
        
        # Accrued interest receivable (Item 22.1)
        {'code': '6001', 'name': 'Interest Receivable - Loans', 'category': 'accrued_interest_receivable', 'balance': Decimal('200000000'), 'currency': 'HKD'},
        {'code': '6002', 'name': 'Interest Receivable - Placements', 'category': 'accrued_interest_receivable', 'balance': Decimal('80000000'), 'currency': 'HKD'},
        
        # Accrued interest payable (Item 10.1)
        {'code': '7001', 'name': 'Interest Payable - Deposits', 'category': 'accrued_interest_payable', 'balance': Decimal('-120000000'), 'currency': 'HKD'},
        {'code': '7002', 'name': 'Interest Payable - Borrowings', 'category': 'accrued_interest_payable', 'balance': Decimal('-80000000'), 'currency': 'HKD'},
        
        # Suspense items (Items 10.2, 22.3)
        {'code': '8001', 'name': 'Suspense - Credits', 'category': 'suspense', 'balance': Decimal('100000000'), 'currency': 'HKD'},
        {'code': '8002', 'name': 'Suspense - Debits', 'category': 'suspense', 'balance': Decimal('-50000000'), 'currency': 'HKD'},
        
        # Other assets (Item 22.4)
        {'code': '9001', 'name': 'Prepaid Expenses', 'category': 'other_assets', 'balance': Decimal('30000000'), 'currency': 'HKD'},
        {'code': '9002', 'name': 'Deferred Tax Assets', 'category': 'other_assets', 'balance': Decimal('50000000'), 'currency': 'HKD'},
        {'code': '9003', 'name': 'Other Receivables', 'category': 'other_assets', 'balance': Decimal('45000000'), 'currency': 'HKD'},
        
        # Other liabilities (Item 10.3)
        {'code': '9101', 'name': 'Deferred Tax Liabilities', 'category': 'other_liabilities', 'balance': Decimal('-60000000'), 'currency': 'HKD'},
        {'code': '9102', 'name': 'Staff Provident Fund Payable', 'category': 'other_liabilities', 'balance': Decimal('-35000000'), 'currency': 'HKD'},
        
        # Provisions (Item 24)
        {'code': '9501', 'name': 'Specific Loan Loss Provisions', 'category': 'provisions', 'balance': Decimal('-400000000'), 'currency': 'HKD', 'is_specific': True},
        {'code': '9502', 'name': 'General Loan Loss Provisions', 'category': 'provisions', 'balance': Decimal('-150000000'), 'currency': 'HKD', 'is_general': True},
    ]
    
    for gl in gl_accounts:
        data['gl_accounts'].append({
            'gl_account_code': gl['code'],
            'gl_account_name': gl['name'],
            'account_category': gl['category'],
            'currency': gl['currency'],
            'balance': gl['balance'],
            'hkd_equivalent': gl['balance'] if gl['currency'] == 'HKD' else gl['balance'] * Decimal('7.8'),
            'is_specific_provision': gl.get('is_specific', False),
            'is_general_provision': gl.get('is_general', False)
        })
    
    # Generate Foreign Currency Swap Deposits (Part III)
    swap_id = 1
    for _ in range(10):
        currency = random.choice(['USD', 'EUR', 'GBP', 'JPY'])
        amount = Decimal(random.randint(1000000, 50000000))
        rates = {'USD': Decimal('7.8'), 'EUR': Decimal('8.5'), 'GBP': Decimal('10.0'), 'JPY': Decimal('0.052')}
        hkd_equiv = amount * rates.get(currency, Decimal('1.0'))
        
        data['foreign_currency_swaps'].append({
            'transaction_reference': f'SWP{swap_id:06d}',
            'currency': currency,
            'amount': amount,
            'hkd_equivalent': hkd_equiv,
            'swap_type': 'fx_swap',
            'remaining_maturity_days': random.choice([7, 30, 90, 180, 365]),
            'maturity_bucket': random.choice(['up_to_7_days', '8_days_to_1_month', '1_to_3_months', '3_to_12_months', 'over_1_year']),
            'counterparty_code': random.choice([c['code'] for c in customers if c['type'] != 'bank'])
        })
        swap_id += 1
    
    # Add some HKD deposits booked offshore (Item III.b)
    for _ in range(5):
        amount = Decimal(random.randint(5000000, 30000000))
        data['foreign_currency_swaps'].append({
            'transaction_reference': f'SWP{swap_id:06d}',
            'currency': 'HKD',
            'amount': amount,
            'hkd_equivalent': amount,
            'swap_type': 'hkd_offshore',
            'remaining_maturity_days': random.choice([30, 90, 180]),
            'maturity_bucket': random.choice(['8_days_to_1_month', '1_to_3_months', '3_to_12_months']),
            'counterparty_code': random.choice([c['code'] for c in customers if c['type'] != 'bank'])
        })
        swap_id += 1
    
    # Generate NCD Changes (Part IV)
    change_types = [
        ('issued_floating', 'primary', None),
        ('issued_fixed', 'primary', None),
        ('redemption', None, None),
        ('repurchase', None, None),
        ('sale_repurchased', None, None),
        ('secondary_purchase', None, 'secondary_hk'),
        ('secondary_sale', None, 'secondary_hk'),
        ('final_redemption', None, None)
    ]
    
    for change_type, market, transaction_type in change_types:
        for _ in range(random.randint(2, 5)):
            issuer = random.choice(['licensed_bank_hk', 'rlb_hk', 'dtc_hk', 'bank_outside_hk'])
            currency = random.choice(['HKD', 'USD'])
            amount = Decimal(random.randint(1000000, 50000000))
            rates = {'HKD': Decimal('1.0'), 'USD': Decimal('7.8')}
            hkd_equiv = amount * rates.get(currency, Decimal('1.0'))
            
            data['ncd_changes'].append({
                'transaction_reference': f'NCD{random.randint(100000, 999999)}',
                'change_type': change_type.replace('_floating', '').replace('_fixed', ''),
                'issuer_type': issuer,
                'issuer_country': 'HK' if 'hk' in issuer else 'US',
                'market_location': 'hk' if market == 'primary' or transaction_type == 'secondary_hk' else 'outside_hk',
                'interest_type': 'floating' if 'floating' in change_type else 'fixed' if 'fixed' in change_type else None,
                'currency': currency,
                'amount': amount,
                'hkd_equivalent': hkd_equiv
            })
    
    # Generate Securities Values (Part V)
    categories = [
        ('sold_under_repo', 'government_bond'),
        ('sold_under_repo', 'ncd'),
        ('sold_under_repo', 'other_debt'),
        ('unmatured_purchase', 'government_bond'),
        ('unmatured_purchase', 'ncd'),
        ('unmatured_purchase', 'other_debt'),
        ('acquired_under_reverse_repo', 'government_bond'),
        ('acquired_under_reverse_repo', 'ncd'),
        ('acquired_under_reverse_repo', 'other_debt'),
        ('unmatured_sale', 'government_bond'),
        ('unmatured_sale', 'ncd'),
        ('unmatured_sale', 'other_debt')
    ]
    
    for category, sec_type in categories:
        for _ in range(random.randint(2, 4)):
            ncd_issuer = None
            if sec_type == 'ncd':
                ncd_issuer = random.choice(['licensed_bank_hk', 'rlb_hk', 'dtc_hk', 'bank_outside_hk'])
            
            currency = random.choice(['HKD', 'USD'])
            amount = Decimal(random.randint(2000000, 80000000))
            rates = {'HKD': Decimal('1.0'), 'USD': Decimal('7.8')}
            hkd_equiv = amount * rates.get(currency, Decimal('1.0'))
            
            data['securities_values'].append({
                'transaction_reference': f'SEC{random.randint(100000, 999999)}',
                'transaction_type': category,
                'security_type': sec_type,
                'issuer_type': ncd_issuer,
                'currency': currency,
                'amount': amount,
                'hkd_equivalent': hkd_equiv
            })
    
    # Generate Market Maker Short Positions (Part VI)
    for _ in range(3):
        currency = 'HKD'
        amount = Decimal(random.randint(5000000, 25000000))
        data['market_maker_shorts'].append({
            'position_reference': f'MM{random.randint(100000, 999999)}',
            'currency': currency,
            'amount': amount,
            'hkd_equivalent': amount,
            'counterparty_code': random.choice([c['code'] for c in customers if c['type'] != 'bank'])
        })
    
    # Generate Residential Mortgages (Part VII)
    for _ in range(15):
        cust = random.choice([c for c in customers if c['type'] == 'individual'])
        mortgage_type = random.choice(['loan', 'security_backed'])
        currency = 'HKD'
        amount = Decimal(random.randint(2000000, 15000000))
        
        data['residential_mortgages'].append({
            'loan_reference': f'MTG{random.randint(100000, 999999)}',
            'loan_type': 'mortgage_loan' if mortgage_type == 'loan' else 'mbs',
            'principal_outstanding': amount,
            'hkd_equivalent': amount,
            'has_collateral': random.choice([True, False]),
            'loan_to_value_ratio': Decimal(random.randint(50, 90)) / Decimal('100')
        })
    
    # Generate Off-Balance Sheet Exposures (Part VIII)
    exposure_types = [
        'direct_credit_substitute',
        'transaction_contingent',
        'trade_contingent',
        'repo_agreement',
        'note_issuance_facility',
        'commitment_under_1yr',
        'commitment_over_1yr',
        'exchange_rate_contract',
        'interest_rate_contract',
        'equity_contract',
        'precious_metals',
        'commodities'
    ]
    
    for exp_type in exposure_types:
        for _ in range(random.randint(2, 5)):
            cp = random.choice(data['counterparties'])
            currency = random.choice(['HKD', 'USD'])
            amount = Decimal(random.randint(5000000, 100000000))
            rates = {'HKD': Decimal('1.0'), 'USD': Decimal('7.8')}
            hkd_equiv = amount * rates.get(currency, Decimal('1.0'))
            
            # Credit conversion factor varies by type
            ccf = {
                'direct_credit_substitute': Decimal('1.0'),
                'transaction_contingent': Decimal('0.5'),
                'trade_contingent': Decimal('0.2'),
                'repo_agreement': Decimal('1.0'),
                'note_issuance_facility': Decimal('0.5'),
                'commitment_under_1yr': Decimal('0.2'),
                'commitment_over_1yr': Decimal('0.5'),
                'exchange_rate_contract': Decimal('0.01'),
                'interest_rate_contract': Decimal('0.005'),
                'equity_contract': Decimal('0.1'),
                'precious_metals': Decimal('0.07'),
                'commodities': Decimal('0.1')
            }.get(exp_type, Decimal('1.0'))
            
            is_cancellable = 'cancellable' in exp_type or random.choice([True, False])
            maturity_months = random.randint(3, 36) if 'over_1yr' in exp_type else random.randint(1, 12)
            
            # Map exposure types to Part VIII categories
            type_map = {
                'direct_credit_substitute': 'direct_credit_substitutes',
                'transaction_contingent': 'transaction_related_contingencies',
                'trade_contingent': 'trade_related_contingencies',
                'repo_agreement': 'asset_sales_with_recourse',
                'note_issuance_facility': 'unused_credit_facilities',
                'commitment_under_1yr': 'unused_credit_facilities',
                'commitment_over_1yr': 'other_commitments',
                'exchange_rate_contract': 'other_commitments',
                'interest_rate_contract': 'other_commitments',
                'equity_contract': 'other_commitments',
                'precious_metals': 'other_commitments',
                'commodities': 'other_commitments'
            }
            
            # Determine counterparty category
            if cp['type'] == 'bank' and cp['country'] == 'HK':
                cp_cat = 'other_ai_hk'
            elif cp['type'] == 'bank':
                cp_cat = 'bank_outside_hk'
            else:
                cp_cat = 'non_bank'
            
            data['off_balance_sheet'].append({
                'exposure_reference': f'OBS{random.randint(100000, 999999)}',
                'exposure_type': type_map.get(exp_type, 'other_commitments'),
                'exposure_subtype': exp_type,
                'counterparty_code': cp['code'],
                'counterparty_category': cp_cat,
                'currency': currency,
                'notional_amount': amount,
                'hkd_equivalent': hkd_equiv
            })
    
    return data


def print_test_data_summary(data):
    """Print a summary of the generated test data."""
    print("=" * 60)
    print("TEST DATA SUMMARY")
    print("=" * 60)
    print(f"Counterparties: {len(data['counterparties'])}")
    print(f"  - Banks in HK: {sum(1 for c in data['counterparties'] if c['type'] == 'bank' and c['country'] == 'HK')}")
    print(f"  - Banks outside HK: {sum(1 for c in data['counterparties'] if c['type'] == 'bank' and c['country'] != 'HK')}")
    print(f"  - Non-bank customers: {sum(1 for c in data['counterparties'] if c['type'] not in ['bank', 'central_bank'])}")
    print(f"  - Central bank: {sum(1 for c in data['counterparties'] if c['type'] == 'central_bank')}")
    print(f"Deposit Accounts: {len(data['deposit_accounts'])}")
    print(f"Loan Accounts: {len(data['loan_accounts'])}")
    print(f"Due from Banks: {len(data['due_from_banks'])}")
    print(f"Due to Banks: {len(data['due_to_banks'])}")
    print(f"Negotiable Instruments: {len(data['negotiable_instruments'])} (NCDs + Other Debt)")
    print(f"Repo Transactions: {len(data['repo_transactions'])}")
    print(f"GL Accounts: {len(data['gl_accounts'])}")
    print(f"Foreign Currency Swaps: {len(data['foreign_currency_swaps'])}")
    print(f"NCD Changes: {len(data['ncd_changes'])}")
    print(f"Securities Values: {len(data['securities_values'])}")
    print(f"Market Maker Shorts: {len(data['market_maker_shorts'])}")
    print(f"Residential Mortgages: {len(data['residential_mortgages'])}")
    print(f"Off-Balance Sheet: {len(data['off_balance_sheet'])}")
    print("=" * 60)
    
    # Calculate expected coverage
    print("\nExpected MA(BS)1 Coverage:")
    print("  - Part I (Liabilities): Items 1-11")
    print("  - Part II (Assets): Items 12-25")
    print("  - Part III (Foreign Currency Swaps)")
    print("  - Part IV (NCD Changes)")
    print("  - Part V (Securities Values)")
    print("  - Part VI (Market Maker Shorts)")
    print("  - Part VII (Residential Mortgages)")
    print("  - Part VIII (Off-Balance Sheet)")
    print("  - Part IX (Country Breakdown)")
    print("=" * 60)


if __name__ == '__main__':
    data = generate_test_data()
    print_test_data_summary(data)
