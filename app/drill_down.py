"""
Drill-down functionality for MA(BS)1 report cells.

This module provides transparency into how aggregated values are calculated,
allowing users to see the source records and SQL logic behind each cell.
"""
from flask import url_for
from app import db
from app.source_models import (
    Counterparty, DepositAccount, LoanAccount, DueFromBank, DueToBank,
    NegotiableInstrument, RepoTransaction, GeneralLedgerAccount
)


# Define which item codes are calculated (totals/subtotals)
CALCULATED_ITEMS = {
    # Item 1: Capital and reserves
    '1.4': {'formula': '1.1 + 1.2 + 1.3', 'components': ['1.1', '1.2', '1.3']},
    
    # Item 5: Due to Exchange Fund
    '5d': {'formula': '5a + 5b + 5c', 'components': ['5a', '5b', '5c']},
    
    # Item 6: Deposits
    '6.1c': {'formula': '6.1a + 6.1b', 'components': ['6.1a', '6.1b']},
    '6.3e': {'formula': '6.3a + 6.3b + 6.3c + 6.3d', 'components': ['6.3a', '6.3b', '6.3c', '6.3d']},
    '6.4': {'formula': '6.1c + 6.2 + 6.3e', 'components': ['6.1c', '6.2', '6.3e']},
    
    # Item 7: Repos payable
    '7.4': {'formula': '7.1 + 7.2 + 7.3', 'components': ['7.1', '7.2', '7.3']},
    
    # Parts III-VIII: Memorandum Items (calculated totals)
    'III.c': {'formula': 'III.a + III.b', 'components': ['III.a', 'III.b']},
    'VII.c': {'formula': 'VII.a + VII.b', 'components': ['VII.a', 'VII.b']},
    'VIII.e': {'formula': 'VIII.a + VIII.b + VIII.c + VIII.d', 'components': ['VIII.a', 'VIII.b', 'VIII.c', 'VIII.d']},
    
    # Item 8: Due to banks
    '8.1e': {'formula': '8.1a + 8.1b + 8.1c + 8.1d', 'components': ['8.1a', '8.1b', '8.1c', '8.1d']},
    '8.2e': {'formula': '8.2a + 8.2b + 8.2c + 8.2d', 'components': ['8.2a', '8.2b', '8.2c', '8.2d']},
    '8.3e': {'formula': '8.3a + 8.3b + 8.3c + 8.3d', 'components': ['8.3a', '8.3b', '8.3c', '8.3d']},
    '8.4e': {'formula': '8.4a + 8.4b + 8.4c + 8.4d', 'components': ['8.4a', '8.4b', '8.4c', '8.4d']},
    '8.5': {'formula': '8.1e + 8.2e + 8.3e + 8.4e', 'components': ['8.1e', '8.2e', '8.3e', '8.4e']},
    
    # Item 9: NCDs issued
    '9.1e': {'formula': '9.1a + 9.1b + 9.1c + 9.1d', 'components': ['9.1a', '9.1b', '9.1c', '9.1d']},
    '9.2d': {'formula': '9.2a + 9.2b + 9.2c', 'components': ['9.2a', '9.2b', '9.2c']},
    '9.3': {'formula': '9.1e + 9.2d', 'components': ['9.1e', '9.2d']},
    
    # Item 10: Other liabilities
    '10.4': {'formula': '10.1 + 10.2 + 10.3', 'components': ['10.1', '10.2', '10.3']},
    
    # Item 11: Total liabilities
    '11': {'formula': '1.4 + 2 + 3 + 4 + 5d + 6.4 + 7.4 + 8.5 + 9.3 + 10.4', 
           'components': ['1.4', '2', '3', '4', '5d', '6.4', '7.4', '8.5', '9.3', '10.4']},
    
    # Item 14: Due from Exchange Fund
    '14d': {'formula': '14a + 14b + 14c', 'components': ['14a', '14b', '14c']},
    
    # Item 15: Loans
    '15.7g': {'formula': '15.1 + 15.2 + 15.3 + 15.4 + 15.5 + 15.6 + 15.7a + 15.7b + 15.7c + 15.7d + 15.7e + 15.7f',
              'components': ['15.1', '15.2', '15.3', '15.4', '15.5', '15.6', '15.7a', '15.7b', '15.7c', '15.7d', '15.7e', '15.7f']},
    
    # Item 16: Reverse repos
    '16.4': {'formula': '16.1 + 16.2 + 16.3', 'components': ['16.1', '16.2', '16.3']},
    
    # Item 17: Due from banks
    '17.1e': {'formula': '17.1a + 17.1b + 17.1c + 17.1d', 'components': ['17.1a', '17.1b', '17.1c', '17.1d']},
    '17.2e': {'formula': '17.2a + 17.2b + 17.2c + 17.2d', 'components': ['17.2a', '17.2b', '17.2c', '17.2d']},
    '17.3e': {'formula': '17.3a + 17.3b + 17.3c + 17.3d', 'components': ['17.3a', '17.3b', '17.3c', '17.3d']},
    '17.4e': {'formula': '17.4a + 17.4b + 17.4c + 17.4d', 'components': ['17.4a', '17.4b', '17.4c', '17.4d']},
    '17.5': {'formula': '17.1e + 17.2e + 17.3e + 17.4e', 'components': ['17.1e', '17.2e', '17.3e', '17.4e']},
    
    # Item 18: NCDs held
    '18.4e': {'formula': '18.1 + 18.2 + 18.3 (OR 18.4a + 18.4b + 18.4c + 18.4d)', 'components': ['18.1', '18.2', '18.3']},
    '18.5e': {'formula': '18.5a + 18.5b + 18.5c + 18.5d', 'components': ['18.5a', '18.5b', '18.5c', '18.5d']},
    '18.6': {'formula': '18.4e + 18.5e', 'components': ['18.4e', '18.5e']},
    
    # Item 19: Other debt instruments
    '19.1e': {'formula': '19.1a + 19.1b + 19.1c + 19.1d', 'components': ['19.1a', '19.1b', '19.1c', '19.1d']},
    '19.2c': {'formula': '19.2a1 + 19.2a2 + 19.2b1 + 19.2b2', 'components': ['19.2a1', '19.2a2', '19.2b1', '19.2b2']},
    '19.3c': {'formula': '19.3a + 19.3b', 'components': ['19.3a', '19.3b']},
    '19.4c': {'formula': '19.4a + 19.4b', 'components': ['19.4a', '19.4b']},
    '19.5c': {'formula': '19.5a + 19.5b', 'components': ['19.5a', '19.5b']},
    '19.6d': {'formula': '19.6a + 19.6b + 19.6c', 'components': ['19.6a', '19.6b', '19.6c']},
    
    # Item 20: Investments
    '20.1c': {'formula': '20.1a + 20.1b', 'components': ['20.1a', '20.1b']},
    '20.3': {'formula': '20.1c + 20.2', 'components': ['20.1c', '20.2']},
    
    # Item 21: Land and buildings
    '21.3': {'formula': '21.1 + 21.2', 'components': ['21.1', '21.2']},
    
    # Item 22: Other assets
    '22.5': {'formula': '22.1 + 22.2 + 22.3 + 22.4', 'components': ['22.1', '22.2', '22.3', '22.4']},
    
    # Item 23: Total assets
    '23': {'formula': '12 + 13 + 14d + 15.7g + 16.4 + 17.5 + 18.6 + 19.6d + 20.3 + 21.3 + 22.5',
           'components': ['12', '13', '14d', '15.7g', '16.4', '17.5', '18.6', '19.6d', '20.3', '21.3', '22.5']},
    
    # Item 25: Total assets less provisions
    '25': {'formula': '23 - 24', 'components': ['23', '24']},
}


def is_calculated_item(item_code):
    """Check if an item code is a calculated total/subtotal."""
    return item_code in CALCULATED_ITEMS


