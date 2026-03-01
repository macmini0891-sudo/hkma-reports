"""
MA(BS)1 Return Structure Definitions.
Based on HKMA Return of Assets and Liabilities Form MA(BS)1 (Rev.06/2021)
"""

# Parts I & II: Main Assets and Liabilities Items
MAIN_ITEMS = {
    'liabilities': [
        # Item 1: Capital and reserves
        {'code': '1.1', 'name': 'Paid up capital', 'has_maturity': False},
        {'code': '1.2', 'name': 'Reserves', 'has_maturity': False},
        {'code': '1.3', 'name': 'Current profit/loss', 'has_maturity': False},
        {'code': '1.4', 'name': 'Total', 'has_maturity': False, 'is_total': True},
        
        # Item 2: Qualifying capital instruments
        {'code': '2', 'name': 'Qualifying capital instruments', 'has_maturity': False},
        
        # Item 3: Other capital-type instruments
        {'code': '3', 'name': 'Other capital-type instruments', 'has_maturity': False},
        
        # Item 4: Notes in circulation
        {'code': '4', 'name': 'Notes in circulation', 'has_maturity': False},
        
        # Item 5: Due to Exchange Fund
        {'code': '5a', 'name': 'Due to Exchange Fund - Repayable or callable within 1 month', 'has_maturity': True},
        {'code': '5b', 'name': 'Due to Exchange Fund - Between 1 and 3 months', 'has_maturity': True},
        {'code': '5c', 'name': 'Due to Exchange Fund - Later than 3 months', 'has_maturity': True},
        {'code': '5d', 'name': 'Due to Exchange Fund - Total', 'has_maturity': True, 'is_total': True},
        
        # Item 6: Deposits from customers
        {'code': '6.1a', 'name': 'Demand deposits and current accounts - Interest bearing', 'has_maturity': False},
        {'code': '6.1b', 'name': 'Demand deposits and current accounts - Non-interest bearing', 'has_maturity': False},
        {'code': '6.1c', 'name': 'Demand deposits and current accounts - Total', 'has_maturity': False, 'is_total': True},
        {'code': '6.2', 'name': 'Savings deposits', 'has_maturity': False},
        {'code': '6.3a', 'name': 'Time, call and notice deposits - Repayable or callable within 7 days', 'has_maturity': True},
        {'code': '6.3b', 'name': 'Time, call and notice deposits - Between 8 days and 1 month', 'has_maturity': True},
        {'code': '6.3c', 'name': 'Time, call and notice deposits - Between 1 and 3 months', 'has_maturity': True},
        {'code': '6.3d', 'name': 'Time, call and notice deposits - Later than 3 months', 'has_maturity': True},
        {'code': '6.3e', 'name': 'Time, call and notice deposits - Total', 'has_maturity': True, 'is_total': True},
        {'code': '6.4', 'name': 'Total deposits from customers', 'has_maturity': False, 'is_total': True},
        
        # Item 7: Amount payable under repos
        {'code': '7.1', 'name': 'Amount payable under repos - Authorized institutions in Hong Kong', 'has_maturity': False},
        {'code': '7.2', 'name': 'Amount payable under repos - Banks outside Hong Kong', 'has_maturity': False},
        {'code': '7.3', 'name': 'Amount payable under repos - Non-bank customers (including the Exchange Fund)', 'has_maturity': False},
        {'code': '7.4', 'name': 'Amount payable under repos - Total', 'has_maturity': False, 'is_total': True},
        
        # Item 8: Due to banks
        {'code': '8.1a', 'name': 'Due to banks (Connected AIs in HK) - Payable on demand and money at call', 'has_maturity': True},
        {'code': '8.1b', 'name': 'Due to banks (Connected AIs in HK) - Repayable or callable within 1 month', 'has_maturity': True},
        {'code': '8.1c', 'name': 'Due to banks (Connected AIs in HK) - Between 1 and 3 months', 'has_maturity': True},
        {'code': '8.1d', 'name': 'Due to banks (Connected AIs in HK) - Later than 3 months', 'has_maturity': True},
        {'code': '8.1e', 'name': 'Due to banks (Connected AIs in HK) - Total', 'has_maturity': True, 'is_total': True},
        {'code': '8.2a', 'name': 'Due to banks (Other AIs in HK) - Payable on demand and money at call', 'has_maturity': True},
        {'code': '8.2b', 'name': 'Due to banks (Other AIs in HK) - Repayable or callable within 1 month', 'has_maturity': True},
        {'code': '8.2c', 'name': 'Due to banks (Other AIs in HK) - Between 1 and 3 months', 'has_maturity': True},
        {'code': '8.2d', 'name': 'Due to banks (Other AIs in HK) - Later than 3 months', 'has_maturity': True},
        {'code': '8.2e', 'name': 'Due to banks (Other AIs in HK) - Total', 'has_maturity': True, 'is_total': True},
        {'code': '8.3a', 'name': 'Due to banks (Overseas offices) - Payable on demand and money at call', 'has_maturity': True},
        {'code': '8.3b', 'name': 'Due to banks (Overseas offices) - Repayable or callable within 1 month', 'has_maturity': True},
        {'code': '8.3c', 'name': 'Due to banks (Overseas offices) - Between 1 and 3 months', 'has_maturity': True},
        {'code': '8.3d', 'name': 'Due to banks (Overseas offices) - Later than 3 months', 'has_maturity': True},
        {'code': '8.3e', 'name': 'Due to banks (Overseas offices) - Total', 'has_maturity': True, 'is_total': True},
        {'code': '8.4a', 'name': 'Due to banks (Other banks outside HK) - Payable on demand and money at call', 'has_maturity': True},
        {'code': '8.4b', 'name': 'Due to banks (Other banks outside HK) - Repayable or callable within 1 month', 'has_maturity': True},
        {'code': '8.4c', 'name': 'Due to banks (Other banks outside HK) - Between 1 and 3 months', 'has_maturity': True},
        {'code': '8.4d', 'name': 'Due to banks (Other banks outside HK) - Later than 3 months', 'has_maturity': True},
        {'code': '8.4e', 'name': 'Due to banks (Other banks outside HK) - Total', 'has_maturity': True, 'is_total': True},
        {'code': '8.5', 'name': 'Total balances due to banks', 'has_maturity': False, 'is_total': True},
        
        # Item 9: Negotiable debt instruments issued
        {'code': '9.1a', 'name': 'NCDs - Due within 1 month', 'has_maturity': True},
        {'code': '9.1b', 'name': 'NCDs - Between 1 and 3 months', 'has_maturity': True},
        {'code': '9.1c', 'name': 'NCDs - Between 3 months and 1 year', 'has_maturity': True},
        {'code': '9.1d', 'name': 'NCDs - Later than 1 year', 'has_maturity': True},
        {'code': '9.1e', 'name': 'NCDs - Total liabilities on NCDs', 'has_maturity': True, 'is_total': True},
        {'code': '9.2a', 'name': 'Other negotiable debt instruments - Due within 1 month', 'has_maturity': True},
        {'code': '9.2b', 'name': 'Other negotiable debt instruments - Between 1 and 3 months', 'has_maturity': True},
        {'code': '9.2c', 'name': 'Other negotiable debt instruments - Later than 3 months', 'has_maturity': True},
        {'code': '9.2d', 'name': 'Other negotiable debt instruments - Total', 'has_maturity': True, 'is_total': True},
        {'code': '9.3', 'name': 'Total negotiable debt instruments issued', 'has_maturity': False, 'is_total': True},
        
        # Item 10: Other liabilities
        {'code': '10.1', 'name': 'Other liabilities - Accrued interest payable', 'has_maturity': False},
        {'code': '10.2', 'name': 'Other liabilities - Suspense items', 'has_maturity': False},
        {'code': '10.3', 'name': 'Other liabilities - Others', 'has_maturity': False},
        {'code': '10.4', 'name': 'Other liabilities - Total', 'has_maturity': False, 'is_total': True},
        
        # Item 11: Total liabilities
        {'code': '11', 'name': 'TOTAL LIABILITIES', 'has_maturity': False, 'is_total': True, 'is_grand_total': True},
    ],
    
    'assets': [
        # Item 12: Cash
        {'code': '12', 'name': 'Cash', 'has_maturity': False},
        
        # Item 13: Government certificate of indebtedness
        {'code': '13', 'name': 'Government certificate of indebtedness for notes issued', 'has_maturity': False},
        
        # Item 14: Due from Exchange Fund
        {'code': '14a', 'name': 'Due from Exchange Fund - Repayable or callable within 1 month', 'has_maturity': True},
        {'code': '14b', 'name': 'Due from Exchange Fund - Between 1 and 3 months', 'has_maturity': True},
        {'code': '14c', 'name': 'Due from Exchange Fund - Later than 3 months', 'has_maturity': True},
        {'code': '14d', 'name': 'Due from Exchange Fund - Total', 'has_maturity': True, 'is_total': True},
        
        # Item 15: Loans and advances to customers
        {'code': '15.1', 'name': 'Loans to finance imports to Hong Kong, and exports and re-exports from Hong Kong', 'has_maturity': False},
        {'code': '15.2', 'name': 'Loans to finance merchandising trade (trade transactions not touching Hong Kong)', 'has_maturity': False},
        {'code': '15.3', 'name': 'Other loans for use in Hong Kong', 'has_maturity': False},
        {'code': '15.4', 'name': 'Other loans for use outside Hong Kong', 'has_maturity': False},
        {'code': '15.5', 'name': 'Other loans where the place of use is not known, and where the customer is in Hong Kong', 'has_maturity': False},
        {'code': '15.6', 'name': 'Other loans where the place of use is not known, and where the customer is outside Hong Kong', 'has_maturity': False},
        {'code': '15.7a', 'name': 'Total loans and advances - Overdrafts', 'has_maturity': True},
        {'code': '15.7b', 'name': 'Total loans and advances - Other loans repayable on demand', 'has_maturity': True},
        {'code': '15.7c', 'name': 'Total loans and advances - Other loans due within 1 month', 'has_maturity': True},
        {'code': '15.7d', 'name': 'Total loans and advances - Between 1 and 3 months', 'has_maturity': True},
        {'code': '15.7e', 'name': 'Total loans and advances - Between 3 months and 1 year', 'has_maturity': True},
        {'code': '15.7f', 'name': 'Total loans and advances - Later than 1 year', 'has_maturity': True},
        {'code': '15.7g', 'name': 'Total loans and advances to customers', 'has_maturity': True, 'is_total': True},
        
        # Item 16: Amount receivable under reverse repos
        {'code': '16.1', 'name': 'Amount receivable under reverse repos - Authorized institutions in Hong Kong', 'has_maturity': False},
        {'code': '16.2', 'name': 'Amount receivable under reverse repos - Banks outside Hong Kong', 'has_maturity': False},
        {'code': '16.3', 'name': 'Amount receivable under reverse repos - Non-bank customers (including the Exchange Fund)', 'has_maturity': False},
        {'code': '16.4', 'name': 'Amount receivable under reverse repos - Total', 'has_maturity': False, 'is_total': True},
        
        # Item 17: Due from banks
        {'code': '17.1a', 'name': 'Due from banks (Connected AIs in HK) - Payable on demand and money at call', 'has_maturity': True},
        {'code': '17.1b', 'name': 'Due from banks (Connected AIs in HK) - Repayable or callable within 1 month', 'has_maturity': True},
        {'code': '17.1c', 'name': 'Due from banks (Connected AIs in HK) - Between 1 and 3 months', 'has_maturity': True},
        {'code': '17.1d', 'name': 'Due from banks (Connected AIs in HK) - Later than 3 months', 'has_maturity': True},
        {'code': '17.1e', 'name': 'Due from banks (Connected AIs in HK) - Total', 'has_maturity': True, 'is_total': True},
        {'code': '17.2a', 'name': 'Due from banks (Other AIs in HK) - Payable on demand and money at call', 'has_maturity': True},
        {'code': '17.2b', 'name': 'Due from banks (Other AIs in HK) - Repayable or callable within 1 month', 'has_maturity': True},
        {'code': '17.2c', 'name': 'Due from banks (Other AIs in HK) - Between 1 and 3 months', 'has_maturity': True},
        {'code': '17.2d', 'name': 'Due from banks (Other AIs in HK) - Later than 3 months', 'has_maturity': True},
        {'code': '17.2e', 'name': 'Due from banks (Other AIs in HK) - Total', 'has_maturity': True, 'is_total': True},
        {'code': '17.3a', 'name': 'Due from banks (Overseas offices) - Payable on demand and money at call', 'has_maturity': True},
        {'code': '17.3b', 'name': 'Due from banks (Overseas offices) - Repayable or callable within 1 month', 'has_maturity': True},
        {'code': '17.3c', 'name': 'Due from banks (Overseas offices) - Between 1 and 3 months', 'has_maturity': True},
        {'code': '17.3d', 'name': 'Due from banks (Overseas offices) - Later than 3 months', 'has_maturity': True},
        {'code': '17.3e', 'name': 'Due from banks (Overseas offices) - Total', 'has_maturity': True, 'is_total': True},
        {'code': '17.4a', 'name': 'Due from banks (Other banks outside HK) - Payable on demand and money at call', 'has_maturity': True},
        {'code': '17.4b', 'name': 'Due from banks (Other banks outside HK) - Repayable or callable within 1 month', 'has_maturity': True},
        {'code': '17.4c', 'name': 'Due from banks (Other banks outside HK) - Between 1 and 3 months', 'has_maturity': True},
        {'code': '17.4d', 'name': 'Due from banks (Other banks outside HK) - Later than 3 months', 'has_maturity': True},
        {'code': '17.4e', 'name': 'Due from banks (Other banks outside HK) - Total', 'has_maturity': True, 'is_total': True},
        {'code': '17.5', 'name': 'Total balances due from banks', 'has_maturity': False, 'is_total': True},
        
        # Item 18: NCDs held
        {'code': '18.1', 'name': 'NCDs held - Issued by licensed banks in Hong Kong', 'has_maturity': False},
        {'code': '18.2', 'name': 'NCDs held - Issued by restricted licence banks in Hong Kong', 'has_maturity': False},
        {'code': '18.3', 'name': 'NCDs held - Issued by deposit-taking companies in Hong Kong', 'has_maturity': False},
        {'code': '18.4a', 'name': 'NCDs held (AIs in HK) - Due within 1 month', 'has_maturity': True},
        {'code': '18.4b', 'name': 'NCDs held (AIs in HK) - Between 1 and 3 months', 'has_maturity': True},
        {'code': '18.4c', 'name': 'NCDs held (AIs in HK) - Between 3 months and 1 year', 'has_maturity': True},
        {'code': '18.4d', 'name': 'NCDs held (AIs in HK) - Later than 1 year', 'has_maturity': True},
        {'code': '18.4e', 'name': 'NCDs held (AIs in HK) - Total', 'has_maturity': True, 'is_total': True},
        {'code': '18.5a', 'name': 'NCDs held (Banks outside HK) - Due within 1 month', 'has_maturity': True},
        {'code': '18.5b', 'name': 'NCDs held (Banks outside HK) - Between 1 and 3 months', 'has_maturity': True},
        {'code': '18.5c', 'name': 'NCDs held (Banks outside HK) - Between 3 months and 1 year', 'has_maturity': True},
        {'code': '18.5d', 'name': 'NCDs held (Banks outside HK) - Later than 1 year', 'has_maturity': True},
        {'code': '18.5e', 'name': 'NCDs held (Banks outside HK) - Total', 'has_maturity': True, 'is_total': True},
        {'code': '18.6', 'name': 'Total NCDs held', 'has_maturity': False, 'is_total': True},
        
        # Item 19: All negotiable debt instruments held, other than NCDs
        {'code': '19.1a', 'name': 'Floating rate notes held - Issued by authorized institutions in Hong Kong', 'has_maturity': False},
        {'code': '19.1b', 'name': 'Floating rate notes held - Issued by other non-bank institutions in Hong Kong', 'has_maturity': False},
        {'code': '19.1c', 'name': 'Floating rate notes held - Issued by banks outside Hong Kong', 'has_maturity': False},
        {'code': '19.1d', 'name': 'Floating rate notes held - Issued by non-bank institutions outside Hong Kong', 'has_maturity': False},
        {'code': '19.1e', 'name': 'Floating rate notes held - Total', 'has_maturity': False, 'is_total': True},
        {'code': '19.2a1', 'name': 'Acceptance and bills held (By banks) - To finance exports from Hong Kong', 'has_maturity': False},
        {'code': '19.2a2', 'name': 'Acceptance and bills held (By banks) - Others', 'has_maturity': False},
        {'code': '19.2b1', 'name': 'Acceptance and bills held (By non-banks) - To finance exports from Hong Kong', 'has_maturity': False},
        {'code': '19.2b2', 'name': 'Acceptance and bills held (By non-banks) - Others', 'has_maturity': False},
        {'code': '19.2c', 'name': 'Acceptance and bills of exchange held - Total', 'has_maturity': False, 'is_total': True},
        {'code': '19.3a', 'name': 'Commercial paper held - Issued in Hong Kong', 'has_maturity': False},
        {'code': '19.3b', 'name': 'Commercial paper held - Issued outside Hong Kong', 'has_maturity': False},
        {'code': '19.3c', 'name': 'Commercial paper held - Total', 'has_maturity': False, 'is_total': True},
        {'code': '19.4a', 'name': 'Government bills, notes and bonds - Issued in Hong Kong', 'has_maturity': False},
        {'code': '19.4b', 'name': 'Government bills, notes and bonds - Issued outside Hong Kong', 'has_maturity': False},
        {'code': '19.4c', 'name': 'Government bills, notes and bonds - Total', 'has_maturity': False, 'is_total': True},
        {'code': '19.5a', 'name': 'Other debt instruments held - Issued in Hong Kong', 'has_maturity': False},
        {'code': '19.5b', 'name': 'Other debt instruments held - Issued outside Hong Kong', 'has_maturity': False},
        {'code': '19.5c', 'name': 'Other debt instruments held - Total', 'has_maturity': False, 'is_total': True},
        {'code': '19.6a', 'name': 'All negotiable debt instruments held (other than NCDs) - Due within 1 month', 'has_maturity': True},
        {'code': '19.6b', 'name': 'All negotiable debt instruments held (other than NCDs) - Between 1 and 3 months', 'has_maturity': True},
        {'code': '19.6c', 'name': 'All negotiable debt instruments held (other than NCDs) - Later than 3 months', 'has_maturity': True},
        {'code': '19.6d', 'name': 'All negotiable debt instruments held (other than NCDs) - Total', 'has_maturity': True, 'is_total': True},
        
        # Item 20: Investments
        {'code': '20.1a', 'name': 'Investments in shareholdings - Listed', 'has_maturity': False},
        {'code': '20.1b', 'name': 'Investments in shareholdings - Unlisted', 'has_maturity': False},
        {'code': '20.1c', 'name': 'Investments in shareholdings - Total', 'has_maturity': False, 'is_total': True},
        {'code': '20.2', 'name': 'Other investments', 'has_maturity': False},
        {'code': '20.3', 'name': 'Total investments', 'has_maturity': False, 'is_total': True},
        
        # Item 21: Interests in land and buildings
        {'code': '21.1', 'name': 'Interests in land and buildings - Bank premises', 'has_maturity': False},
        {'code': '21.2', 'name': 'Interests in land and buildings - Other interests in land and buildings', 'has_maturity': False},
        {'code': '21.3', 'name': 'Interests in land and buildings - Total', 'has_maturity': False, 'is_total': True},
        
        # Item 22: Other assets
        {'code': '22.1', 'name': 'Other assets - Accrued interest receivable', 'has_maturity': False},
        {'code': '22.2', 'name': 'Other assets - Fixed assets', 'has_maturity': False},
        {'code': '22.3', 'name': 'Other assets - Suspense items', 'has_maturity': False},
        {'code': '22.4', 'name': 'Other assets - Others', 'has_maturity': False},
        {'code': '22.5', 'name': 'Other assets - Total', 'has_maturity': False, 'is_total': True},
        
        # Item 23: Total assets
        {'code': '23', 'name': 'TOTAL ASSETS', 'has_maturity': False, 'is_total': True, 'is_grand_total': True},
        
        # Item 24: Less: Provisions
        {'code': '24', 'name': 'Less: Provisions', 'has_maturity': False},
        
        # Item 25: Total assets less provisions
        {'code': '25', 'name': 'TOTAL ASSETS LESS PROVISIONS', 'has_maturity': False, 'is_total': True, 'is_grand_total': True},
    ]
}


# Part IX: Country Breakdown Structure
PART_IX_COUNTRIES = [
    ('mainland_china', 'Mainland China'),
    ('japan', 'Japan'),
    ('united_states', 'United States'),
    ('united_kingdom', 'United Kingdom'),
    ('all_other', 'All other countries/jurisdictions'),
]

PART_IX_CATEGORIES = [
    ('liabilities_to_banks', 'Liabilities to banks outside Hong Kong'),
    ('liabilities_to_non_banks', 'Liabilities to non-bank customers outside Hong Kong'),
    ('claims_on_banks', 'Claims on banks outside Hong Kong'),
    ('claims_on_non_banks', 'Claims on non-bank customers outside Hong Kong'),
]


# Part X: Residency Breakdown Structure
PART_X_ITEMS = [
    {'code': '6.1', 'name': 'Demand deposits and current accounts', 'has_sub_items': False},
    {'code': '6.2', 'name': 'Savings deposits', 'has_sub_items': False},
    {'code': '6.3', 'name': 'Time, call and notice deposits', 'has_sub_items': False},
    {'code': '7.3', 'name': 'Amount payable under repos - non-bank customers (including the Exchange Fund)', 'has_sub_items': False},
    {'code': '9.1', 'name': 'NCDs issued and outstanding', 'has_sub_items': False},
    {'code': '15.7', 'name': 'Total loans and advances to customers', 'has_sub_items': False},
    {'code': '16.3', 'name': 'Amount receivable under reverse repos - non-bank customers (including the Exchange Fund)', 'has_sub_items': False},
    {'code': '19.2b', 'name': 'Acceptance and bills of exchange held - accepted or payable by non-banks', 'has_sub_items': True, 
     'sub_items': [
         {'code': '1', 'name': 'To finance exports from Hong Kong'},
         {'code': '2', 'name': 'Others'},
     ]},
    {'code': '20.3', 'name': 'Total investments', 'has_sub_items': False},
]