def get_calculation_formula(item_code):
    """Get the calculation formula for a calculated item."""
    info = CALCULATED_ITEMS.get(item_code)
    return info['formula'] if info else None


def get_calculation_components(item_code):
    """Get the component item codes that make up a calculated item."""
    info = CALCULATED_ITEMS.get(item_code)
    return info['components'] if info else []


class CellAggregationMetadata:
    """Metadata about how a report cell was aggregated."""
    
    def __init__(self, item_code, currency, source_table, filters, 
                 aggregation_type='SUM', amount_field='hkd_equivalent',
                 amount_field_display='HKD Equivalent',
                 join_conditions=None):
        self.item_code = item_code
        self.currency = currency  # 'hkd', 'usd', 'other', 'total'
        self.source_table = source_table
        self.filters = filters  # dict of filter conditions
        self.aggregation_type = aggregation_type
        self.amount_field = amount_field
        self.amount_field_display = amount_field_display
        self.record_count = 0
        self.records = []
        self.join_conditions = join_conditions or []  # List of (table, join_condition) tuples
    
    def to_dict(self):
        return {
            'item_code': self.item_code,
            'currency': self.currency,
            'source_table': self.source_table,
            'source_table_display': self._get_table_display_name(),
            'filters': self.filters,
            'aggregation_type': self.aggregation_type,
            'amount_field': self.amount_field,
            'amount_field_display': self.amount_field_display,
            'sql': self.generate_sql(),
            'natural_language': self.generate_natural_language(),
            'record_count': self.record_count
        }
    
    def _get_table_display_name(self):
        """Get human-readable table name."""
        table_names = {
            'deposit_accounts': 'Deposit Accounts',
            'loan_accounts': 'Loan Accounts',
            'due_from_banks': 'Due from Banks (Interbank Placements)',
            'due_to_banks': 'Due to Banks (Interbank Borrowings)',
            'negotiable_instruments': 'Negotiable Instruments (NCDs, Bonds)',
            'repo_transactions': 'Repo/Reverse Repo Transactions',
            'general_ledger_accounts': 'General Ledger Accounts',
        }
        return table_names.get(self.source_table, self.source_table)
    
    @property
    def sql(self):
        """SQL query property for template access."""
        return self.generate_sql()
    
    @property
    def natural_language(self):
        """Natural language description property for template access."""
        return self.generate_natural_language()
    
    def generate_sql(self):
        """Generate SQL query for this aggregation."""
        # Build FROM clause with joins
        from_clause = self.source_table
        for join_table, join_condition in self.join_conditions:
            from_clause += f"\n    JOIN {join_table} ON {join_condition}"
        
        sql = f"""SELECT 
    {self.aggregation_type}({self.source_table}.{self.amount_field}) as aggregated_amount,
    COUNT(*) as record_count
FROM {from_clause}
WHERE {self.source_table}.report_id = :report_id"""
        
        for column, value in self.filters.items():
            if isinstance(value, list):
                sql += f"\n    AND {column} IN ({', '.join([repr(v) for v in value])})"
            elif isinstance(value, bool):
                sql += f"\n    AND {column} IS {str(value).upper()}"
            else:
                sql += f"\n    AND {column} = {repr(value)}"
        
        return sql
    
    def generate_natural_language(self):
        """Generate human-readable description of the aggregation."""
        desc = f"{self.aggregation_type} of {self.amount_field_display} from {self._get_table_display_name()}"
        
        if self.filters:
            filter_descs = []
            for key, value in self.filters.items():
                if key == 'account_type':
                    filter_descs.append(f"account type is '{value}'")
                elif key == 'maturity_bucket':
                    filter_descs.append(f"maturity is '{value}'")
                elif key == 'counterparty_category':
                    filter_descs.append(f"counterparty type is '{value}'")
                elif key == 'loan_purpose':
                    filter_descs.append(f"loan purpose is '{value}'")
                elif key == 'currency':
                    filter_descs.append(f"original currency is '{value}'")
                elif key == 'account_category':
                    filter_descs.append(f"GL account category is '{value}'")
                elif key == 'instrument_type':
                    filter_descs.append(f"instrument type is '{value}'")
                elif key == 'holding_status':
                    filter_descs.append(f"holding status is '{value}'")
                elif key == 'counterparties.residency_status':
                    display_residency = value.replace('_', ' ').title()
                    filter_descs.append(f"counterparty residency is '{display_residency}'")
                elif key == 'counterparties.counterparty_type':
                    filter_descs.append(f"counterparty type is '{value}'")
                elif key == 'counterparties.country_code':
                    filter_descs.append(f"country is '{value}'")
                elif key == 'place_of_use':
                    filter_descs.append(f"place of use is '{value}'")
                elif key == 'is_specific_provision':
                    if value:
                        filter_descs.append("specific provision")
                elif key == 'is_country_risk_provision':
                    if value:
                        filter_descs.append("country risk provision")
                elif key == 'is_general_provision':
                    if value:
                        filter_descs.append("general provision")
            
            if filter_descs:
                desc += " where " + ", ".join(filter_descs)
        
        return desc


def get_aggregation_metadata(item_code, currency='total'):
    """
    Get metadata about how a specific report cell was calculated.
    
    This maps MA(BS)1 item codes to their source tables and filters.
    """
    
    # Handle Part X (Residency Breakdown) items
    if item_code.startswith('X.'):
        parts = item_code.split('.')
        if len(parts) >= 3:
            # Parts are: ['X', '6', '1', 'hk_residents'] for 'X.6.1.hk_residents'
            # or ['X', '19', '2b', '1', 'hk_residents'] for 'X.19.2b.1.hk_residents'
            residency = parts[-1]  # e.g., 'hk_residents', 'non_hk_residents'
            
            # Check if there's a sub-item (single digit '1' or '2' at position -2)
            # and we have enough parts (5 parts means there's a sub-item)
            if len(parts) == 5 and parts[-2] in ['1', '2']:
                # Has sub-item: X.19.2b.1.hk_residents
                sub_item = parts[-2]
                base_item = '.'.join(parts[1:-2])  # '19.2b'
            else:
                # No sub-item: X.6.1.hk_residents (4 parts) or X.15.7.hk_residents (4 parts)
                sub_item = None
                base_item = '.'.join(parts[1:-1])  # '6.1' or '15.7'
            
            # For Part X Total column (sum of HK$ + US$ + Other), return calculated metadata
            if currency == 'total':
                return CalculatedCellMetadata(
                    item_code=item_code,
                    formula='HK$ + US$ + Other Currencies',
                    components=[f'{item_code}.hkd', f'{item_code}.usd', f'{item_code}.other']
                )
            
            # Map base item to source table and filters
            return get_part_x_metadata(base_item, sub_item, residency, currency)
    
    # Handle Part IX (Country Breakdown) items
    if item_code.startswith('IX.'):
        parts = item_code.split('.')
        if len(parts) >= 3:
            category = parts[1]  # e.g., 'liabilities_to_banks'
            country = parts[2]  # e.g., 'mainland_china'
            return get_part9_metadata(category, country, currency)
    
    # If it's a calculated item (sum of other items), return special metadata
    if is_calculated_item(item_code):
        formula = get_calculation_formula(item_code)
        components = get_calculation_components(item_code)
        return CalculatedCellMetadata(item_code, formula, components)
    
    # For ALL report items, the Total column (sum of HK$ + US$ + Other) is calculated
    # This applies to Parts I-II, III-VIII, and X (Part IX is handled separately above)
    if currency == 'total' and not item_code.startswith('IX.'):
        return CalculatedCellMetadata(
            item_code=item_code,
            formula='HK$ + US$ + Other Currencies',
            components=[f'{item_code}.hkd', f'{item_code}.usd', f'{item_code}.other']
        )
    
    # Map item codes to their aggregation logic with specific amount fields
    metadata_map = {
        # Item 6: Deposits from customers
        '6.1a': CellAggregationMetadata('6.1a', currency, 'deposit_accounts', 
            {'account_type': 'demand', 'is_interest_bearing': True},
            amount_field='principal_balance', amount_field_display='Principal Balance'),
        '6.1b': CellAggregationMetadata('6.1b', currency, 'deposit_accounts',
            {'account_type': 'demand', 'is_interest_bearing': False},
            amount_field='principal_balance', amount_field_display='Principal Balance'),
        '6.2': CellAggregationMetadata('6.2', currency, 'deposit_accounts',
            {'account_type': 'savings'},
            amount_field='principal_balance', amount_field_display='Principal Balance'),
        '6.3a': CellAggregationMetadata('6.3a', currency, 'deposit_accounts',
            {'account_type': ['time', 'call', 'notice'], 'maturity_bucket': 'up_to_7_days'},
            amount_field='principal_balance', amount_field_display='Principal Balance'),
        '6.3b': CellAggregationMetadata('6.3b', currency, 'deposit_accounts',
            {'account_type': ['time', 'call', 'notice'], 'maturity_bucket': '8_days_to_1_month'},
            amount_field='principal_balance', amount_field_display='Principal Balance'),
        '6.3c': CellAggregationMetadata('6.3c', currency, 'deposit_accounts',
            {'account_type': ['time', 'call', 'notice'], 'maturity_bucket': '1_to_3_months'},
            amount_field='principal_balance', amount_field_display='Principal Balance'),
        '6.3d': CellAggregationMetadata('6.3d', currency, 'deposit_accounts',
            {'account_type': ['time', 'call', 'notice'], 'maturity_bucket': 'over_3_months'},
            amount_field='principal_balance', amount_field_display='Principal Balance'),
        
        # Item 8: Due to banks
        '8.1a': CellAggregationMetadata('8.1a', currency, 'due_to_banks',
            {'counterparty_category': 'connected_ai_hk', 'is_callable_on_demand': True},
            amount_field='amount', amount_field_display='Principal Amount'),
        '8.1b': CellAggregationMetadata('8.1b', currency, 'due_to_banks',
            {'counterparty_category': 'connected_ai_hk', 'maturity_bucket': 'up_to_1_month'},
            amount_field='amount', amount_field_display='Principal Amount'),
        '8.1c': CellAggregationMetadata('8.1c', currency, 'due_to_banks',
            {'counterparty_category': 'connected_ai_hk', 'maturity_bucket': '1_to_3_months'},
            amount_field='amount', amount_field_display='Principal Amount'),
        '8.1d': CellAggregationMetadata('8.1d', currency, 'due_to_banks',
            {'counterparty_category': 'connected_ai_hk', 'maturity_bucket': 'over_3_months'},
            amount_field='amount', amount_field_display='Principal Amount'),
        
        '8.2a': CellAggregationMetadata('8.2a', currency, 'due_to_banks',
            {'counterparty_category': 'other_ai_hk', 'is_callable_on_demand': True},
            amount_field='amount', amount_field_display='Principal Amount'),
        '8.2b': CellAggregationMetadata('8.2b', currency, 'due_to_banks',
            {'counterparty_category': 'other_ai_hk', 'maturity_bucket': 'up_to_1_month'},
            amount_field='amount', amount_field_display='Principal Amount'),
        '8.2c': CellAggregationMetadata('8.2c', currency, 'due_to_banks',
            {'counterparty_category': 'other_ai_hk', 'maturity_bucket': '1_to_3_months'},
            amount_field='amount', amount_field_display='Principal Amount'),
        '8.2d': CellAggregationMetadata('8.2d', currency, 'due_to_banks',
            {'counterparty_category': 'other_ai_hk', 'maturity_bucket': 'over_3_months'},
            amount_field='amount', amount_field_display='Principal Amount'),
        
        # Item 15: Loans
        '15.1': CellAggregationMetadata('15.1', currency, 'loan_accounts',
            {'loan_purpose': 'import_export'},
            amount_field='principal_outstanding', amount_field_display='Principal Outstanding'),
        '15.2': CellAggregationMetadata('15.2', currency, 'loan_accounts',
            {'loan_purpose': 'merchandising_trade'},
            amount_field='principal_outstanding', amount_field_display='Principal Outstanding'),
        '15.3': CellAggregationMetadata('15.3', currency, 'loan_accounts',
            {'loan_purpose': 'use_in_hk'},
            amount_field='principal_outstanding', amount_field_display='Principal Outstanding'),
        '15.4': CellAggregationMetadata('15.4', currency, 'loan_accounts',
            {'loan_purpose': 'use_outside_hk'},
            amount_field='principal_outstanding', amount_field_display='Principal Outstanding'),
        '15.7a': CellAggregationMetadata('15.7a', currency, 'loan_accounts',
            {'facility_type': 'overdraft'},
            amount_field='principal_outstanding', amount_field_display='Principal Outstanding'),
        '15.7b': CellAggregationMetadata('15.7b', currency, 'loan_accounts',
            {'facility_type': ['term_loan', 'trade_finance'], 'maturity_bucket': 'on_demand'},
            amount_field='principal_outstanding', amount_field_display='Principal Outstanding'),
        '15.7c': CellAggregationMetadata('15.7c', currency, 'loan_accounts',
            {'maturity_bucket': 'up_to_1_month'},
            amount_field='principal_outstanding', amount_field_display='Principal Outstanding'),
        '15.7d': CellAggregationMetadata('15.7d', currency, 'loan_accounts',
            {'maturity_bucket': '1_to_3_months'},
            amount_field='principal_outstanding', amount_field_display='Principal Outstanding'),
        '15.7e': CellAggregationMetadata('15.7e', currency, 'loan_accounts',
            {'maturity_bucket': '3_to_12_months'},
            amount_field='principal_outstanding', amount_field_display='Principal Outstanding'),
        '15.7f': CellAggregationMetadata('15.7f', currency, 'loan_accounts',
            {'maturity_bucket': 'over_1_year'},
            amount_field='principal_outstanding', amount_field_display='Principal Outstanding'),
        
        # Item 17: Due from banks
        '17.1a': CellAggregationMetadata('17.1a', currency, 'due_from_banks',
            {'counterparty_category': 'connected_ai_hk', 'is_callable_on_demand': True},
            amount_field='amount', amount_field_display='Principal Amount'),
        '17.1b': CellAggregationMetadata('17.1b', currency, 'due_from_banks',
            {'counterparty_category': 'connected_ai_hk', 'maturity_bucket': 'up_to_1_month'},
            amount_field='amount', amount_field_display='Principal Amount'),
        '17.1c': CellAggregationMetadata('17.1c', currency, 'due_from_banks',
            {'counterparty_category': 'connected_ai_hk', 'maturity_bucket': '1_to_3_months'},
            amount_field='amount', amount_field_display='Principal Amount'),
        '17.1d': CellAggregationMetadata('17.1d', currency, 'due_from_banks',
            {'counterparty_category': 'connected_ai_hk', 'maturity_bucket': 'over_3_months'},
            amount_field='amount', amount_field_display='Principal Amount'),
        
        # Item 18: NCDs held
        '18.1': CellAggregationMetadata('18.1', currency, 'negotiable_instruments',
            {'instrument_type': 'ncd', 'holding_status': 'held_by_ai', 'issuer_type': 'licensed_bank_hk'},
            amount_field='book_value', amount_field_display='Book Value'),
        '18.2': CellAggregationMetadata('18.2', currency, 'negotiable_instruments',
            {'instrument_type': 'ncd', 'holding_status': 'held_by_ai', 'issuer_type': 'rlb_hk'},
            amount_field='book_value', amount_field_display='Book Value'),
        '18.3': CellAggregationMetadata('18.3', currency, 'negotiable_instruments',
            {'instrument_type': 'ncd', 'holding_status': 'held_by_ai', 'issuer_type': 'dtc_hk'},
            amount_field='book_value', amount_field_display='Book Value'),
        '18.4a': CellAggregationMetadata('18.4a', currency, 'negotiable_instruments',
            {'instrument_type': 'ncd', 'holding_status': 'held_by_ai', 'issuer_country': 'HK', 'maturity_bucket': 'up_to_1_month'},
            amount_field='book_value', amount_field_display='Book Value'),
        '18.4b': CellAggregationMetadata('18.4b', currency, 'negotiable_instruments',
            {'instrument_type': 'ncd', 'holding_status': 'held_by_ai', 'issuer_country': 'HK', 'maturity_bucket': '1_to_3_months'},
            amount_field='book_value', amount_field_display='Book Value'),
        '18.4c': CellAggregationMetadata('18.4c', currency, 'negotiable_instruments',
            {'instrument_type': 'ncd', 'holding_status': 'held_by_ai', 'issuer_country': 'HK', 'maturity_bucket': '3_to_12_months'},
            amount_field='book_value', amount_field_display='Book Value'),
        '18.4d': CellAggregationMetadata('18.4d', currency, 'negotiable_instruments',
            {'instrument_type': 'ncd', 'holding_status': 'held_by_ai', 'issuer_country': 'HK', 'maturity_bucket': 'over_1_year'},
            amount_field='book_value', amount_field_display='Book Value'),
        
        # Parts III-VIII: Memorandum Items (Loans breakdown by purpose/type)
        # Part III: Loans for import/export trade
        'III.a': CellAggregationMetadata('III.a', currency, 'loan_accounts',
            {'loan_purpose': 'import_export_trade'},
            amount_field='principal_outstanding', amount_field_display='Principal Outstanding'),
        'III.b': CellAggregationMetadata('III.b', currency, 'loan_accounts',
            {'loan_purpose': 'merchandising_trade'},
            amount_field='principal_outstanding', amount_field_display='Principal Outstanding'),
        'III.c': CellAggregationMetadata('III.c', currency, 'loan_accounts',
            {'loan_purpose': 'export_trade'},
            amount_field='principal_outstanding', amount_field_display='Principal Outstanding'),
        
        # Part IV: Loans for use in HK (need JOIN to counterparties for counterparty_type)
        'IV.a': CellAggregationMetadata('IV.a', currency, 'loan_accounts',
            {'place_of_use': 'HK', 'counterparties.counterparty_type': 'non_individual'},
            amount_field='principal_outstanding', amount_field_display='Principal Outstanding',
            join_conditions=[('counterparties', 'loan_accounts.counterparty_id = counterparties.id')]),
        'IV.b': CellAggregationMetadata('IV.b', currency, 'loan_accounts',
            {'place_of_use': 'HK', 'counterparties.counterparty_type': 'individual'},
            amount_field='principal_outstanding', amount_field_display='Principal Outstanding',
            join_conditions=[('counterparties', 'loan_accounts.counterparty_id = counterparties.id')]),
        
        # Part V: Other loans (need JOIN to counterparties for counterparty_type)
        'V.a': CellAggregationMetadata('V.a', currency, 'loan_accounts',
            {'place_of_use': 'outside_HK', 'loan_purpose': 'merchandising_trade'},
            amount_field='principal_outstanding', amount_field_display='Principal Outstanding'),
        'V.b': CellAggregationMetadata('V.b', currency, 'loan_accounts',
            {'place_of_use': 'outside_HK', 'counterparties.counterparty_type': 'bank'},
            amount_field='principal_outstanding', amount_field_display='Principal Outstanding',
            join_conditions=[('counterparties', 'loan_accounts.counterparty_id = counterparties.id')]),
        'V.c': CellAggregationMetadata('V.c', currency, 'loan_accounts',
            {'place_of_use': 'outside_HK', 'counterparties.counterparty_type': 'non_bank'},
            amount_field='principal_outstanding', amount_field_display='Principal Outstanding',
            join_conditions=[('counterparties', 'loan_accounts.counterparty_id = counterparties.id')]),
        
        # Part VI: Loans to individuals (need JOIN to counterparties for counterparty_type)
        'VI.a': CellAggregationMetadata('VI.a', currency, 'loan_accounts',
            {'counterparties.counterparty_type': 'individual', 'loan_purpose': 'residential_purchase_hk'},
            amount_field='principal_outstanding', amount_field_display='Principal Outstanding',
            join_conditions=[('counterparties', 'loan_accounts.counterparty_id = counterparties.id')]),
        'VI.b': CellAggregationMetadata('VI.b', currency, 'loan_accounts',
            {'counterparties.counterparty_type': 'individual', 'loan_purpose': 'residential_purchase_outside_hk'},
            amount_field='principal_outstanding', amount_field_display='Principal Outstanding',
            join_conditions=[('counterparties', 'loan_accounts.counterparty_id = counterparties.id')]),
        'VI.c': CellAggregationMetadata('VI.c', currency, 'loan_accounts',
            {'counterparties.counterparty_type': 'individual', 'loan_purpose': 'other_private_purpose'},
            amount_field='principal_outstanding', amount_field_display='Principal Outstanding',
            join_conditions=[('counterparties', 'loan_accounts.counterparty_id = counterparties.id')]),
        
        # Part VII: Residential mortgage loans
        'VII.a': CellAggregationMetadata('VII.a', currency, 'loan_accounts',
            {'facility_type': 'mortgage', 'loan_purpose': 'residential_purchase_hk'},
            amount_field='principal_outstanding', amount_field_display='Principal Outstanding'),
        'VII.b': CellAggregationMetadata('VII.b', currency, 'loan_accounts',
            {'facility_type': 'mortgage', 'loan_purpose': 'residential_purchase_outside_hk'},
            amount_field='principal_outstanding', amount_field_display='Principal Outstanding'),
        # VII.c is calculated (sum of VII.a + VII.b)
        
        # Part VIII: Provisions (use boolean flags on GL accounts)
        'VIII.a': CellAggregationMetadata('VIII.a', currency, 'general_ledger_accounts',
            {'is_specific_provision': True},
            amount_field='balance', amount_field_display='GL Balance'),
        'VIII.b': CellAggregationMetadata('VIII.b', currency, 'general_ledger_accounts',
            {'is_country_risk_provision': True},
            amount_field='balance', amount_field_display='GL Balance'),
        'VIII.c': CellAggregationMetadata('VIII.c', currency, 'general_ledger_accounts',
            {'is_general_provision': True},
            amount_field='balance', amount_field_display='GL Balance'),
        'VIII.d': CellAggregationMetadata('VIII.d', currency, 'general_ledger_accounts',
            {'account_category': 'provision', 'is_specific_provision': False, 'is_country_risk_provision': False, 'is_general_provision': False},
            amount_field='balance', amount_field_display='GL Balance'),
        # VIII.e is calculated (sum of VIII.a + VIII.b + VIII.c + VIII.d)
        
        # ============================================================================
        # GL Items - Items 1, 2, 3, 4, 10, 12, 13, 22 (from General Ledger)
        # ============================================================================
        # Item 1: Capital and reserves (1.1, 1.2, 1.3)
        '1.1': CellAggregationMetadata('1.1', currency, 'general_ledger_accounts',
            {'account_category': 'capital'},
            amount_field='balance', amount_field_display='GL Balance'),
        '1.2': CellAggregationMetadata('1.2', currency, 'general_ledger_accounts',
            {'account_category': 'reserves'},
            amount_field='balance', amount_field_display='GL Balance'),
        '1.3': CellAggregationMetadata('1.3', currency, 'general_ledger_accounts',
            {'account_category': 'retained_earnings'},
            amount_field='balance', amount_field_display='GL Balance'),
        
        # Item 2: Qualifying capital instruments
        '2': CellAggregationMetadata('2', currency, 'general_ledger_accounts',
            {'account_category': 'qualifying_capital'},
            amount_field='balance', amount_field_display='GL Balance'),
        
        # Item 3: Other capital instruments
        '3': CellAggregationMetadata('3', currency, 'general_ledger_accounts',
            {'account_category': 'other_capital'},
            amount_field='balance', amount_field_display='GL Balance'),
        
        # Item 4: Notes in circulation
        '4': CellAggregationMetadata('4', currency, 'general_ledger_accounts',
            {'account_category': 'notes_in_circulation'},
            amount_field='balance', amount_field_display='GL Balance'),
        
        # Item 10: Other liabilities (10.1, 10.2, 10.3)
        '10.1': CellAggregationMetadata('10.1', currency, 'general_ledger_accounts',
            {'account_category': 'accrued_interest_payable'},
            amount_field='balance', amount_field_display='GL Balance'),
        '10.2': CellAggregationMetadata('10.2', currency, 'general_ledger_accounts',
            {'account_category': 'suspense'},
            amount_field='balance', amount_field_display='GL Balance'),
        '10.3': CellAggregationMetadata('10.3', currency, 'general_ledger_accounts',
            {'account_category': 'other_liabilities'},
            amount_field='balance', amount_field_display='GL Balance'),
        
        # Item 12: Cash
        '12': CellAggregationMetadata('12', currency, 'general_ledger_accounts',
            {'account_category': 'cash'},
            amount_field='balance', amount_field_display='GL Balance'),
        
        # Item 13: Government certificate of indebtedness
        '13': CellAggregationMetadata('13', currency, 'general_ledger_accounts',
            {'account_category': 'govt_certificate'},
            amount_field='balance', amount_field_display='GL Balance'),
        
        # Item 22: Other assets (22.1, 22.2, 22.3, 22.4)
        '22.1': CellAggregationMetadata('22.1', currency, 'general_ledger_accounts',
            {'account_category': 'accrued_interest_receivable'},
            amount_field='balance', amount_field_display='GL Balance'),
        '22.2': CellAggregationMetadata('22.2', currency, 'general_ledger_accounts',
            {'account_category': 'fixed_assets'},
            amount_field='balance', amount_field_display='GL Balance'),
        '22.3': CellAggregationMetadata('22.3', currency, 'general_ledger_accounts',
            {'account_category': 'bank_premises'},
            amount_field='balance', amount_field_display='GL Balance'),
        '22.4': CellAggregationMetadata('22.4', currency, 'general_ledger_accounts',
            {'account_category': 'other_assets'},
            amount_field='balance', amount_field_display='GL Balance'),
        
        # Item 24: Provisions (deducted from assets)
        '24': CellAggregationMetadata('24', currency, 'general_ledger_accounts',
            {'account_category': 'provisions'},
            amount_field='balance', amount_field_display='GL Balance'),
        
        # ============================================================================
        # Item 5: Due to Exchange Fund (5a, 5b, 5c)
        # ============================================================================
        '5a': CellAggregationMetadata('5a', currency, 'due_to_banks',
            {'counterparty_category': 'exchange_fund_hk', 'is_callable_on_demand': True},
            amount_field='amount', amount_field_display='Principal Amount'),
        '5b': CellAggregationMetadata('5b', currency, 'due_to_banks',
            {'counterparty_category': 'exchange_fund_hk', 'maturity_bucket': 'up_to_1_month'},
            amount_field='amount', amount_field_display='Principal Amount'),
        '5c': CellAggregationMetadata('5c', currency, 'due_to_banks',
            {'counterparty_category': 'exchange_fund_hk', 'maturity_bucket': '1_to_3_months'},
            amount_field='amount', amount_field_display='Principal Amount'),
        
        # ============================================================================
        # Item 7: Amount payable under repos (7.1, 7.2, 7.3)
        # ============================================================================
        '7.1': CellAggregationMetadata('7.1', currency, 'repo_transactions',
            {'transaction_type': 'repo', 'counterparty_category': 'ai_hk'},
            amount_field='principal_amount', amount_field_display='Principal Amount'),
        '7.2': CellAggregationMetadata('7.2', currency, 'repo_transactions',
            {'transaction_type': 'repo', 'counterparty_category': 'bank_outside_hk'},
            amount_field='principal_amount', amount_field_display='Principal Amount'),
        '7.3': CellAggregationMetadata('7.3', currency, 'repo_transactions',
            {'transaction_type': 'repo', 'counterparty_category': 'non_bank'},
            amount_field='principal_amount', amount_field_display='Principal Amount'),
        
        # ============================================================================
        # Item 9: Negotiable debt instruments issued (9.1a-d, 9.2a-c)
        # ============================================================================
        '9.1a': CellAggregationMetadata('9.1a', currency, 'negotiable_instruments',
            {'instrument_type': 'ncd', 'holding_status': 'issued_by_ai', 'issuer_type': 'licensed_bank_hk'},
            amount_field='face_value', amount_field_display='Face Value'),
        '9.1b': CellAggregationMetadata('9.1b', currency, 'negotiable_instruments',
            {'instrument_type': 'ncd', 'holding_status': 'issued_by_ai', 'issuer_type': 'rlb_hk'},
            amount_field='face_value', amount_field_display='Face Value'),
        '9.1c': CellAggregationMetadata('9.1c', currency, 'negotiable_instruments',
            {'instrument_type': 'ncd', 'holding_status': 'issued_by_ai', 'issuer_type': 'dtc_hk'},
            amount_field='face_value', amount_field_display='Face Value'),
        '9.1d': CellAggregationMetadata('9.1d', currency, 'negotiable_instruments',
            {'instrument_type': 'ncd', 'holding_status': 'issued_by_ai', 'issuer_type': 'bank_outside_hk'},
            amount_field='face_value', amount_field_display='Face Value'),
        '9.2a': CellAggregationMetadata('9.2a', currency, 'negotiable_instruments',
            {'instrument_type': 'commercial_paper', 'holding_status': 'issued_by_ai'},
            amount_field='face_value', amount_field_display='Face Value'),
        '9.2b': CellAggregationMetadata('9.2b', currency, 'negotiable_instruments',
            {'instrument_type': 'bill', 'holding_status': 'issued_by_ai'},
            amount_field='face_value', amount_field_display='Face Value'),
        '9.2c': CellAggregationMetadata('9.2c', currency, 'negotiable_instruments',
            {'instrument_type': 'acceptance', 'holding_status': 'issued_by_ai'},
            amount_field='face_value', amount_field_display='Face Value'),
        
        # ============================================================================
        # Item 14: Due from Exchange Fund (14a, 14b, 14c)
        # ============================================================================
        '14a': CellAggregationMetadata('14a', currency, 'due_from_banks',
            {'counterparty_category': 'exchange_fund_hk', 'is_callable_on_demand': True},
            amount_field='amount', amount_field_display='Principal Amount'),
        '14b': CellAggregationMetadata('14b', currency, 'due_from_banks',
            {'counterparty_category': 'exchange_fund_hk', 'maturity_bucket': 'up_to_1_month'},
            amount_field='amount', amount_field_display='Principal Amount'),
        '14c': CellAggregationMetadata('14c', currency, 'due_from_banks',
            {'counterparty_category': 'exchange_fund_hk', 'maturity_bucket': '1_to_3_months'},
            amount_field='amount', amount_field_display='Principal Amount'),
        
        # ============================================================================
        # Item 16: Amount receivable under reverse repos (16.1, 16.2, 16.3)
        # ============================================================================
        '16.1': CellAggregationMetadata('16.1', currency, 'repo_transactions',
            {'transaction_type': 'reverse_repo', 'counterparty_category': 'ai_hk'},
            amount_field='principal_amount', amount_field_display='Principal Amount'),
        '16.2': CellAggregationMetadata('16.2', currency, 'repo_transactions',
            {'transaction_type': 'reverse_repo', 'counterparty_category': 'bank_outside_hk'},
            amount_field='principal_amount', amount_field_display='Principal Amount'),
        '16.3': CellAggregationMetadata('16.3', currency, 'repo_transactions',
            {'transaction_type': 'reverse_repo', 'counterparty_category': 'non_bank'},
            amount_field='principal_amount', amount_field_display='Principal Amount'),
        
        # ============================================================================
        # Item 19: Other debt instruments held (19.1a-d, 19.2a1, 19.2a2, 19.2b1, 19.2b2, 19.3a-b, 19.4a-b, 19.5a-b, 19.6a-c)
        # ============================================================================
        '19.1a': CellAggregationMetadata('19.1a', currency, 'negotiable_instruments',
            {'instrument_type': 'government_bond', 'holding_status': 'held_by_ai', 'issuer_country': 'HK'},
            amount_field='book_value', amount_field_display='Book Value'),
        '19.1b': CellAggregationMetadata('19.1b', currency, 'negotiable_instruments',
            {'instrument_type': 'government_bond', 'holding_status': 'held_by_ai', 'issuer_country': 'CN'},
            amount_field='book_value', amount_field_display='Book Value'),
        '19.1c': CellAggregationMetadata('19.1c', currency, 'negotiable_instruments',
            {'instrument_type': 'government_bond', 'holding_status': 'held_by_ai', 'issuer_country': 'US'},
            amount_field='book_value', amount_field_display='Book Value'),
        '19.1d': CellAggregationMetadata('19.1d', currency, 'negotiable_instruments',
            {'instrument_type': 'government_bond', 'holding_status': 'held_by_ai', 'issuer_country': 'OTH'},
            amount_field='book_value', amount_field_display='Book Value'),
        '19.2a1': CellAggregationMetadata('19.2a1', currency, 'negotiable_instruments',
            {'instrument_type': 'acceptance', 'holding_status': 'held_by_ai', 'issuer_type': 'bank', 'is_under_repo': False},
            amount_field='book_value', amount_field_display='Book Value'),
        '19.2a2': CellAggregationMetadata('19.2a2', currency, 'negotiable_instruments',
            {'instrument_type': 'acceptance', 'holding_status': 'held_by_ai', 'issuer_type': 'bank', 'is_under_repo': True},
            amount_field='book_value', amount_field_display='Book Value'),
        '19.2b1': CellAggregationMetadata('19.2b1', currency, 'negotiable_instruments',
            {'instrument_type': 'acceptance', 'holding_status': 'held_by_ai', 'issuer_type': 'non_bank', 'is_under_repo': False},
            amount_field='book_value', amount_field_display='Book Value'),
        '19.2b2': CellAggregationMetadata('19.2b2', currency, 'negotiable_instruments',
            {'instrument_type': 'acceptance', 'holding_status': 'held_by_ai', 'issuer_type': 'non_bank', 'is_under_repo': True},
            amount_field='book_value', amount_field_display='Book Value'),
        '19.3a': CellAggregationMetadata('19.3a', currency, 'negotiable_instruments',
            {'instrument_type': 'floating_rate_note', 'holding_status': 'held_by_ai'},
            amount_field='book_value', amount_field_display='Book Value'),
        '19.3b': CellAggregationMetadata('19.3b', currency, 'negotiable_instruments',
            {'instrument_type': 'commercial_paper', 'holding_status': 'held_by_ai'},
            amount_field='book_value', amount_field_display='Book Value'),
        '19.4a': CellAggregationMetadata('19.4a', currency, 'negotiable_instruments',
            {'instrument_type': 'bill', 'holding_status': 'held_by_ai', 'is_unmatured_purchase': True},
            amount_field='book_value', amount_field_display='Book Value'),
        '19.4b': CellAggregationMetadata('19.4b', currency, 'negotiable_instruments',
            {'instrument_type': 'bill', 'holding_status': 'held_by_ai', 'is_unmatured_purchase': False},
            amount_field='book_value', amount_field_display='Book Value'),
        '19.5a': CellAggregationMetadata('19.5a', currency, 'negotiable_instruments',
            {'instrument_type': 'ncd', 'holding_status': 'held_by_ai', 'issuer_type': 'non_bank_hk'},
            amount_field='book_value', amount_field_display='Book Value'),
        '19.5b': CellAggregationMetadata('19.5b', currency, 'negotiable_instruments',
            {'instrument_type': 'ncd', 'holding_status': 'held_by_ai', 'issuer_type': 'non_bank_outside_hk'},
            amount_field='book_value', amount_field_display='Book Value'),
        '19.6a': CellAggregationMetadata('19.6a', currency, 'negotiable_instruments',
            {'instrument_type': 'other_debt', 'holding_status': 'held_by_ai', 'issuer_type': 'bank_hk'},
            amount_field='book_value', amount_field_display='Book Value'),
        '19.6b': CellAggregationMetadata('19.6b', currency, 'negotiable_instruments',
            {'instrument_type': 'other_debt', 'holding_status': 'held_by_ai', 'issuer_type': 'bank_outside_hk'},
            amount_field='book_value', amount_field_display='Book Value'),
        '19.6c': CellAggregationMetadata('19.6c', currency, 'negotiable_instruments',
            {'instrument_type': 'other_debt', 'holding_status': 'held_by_ai', 'issuer_type': 'non_bank'},
            amount_field='book_value', amount_field_display='Book Value'),
        
        # ============================================================================
        # Item 20: Investments (20.1a, 20.1b, 20.2)
        # ============================================================================
        '20.1a': CellAggregationMetadata('20.1a', currency, 'general_ledger_accounts',
            {'account_category': 'shares_securities_hk'},
            amount_field='balance', amount_field_display='GL Balance'),
        '20.1b': CellAggregationMetadata('20.1b', currency, 'general_ledger_accounts',
            {'account_category': 'shares_securities_outside_hk'},
            amount_field='balance', amount_field_display='GL Balance'),
        '20.2': CellAggregationMetadata('20.2', currency, 'general_ledger_accounts',
            {'account_category': 'investment_fund'},
            amount_field='balance', amount_field_display='GL Balance'),
        
        # ============================================================================
        # Item 21: Land and buildings (21.1, 21.2)
        # ============================================================================
        '21.1': CellAggregationMetadata('21.1', currency, 'general_ledger_accounts',
            {'account_category': 'land_buildings_hk'},
            amount_field='balance', amount_field_display='GL Balance'),
        '21.2': CellAggregationMetadata('21.2', currency, 'general_ledger_accounts',
            {'account_category': 'land_buildings_outside_hk'},
            amount_field='balance', amount_field_display='GL Balance'),
        
        # ============================================================================
        # Additional Loan Items (15.5, 15.6)
        # ============================================================================
        '15.5': CellAggregationMetadata('15.5', currency, 'loan_accounts',
            {'loan_purpose': 'others_use_in_hk'},
            amount_field='principal_outstanding', amount_field_display='Principal Outstanding'),
        '15.6': CellAggregationMetadata('15.6', currency, 'loan_accounts',
            {'loan_purpose': 'others_use_outside_hk'},
            amount_field='principal_outstanding', amount_field_display='Principal Outstanding'),
        
        # ============================================================================
        # Additional Due to Banks (8.3a-d, 8.4a-d)
        # ============================================================================
        '8.3a': CellAggregationMetadata('8.3a', currency, 'due_to_banks',
            {'counterparty_category': 'overseas_office', 'is_callable_on_demand': True},
            amount_field='amount', amount_field_display='Principal Amount'),
        '8.3b': CellAggregationMetadata('8.3b', currency, 'due_to_banks',
            {'counterparty_category': 'overseas_office', 'maturity_bucket': 'up_to_1_month'},
            amount_field='amount', amount_field_display='Principal Amount'),
        '8.3c': CellAggregationMetadata('8.3c', currency, 'due_to_banks',
            {'counterparty_category': 'overseas_office', 'maturity_bucket': '1_to_3_months'},
            amount_field='amount', amount_field_display='Principal Amount'),
        '8.3d': CellAggregationMetadata('8.3d', currency, 'due_to_banks',
            {'counterparty_category': 'overseas_office', 'maturity_bucket': 'over_3_months'},
            amount_field='amount', amount_field_display='Principal Amount'),
        '8.4a': CellAggregationMetadata('8.4a', currency, 'due_to_banks',
            {'counterparty_category': 'other_bank_outside_hk', 'is_callable_on_demand': True},
            amount_field='amount', amount_field_display='Principal Amount'),
        '8.4b': CellAggregationMetadata('8.4b', currency, 'due_to_banks',
            {'counterparty_category': 'other_bank_outside_hk', 'maturity_bucket': 'up_to_1_month'},
            amount_field='amount', amount_field_display='Principal Amount'),
        '8.4c': CellAggregationMetadata('8.4c', currency, 'due_to_banks',
            {'counterparty_category': 'other_bank_outside_hk', 'maturity_bucket': '1_to_3_months'},
            amount_field='amount', amount_field_display='Principal Amount'),
        '8.4d': CellAggregationMetadata('8.4d', currency, 'due_to_banks',
            {'counterparty_category': 'other_bank_outside_hk', 'maturity_bucket': 'over_3_months'},
            amount_field='amount', amount_field_display='Principal Amount'),
        
        # ============================================================================
        # Additional Due from Banks (17.2a-d, 17.3a-d, 17.4a-d)
        # ============================================================================
        '17.2a': CellAggregationMetadata('17.2a', currency, 'due_from_banks',
            {'counterparty_category': 'other_ai_hk', 'is_callable_on_demand': True},
            amount_field='amount', amount_field_display='Principal Amount'),
        '17.2b': CellAggregationMetadata('17.2b', currency, 'due_from_banks',
            {'counterparty_category': 'other_ai_hk', 'maturity_bucket': 'up_to_1_month'},
            amount_field='amount', amount_field_display='Principal Amount'),
        '17.2c': CellAggregationMetadata('17.2c', currency, 'due_from_banks',
            {'counterparty_category': 'other_ai_hk', 'maturity_bucket': '1_to_3_months'},
            amount_field='amount', amount_field_display='Principal Amount'),
        '17.2d': CellAggregationMetadata('17.2d', currency, 'due_from_banks',
            {'counterparty_category': 'other_ai_hk', 'maturity_bucket': 'over_3_months'},
            amount_field='amount', amount_field_display='Principal Amount'),
        '17.3a': CellAggregationMetadata('17.3a', currency, 'due_from_banks',
            {'counterparty_category': 'overseas_office', 'is_callable_on_demand': True},
            amount_field='amount', amount_field_display='Principal Amount'),
        '17.3b': CellAggregationMetadata('17.3b', currency, 'due_from_banks',
            {'counterparty_category': 'overseas_office', 'maturity_bucket': 'up_to_1_month'},
            amount_field='amount', amount_field_display='Principal Amount'),
        '17.3c': CellAggregationMetadata('17.3c', currency, 'due_from_banks',
            {'counterparty_category': 'overseas_office', 'maturity_bucket': '1_to_3_months'},
            amount_field='amount', amount_field_display='Principal Amount'),
        '17.3d': CellAggregationMetadata('17.3d', currency, 'due_from_banks',
            {'counterparty_category': 'overseas_office', 'maturity_bucket': 'over_3_months'},
            amount_field='amount', amount_field_display='Principal Amount'),
        '17.4a': CellAggregationMetadata('17.4a', currency, 'due_from_banks',
            {'counterparty_category': 'other_bank_outside_hk', 'is_callable_on_demand': True},
            amount_field='amount', amount_field_display='Principal Amount'),
        '17.4b': CellAggregationMetadata('17.4b', currency, 'due_from_banks',
            {'counterparty_category': 'other_bank_outside_hk', 'maturity_bucket': 'up_to_1_month'},
            amount_field='amount', amount_field_display='Principal Amount'),
        '17.4c': CellAggregationMetadata('17.4c', currency, 'due_from_banks',
            {'counterparty_category': 'other_bank_outside_hk', 'maturity_bucket': '1_to_3_months'},
            amount_field='amount', amount_field_display='Principal Amount'),
        '17.4d': CellAggregationMetadata('17.4d', currency, 'due_from_banks',
            {'counterparty_category': 'other_bank_outside_hk', 'maturity_bucket': 'over_3_months'},
            amount_field='amount', amount_field_display='Principal Amount'),
    }
    
    return metadata_map.get(item_code)