RESIDENCY_TYPES = [
    ('hk_residents', 'Hong Kong residents'),
    ('non_hk_residents', 'non-Hong Kong residents'),
]


# Helper function to get all main items for report initialization
def get_all_main_items():
    """Get all main items as a flat list."""
    items = []
    for section, section_items in MAIN_ITEMS.items():
        for item in section_items:
            item['section'] = section
            items.append(item)
    return items


# Parts III - VIII: Memorandum Items Structure
MEMORANDUM_ITEMS = {
    'III': {
        'title': 'III. Foreign currency swap and HK$ customer deposits',
        'subtitle': '(those simultaneously being reported in liability item 6, except items (a) 2 and (b) below)',
        'items': [
            {'code': 'III.a.1', 'name': 'Foreign currency swap deposits from customers - Booked locally'},
            {'code': 'III.a.2', 'name': 'Foreign currency swap deposits from customers - Booked offshore'},
            {'code': 'III.b', 'name': 'Hong Kong dollar customer deposits booked offshore'},
        ]
    },
    'IV': {
        'title': 'IV. Changes in liability and holding of NCDs',
        'subtitle': '(liability item 9.1 and asset item 18)',
        'items': [
            {'code': 'IV.a.1a', 'name': 'Changes in liability on NCDs - Issued (Floating rate)'},
            {'code': 'IV.a.1b', 'name': 'Changes in liability on NCDs - Issued (Fixed rate)'},
            {'code': 'IV.a.1c', 'name': 'Changes in liability on NCDs - Issued (Total)'},
            {'code': 'IV.a.2', 'name': 'Changes in liability on NCDs - Redemption (including early and final)'},
            {'code': 'IV.a.3', 'name': 'Changes in liability on NCDs - Repurchase'},
            {'code': 'IV.a.4', 'name': 'Changes in liability on NCDs - Sale of repurchased NCDs'},
            {'code': 'IV.a.5', 'name': 'Changes in liability on NCDs - Net change in month'},
            {'code': 'IV.b.1a', 'name': 'Changes in holding of NCDs - Primary market (Licensed banks in HK)'},
            {'code': 'IV.b.1b', 'name': 'Changes in holding of NCDs - Primary market (Restricted licence banks in HK)'},
            {'code': 'IV.b.1c', 'name': 'Changes in holding of NCDs - Primary market (Deposit-taking companies in HK)'},
            {'code': 'IV.b.1d', 'name': 'Changes in holding of NCDs - Primary market (Banks outside HK)'},
            {'code': 'IV.b.1e', 'name': 'Changes in holding of NCDs - Primary market (Total)'},
            {'code': 'IV.b.2a', 'name': 'Changes in holding of NCDs - Secondary market purchases (In Hong Kong)'},
            {'code': 'IV.b.2b', 'name': 'Changes in holding of NCDs - Secondary market purchases (Outside Hong Kong)'},
            {'code': 'IV.b.2c', 'name': 'Changes in holding of NCDs - Secondary market purchases (Total)'},
            {'code': 'IV.b.3a', 'name': 'Changes in holding of NCDs - Secondary market sales (In Hong Kong)'},
            {'code': 'IV.b.3b', 'name': 'Changes in holding of NCDs - Secondary market sales (Outside Hong Kong)'},
            {'code': 'IV.b.3c', 'name': 'Changes in holding of NCDs - Secondary market sales (Total)'},
            {'code': 'IV.b.4a', 'name': 'Changes in holding of NCDs - Final redemption (Issued by AIs in HK)'},
            {'code': 'IV.b.4b', 'name': 'Changes in holding of NCDs - Final redemption (Issued by banks outside HK)'},
            {'code': 'IV.b.4c', 'name': 'Changes in holding of NCDs - Final redemption (Total)'},
            {'code': 'IV.b.5', 'name': 'Changes in holding of NCDs - Total change in month'},
        ]
    },
    'V': {
        'title': 'V. Value of securities',
        'items': [
            {'code': 'V.a.1', 'name': 'Securities sold under repo agreements - Government bills, notes and bonds'},
            {'code': 'V.a.2', 'name': 'Securities sold under repo agreements - NCDs'},
            {'code': 'V.a.3', 'name': 'Securities sold under repo agreements - Other debt instruments'},
            {'code': 'V.a.4', 'name': 'Securities sold under repo agreements - Total'},
            {'code': 'V.b.1', 'name': 'Unmatured purchases of securities - Government bills, notes and bonds'},
            {'code': 'V.b.2a', 'name': 'Unmatured purchases of NCDs - Issued by licensed banks in HK'},
            {'code': 'V.b.2b', 'name': 'Unmatured purchases of NCDs - Issued by restricted licence banks in HK'},
            {'code': 'V.b.2c', 'name': 'Unmatured purchases of NCDs - Issued by deposit-taking companies in HK'},
            {'code': 'V.b.2d', 'name': 'Unmatured purchases of NCDs - Issued by banks outside HK'},
            {'code': 'V.b.2e', 'name': 'Unmatured purchases of NCDs - Total'},
            {'code': 'V.b.3', 'name': 'Unmatured purchases of securities - Other debt instruments'},
            {'code': 'V.b.4', 'name': 'Unmatured purchases of securities - Total'},
            {'code': 'V.c.1', 'name': 'Securities acquired under reverse repo agreements - Government bills, notes and bonds'},
            {'code': 'V.c.2', 'name': 'Securities acquired under reverse repo agreements - NCDs'},
            {'code': 'V.c.3', 'name': 'Securities acquired under reverse repo agreements - Other debt instruments'},
            {'code': 'V.c.4', 'name': 'Securities acquired under reverse repo agreements - Total'},
            {'code': 'V.d.1', 'name': 'Unmatured sales of securities - Government bills, notes and bonds'},
            {'code': 'V.d.2a', 'name': 'Unmatured sales of NCDs - Issued by licensed banks in HK'},
            {'code': 'V.d.2b', 'name': 'Unmatured sales of NCDs - Issued by restricted licence banks in HK'},
            {'code': 'V.d.2c', 'name': 'Unmatured sales of NCDs - Issued by deposit-taking companies in HK'},
            {'code': 'V.d.2d', 'name': 'Unmatured sales of NCDs - Issued by banks outside HK'},
            {'code': 'V.d.2e', 'name': 'Unmatured sales of NCDs - Total'},
            {'code': 'V.d.3', 'name': 'Unmatured sales of securities - Other debt instruments'},
            {'code': 'V.d.4', 'name': 'Unmatured sales of securities - Total'},
        ]
    },
    'VI': {
        'title': 'VI. Market makers\' short position',
        'items': [
            {'code': 'VI.a', 'name': 'Hong Kong Government bills, notes and bonds'},
        ]
    },
    'VII': {
        'title': 'VII. Residential mortgages',
        'subtitle': '(Parts VII and VIII are to be completed by institutions incorporated outside Hong Kong only)',
        'items': [
            {'code': 'VII.a', 'name': 'Residential mortgage loans'},
            {'code': 'VII.b', 'name': 'Securities backed by, or participations in, residential mortgages'},
            {'code': 'VII.c', 'name': 'Total residential mortgages'},
        ]
    },
    'VIII': {
        'title': 'VIII. Off-balance sheet exposures',
        'subtitle': '(Principal Amount HK$\'000)',
        'items': [
            {'code': 'VIII.a', 'name': 'Direct credit substitutes'},
            {'code': 'VIII.b', 'name': 'Transaction-related contingent items'},
            {'code': 'VIII.c', 'name': 'Trade-related contingent items'},
            {'code': 'VIII.d', 'name': 'Sale and repurchase agreements; assets sales with recourse; forward asset purchases; partly paid shares/securities; forward forward deposits'},
            {'code': 'VIII.e', 'name': 'Note issuance and revolving underwriting facilities'},
            {'code': 'VIII.f.1', 'name': 'Other commitments - With original maturity of under 1 year or unconditionally cancellable'},
            {'code': 'VIII.f.2', 'name': 'Other commitments - With original maturity of 1 year and over'},
            {'code': 'VIII.g', 'name': 'Exchange rate contracts'},
            {'code': 'VIII.h', 'name': 'Interest rate contracts'},
            {'code': 'VIII.i', 'name': 'Equity contracts'},
            {'code': 'VIII.j', 'name': 'Precious metals including gold contracts'},
            {'code': 'VIII.k', 'name': 'Commodities other than precious metals and gold contracts'},
            {'code': 'VIII.l', 'name': 'Total off-balance sheet exposures'},
        ]
    },
}


# Helper function to create default memorandum items
def get_default_memorandum_items():
    """Get default structure for Parts III-VIII memorandum items."""
    items = []
    for part_code, part_data in MEMORANDUM_ITEMS.items():
        for item in part_data['items']:
            items.append({
                'part': part_code,
                'code': item['code'],
                'name': item['name']
            })
    return items