class CalculatedCellMetadata:
    """Metadata for calculated (sum of other cells) items."""
    
    def __init__(self, item_code, formula, components):
        self.item_code = item_code
        self.formula = formula
        self.components = components
        self.is_calculated = True
    
    def to_dict(self):
        return {
            'item_code': self.item_code,
            'is_calculated': True,
            'formula': self.formula,
            'components': self.components,
            'sql': f"-- Calculated value: {self.formula}",
            'natural_language': f"This is a calculated total/subtotal: {self.formula}",
            'source_table': 'CALCULATED',
            'amount_field': 'N/A (Sum of component items)',
            'amount_field_display': 'Sum of component items'
        }
    
    def generate_sql(self):
        return f"-- Calculated: {self.formula}\n-- Components: {', '.join(self.components)}"
    
    def generate_natural_language(self):
        return f"Calculated value: {self.formula}"


def get_part_x_metadata(item_code, sub_item, residency, currency):
    """Get metadata for Part X (Residency Breakdown) items."""
    
    # Map item codes to source tables and filters
    # Format: (table, filters, amount_display, needs_counterparty_join)
    part_x_map = {
        '6.1': ('deposit_accounts', {'account_type': 'demand'}, 'Principal Balance', True),
        '6.2': ('deposit_accounts', {'account_type': 'savings'}, 'Principal Balance', True),
        '6.3': ('deposit_accounts', {'account_type': ['time', 'call', 'notice']}, 'Principal Balance', True),
        '7.3': ('repo_transactions', {'transaction_type': 'repo'}, 'Principal Amount', False),
        '9.1': ('negotiable_instruments', {'instrument_type': 'ncd', 'holding_status': 'issued_by_ai'}, 'Face Value', False),
        '15.7': ('loan_accounts', {}, 'Principal Outstanding', True),
        '16.3': ('repo_transactions', {'transaction_type': 'reverse_repo'}, 'Principal Amount', False),
        '19.2b': ('negotiable_instruments', {'instrument_type': ['acceptance', 'bill']}, 'Face Value', False),
        '20.3': ('general_ledger_accounts', {'account_category': 'investments'}, 'Balance', False),
    }
    
    if item_code not in part_x_map:
        return None
    
    table, filters, amount_display, needs_join = part_x_map[item_code]
    
    # Add residency filter on counterparty table
    filters = filters.copy()
    
    join_conditions = []
    if needs_join:
        join_conditions = [('counterparties', f'{table}.counterparty_id = counterparties.id')]
        # Map template residency format to database format (singular)
        residency_map = {
            'hk_residents': 'hk_resident',
            'non_hk_residents': 'non_hk_resident'
        }
        filters['counterparties.residency_status'] = residency_map.get(residency, residency)
    
    # Add sub-item filter for 19.2b
    if item_code == '19.2b' and sub_item:
        # sub_item '1' = export finance, '2' = others
        # This would need to be mapped to a purpose field
        pass
    
    return CellAggregationMetadata(
        item_code=f'X.{item_code}.{residency}',
        currency=currency,
        source_table=table,
        filters=filters,
        amount_field='hkd_equivalent',
        amount_field_display=f'{amount_display} (filtered by {residency})',
        join_conditions=join_conditions
    )


def get_part9_metadata(category, country, currency):
    """Get metadata for Part IX (Country Breakdown) items."""
    
    # If currency is 'total', this is a calculated field (sum of HKD + USD + Other)
    if currency == 'total':
        return CalculatedCellMetadata(
            item_code=f'IX.{category}.{country}',
            formula='HK$ + US$ + Other Currencies',
            components=[f'IX.{category}.{country}.hkd', f'IX.{category}.{country}.usd', f'IX.{category}.{country}.other']
        )
    
    # Map category to source table, filters, amount display, and whether JOIN is needed
    # counterparty_type is on the Counterparty model, not on the account tables
    category_map = {
        'liabilities_to_banks': ('due_to_banks', {'counterparties.counterparty_type': 'bank'}, 'Amount', True),
        'liabilities_to_non_banks': ('due_to_banks', {'counterparties.counterparty_type': 'non_bank'}, 'Amount', True),
        'claims_on_banks': ('due_from_banks', {'counterparties.counterparty_type': 'bank'}, 'Amount', True),
        'claims_on_non_banks': ('loan_accounts', {'counterparties.counterparty_type': 'non_bank'}, 'Principal Outstanding', True),
    }
    
    if category not in category_map:
        return None
    
    table, filters, amount_display, needs_join = category_map[category]
    filters = filters.copy()
    filters['counterparties.country_code'] = country.upper() if country != 'all_other' else 'OTH'
    
    join_conditions = []
    if needs_join:
        join_conditions = [('counterparties', f'{table}.counterparty_id = counterparties.id')]
    
    return CellAggregationMetadata(
        item_code=f'IX.{category}.{country}',
        currency=currency,
        source_table=table,
        filters=filters,
        amount_field='hkd_equivalent',
        amount_field_display=f'{amount_display} (filtered by country: {country})',
        join_conditions=join_conditions
    )


def get_source_records(report_id, item_code, currency='total'):
    """
    Get the actual source records that contributed to a report cell.
    
    Returns a tuple of (metadata, records, column_info)
    """
    metadata = get_aggregation_metadata(item_code, currency)
    
    if not metadata:
        return None, [], []
    
    # If it's a calculated cell, return the metadata without source records
    if isinstance(metadata, CalculatedCellMetadata):
        return metadata, [], []
    
    # Map table names to models
    table_models = {
        'deposit_accounts': DepositAccount,
        'loan_accounts': LoanAccount,
        'due_from_banks': DueFromBank,
        'due_to_banks': DueToBank,
        'negotiable_instruments': NegotiableInstrument,
        'repo_transactions': RepoTransaction,
        'general_ledger_accounts': GeneralLedgerAccount,
    }
    
    model = table_models.get(metadata.source_table)
    if not model:
        return metadata, [], []
    
    from app.source_models import Counterparty
    
    # Build query with optional joins
    if metadata.join_conditions:
        # Need to join with counterparties for residency filtering
        query = model.query.join(Counterparty, model.counterparty_id == Counterparty.id)
        query = query.filter(model.report_id == report_id)
        
        for column, value in metadata.filters.items():
            # Handle table-prefixed columns (e.g., 'counterparties.residency_status')
            if '.' in column:
                table_name, col_name = column.split('.')
                if table_name == 'counterparties':
                    if isinstance(value, list):
                        query = query.filter(getattr(Counterparty, col_name).in_(value))
                    else:
                        query = query.filter(getattr(Counterparty, col_name) == value)
            else:
                if isinstance(value, list):
                    query = query.filter(getattr(model, column).in_(value))
                else:
                    query = query.filter(getattr(model, column) == value)
    else:
        # Simple query without joins
        query = model.query.filter_by(report_id=report_id)
        
        for column, value in metadata.filters.items():
            if isinstance(value, list):
                query = query.filter(getattr(model, column).in_(value))
            else:
                query = query.filter(getattr(model, column) == value)
    
    # Currency filter
    if currency == 'hkd':
        query = query.filter(model.currency == 'HKD')
    elif currency == 'usd':
        query = query.filter(model.currency == 'USD')
    elif currency == 'other':
        query = query.filter(~model.currency.in_(['HKD', 'USD']))
    
    records = query.all()
    metadata.record_count = len(records)
    
    # Get column info for display
    column_info = get_column_info(model, metadata.amount_field)
    
    return metadata, records, column_info


def get_column_info(model, amount_field='hkd_equivalent'):
    """Get display information for model columns with the specific amount field highlighted."""
    
    # Get the display name for the amount field
    field_display_names = {
        'principal_balance': 'Principal Balance',
        'principal_outstanding': 'Principal Outstanding',
        'amount': 'Principal Amount',
        'book_value': 'Book Value',
        'face_value': 'Face Value',
        'balance': 'GL Balance',
        'hkd_equivalent': 'HKD Equivalent',
    }
    
    amount_display = field_display_names.get(amount_field, amount_field)
    
    column_info_map = {
        'DepositAccount': [
            ('account_number', 'Account Number'),
            ('counterparty.counterparty_name', 'Customer'),
            ('account_type', 'Account Type'),
            ('currency', 'Currency'),
            (amount_field, f'{amount_display} ⭐'),
            ('hkd_equivalent', 'HKD Equivalent'),
            ('maturity_bucket', 'Maturity'),
            ('is_interest_bearing', 'Interest Bearing'),
        ],
        'LoanAccount': [
            ('loan_reference', 'Loan Reference'),
            ('counterparty.counterparty_name', 'Customer'),
            ('facility_type', 'Facility Type'),
            ('loan_purpose', 'Loan Purpose'),
            ('currency', 'Currency'),
            (amount_field, f'{amount_display} ⭐'),
            ('hkd_equivalent', 'HKD Equivalent'),
            ('maturity_bucket', 'Maturity'),
        ],
        'DueFromBank': [
            ('placement_reference', 'Placement Ref'),
            ('counterparty.counterparty_name', 'Bank'),
            ('counterparty_category', 'Category'),
            ('currency', 'Currency'),
            (amount_field, f'{amount_display} ⭐'),
            ('hkd_equivalent', 'HKD Equivalent'),
            ('maturity_bucket', 'Maturity'),
        ],
        'DueToBank': [
            ('borrowing_reference', 'Borrowing Ref'),
            ('counterparty.counterparty_name', 'Bank'),
            ('counterparty_category', 'Category'),
            ('currency', 'Currency'),
            (amount_field, f'{amount_display} ⭐'),
            ('hkd_equivalent', 'HKD Equivalent'),
            ('maturity_bucket', 'Maturity'),
        ],
        'NegotiableInstrument': [
            ('instrument_code', 'Instrument Code'),
            ('instrument_type', 'Type'),
            ('holding_status', 'Held/Issued'),
            ('issuer_type', 'Issuer Type'),
            ('currency', 'Currency'),
            ('face_value', 'Face Value'),
            (amount_field, f'{amount_display} ⭐'),
            ('hkd_equivalent', 'HKD Equivalent'),
        ],
        'RepoTransaction': [
            ('transaction_reference', 'Transaction Ref'),
            ('transaction_type', 'Type'),
            ('counterparty.counterparty_name', 'Counterparty'),
            ('currency', 'Currency'),
            (amount_field, f'{amount_display} ⭐'),
            ('hkd_equivalent', 'HKD Equivalent'),
        ],
        'GeneralLedgerAccount': [
            ('gl_account_code', 'GL Code'),
            ('gl_account_name', 'Account Name'),
            ('account_category', 'Category'),
            ('currency', 'Currency'),
            (amount_field, f'{amount_display} ⭐'),
            ('hkd_equivalent', 'HKD Equivalent'),
        ],
    }
    
    return column_info_map.get(model.__name__, [])
