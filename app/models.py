"""
Database models for HKMA Regulatory Reporting - MA(BS)1.

Based on HKMA Return of Assets and Liabilities Form MA(BS)1 (Rev.06/2021)
"""
from datetime import datetime
from app import db


class Institution(db.Model):
    """Authorized Institution information."""
    __tablename__ = 'institutions'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    institution_code = db.Column(db.String(20), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    reports = db.relationship('MABS1Report', backref='institution', lazy='dynamic')
    
    def __repr__(self):
        return f'<Institution {self.institution_code}: {self.name}>'


class MABS1Report(db.Model):
    """
    MA(BS)1 - Return of Assets and Liabilities.
    This is the main report container for a specific reporting period.
    """
    __tablename__ = 'mabs1_reports'
    
    id = db.Column(db.Integer, primary_key=True)
    institution_id = db.Column(db.Integer, db.ForeignKey('institutions.id'), nullable=False)
    report_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default='draft')  # draft, submitted
    
    # Submission metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    submitted_at = db.Column(db.DateTime, nullable=True)
    submitted_by = db.Column(db.String(100), nullable=True)
    
    # Chief Accountant and Chief Executive certification
    chief_accountant_name = db.Column(db.String(100), nullable=True)
    chief_executive_name = db.Column(db.String(100), nullable=True)
    responsible_person_name = db.Column(db.String(100), nullable=True)
    responsible_person_telephone = db.Column(db.String(20), nullable=True)
    
    # Which parts are reported
    parts_i_to_viii_reported = db.Column(db.Boolean, default=True)
    parts_ix_to_x_reported = db.Column(db.Boolean, default=True)
    
    # Relationships
    main_items = db.relationship('MABS1MainItem', backref='report', lazy='dynamic', cascade='all, delete-orphan')
    memorandum_items = db.relationship('MABS1MemorandumItem', backref='report', lazy='dynamic', cascade='all, delete-orphan')
    country_breakdowns = db.relationship('MABS1CountryBreakdown', backref='report', lazy='dynamic', cascade='all, delete-orphan')
    residency_breakdowns = db.relationship('MABS1ResidencyBreakdown', backref='report', lazy='dynamic', cascade='all, delete-orphan')
    adjustment_logs = db.relationship('AdjustmentLog', backref='report', lazy='dynamic', cascade='all, delete-orphan')
    
    __table_args__ = (db.UniqueConstraint('institution_id', 'report_date', name='unique_report_per_month'),)
    
    def __repr__(self):
        return f'<MABS1Report {self.institution.institution_code} - {self.report_date}>'


class MABS1MainItem(db.Model):
    """
    Parts I & II: Main Assets and Liabilities items.
    Items 1-25 with 4 currency columns each.
    """
    __tablename__ = 'mabs1_main_items'
    
    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey('mabs1_reports.id'), nullable=False)
    
    # Item reference number (e.g., "1.1", "1.2", "6.1a", "15.7")
    item_code = db.Column(db.String(20), nullable=False)
    item_name = db.Column(db.String(200), nullable=False)
    
    # Section: 'liabilities' or 'assets'
    section = db.Column(db.String(20), nullable=False)
    
    # Currency amounts in HKD'000 (only stored for non-calculated cells)
    amount_hkd = db.Column(db.Numeric(18, 2), nullable=True)
    amount_usd = db.Column(db.Numeric(18, 2), nullable=True)
    amount_other = db.Column(db.Numeric(18, 2), nullable=True)
    # amount_total is now calculated on-the-fly (sum of above)
    
    # Source tracking
    is_manually_adjusted = db.Column(db.Boolean, default=False)
    is_aggregated_from_source = db.Column(db.Boolean, default=False)
    aggregation_timestamp = db.Column(db.DateTime, nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('report_id', 'item_code', name='unique_item_per_report'),)
    
    # Define calculated items (vertical totals)
    CALCULATED_ITEMS = {
        '1.4': ['1.1', '1.2', '1.3'],
        '5d': ['5a', '5b', '5c'],
        '6.1c': ['6.1a', '6.1b'],
        '6.3e': ['6.3a', '6.3b', '6.3c', '6.3d'],
        '6.4': ['6.1c', '6.2', '6.3e'],
        '7.4': ['7.1', '7.2', '7.3'],
        '8.1e': ['8.1a', '8.1b', '8.1c', '8.1d'],
        '8.2e': ['8.2a', '8.2b', '8.2c', '8.2d'],
        '8.3e': ['8.3a', '8.3b', '8.3c', '8.3d'],
        '8.4e': ['8.4a', '8.4b', '8.4c', '8.4d'],
        '8.5': ['8.1e', '8.2e', '8.3e', '8.4e'],
        '9.1e': ['9.1a', '9.1b', '9.1c', '9.1d'],
        '9.2d': ['9.2a', '9.2b', '9.2c'],
        '9.3': ['9.1e', '9.2d'],
        '10.4': ['10.1', '10.2', '10.3'],
        '11': ['1.4', '2', '3', '4', '5d', '6.4', '7.4', '8.5', '9.3', '10.4'],
        '14d': ['14a', '14b', '14c'],
        '15.7g': ['15.1', '15.2', '15.3', '15.4', '15.5', '15.6', '15.7a', '15.7b', '15.7c', '15.7d', '15.7e', '15.7f'],
        '16.4': ['16.1', '16.2', '16.3'],
        '17.1e': ['17.1a', '17.1b', '17.1c', '17.1d'],
        '17.2e': ['17.2a', '17.2b', '17.2c', '17.2d'],
        '17.3e': ['17.3a', '17.3b', '17.3c', '17.3d'],
        '17.4e': ['17.4a', '17.4b', '17.4c', '17.4d'],
        '17.5': ['17.1e', '17.2e', '17.3e', '17.4e'],
        '18.4e': ['18.4a', '18.4b', '18.4c', '18.4d'],
        '18.5e': ['18.5a', '18.5b', '18.5c', '18.5d'],
        '18.6': ['18.4e', '18.5e'],
        '19.1e': ['19.1a', '19.1b', '19.1c', '19.1d'],
        '19.2c': ['19.2a1', '19.2a2', '19.2b1', '19.2b2'],
        '19.3c': ['19.3a', '19.3b'],
        '19.4c': ['19.4a', '19.4b'],
        '19.5c': ['19.5a', '19.5b'],
        '19.6d': ['19.6a', '19.6b', '19.6c'],
        '20.1c': ['20.1a', '20.1b'],
        '20.3': ['20.1c', '20.2'],
        '21.3': ['21.1', '21.2'],
        '22.5': ['22.1', '22.2', '22.3', '22.4'],
        '23': ['12', '13', '14d', '15.7g', '16.4', '17.5', '18.6', '19.6d', '20.3', '21.3', '22.5'],
        '25': ['23', '24'],  # 25 = 23 - 24
    }
    
    @property
    def amount_total(self):
        """Calculate total as sum of HKD + USD + Other."""
        hkd = self.amount_hkd or 0
        usd = self.amount_usd or 0
        other = self.amount_other or 0
        return hkd + usd + other
    
    @amount_total.setter
    def amount_total(self, value):
        """Setter is no-op since total is calculated from currencies.
        
        This allows code that sets amount_total to work without errors,
        but the actual value is always calculated from the components.
        """
        pass
    
    @property
    def is_calculated(self):
        """Check if this item is a calculated total/subtotal."""
        return self.item_code in self.CALCULATED_ITEMS
    
    @property
    def component_items(self):
        """Get list of component item codes if this is a calculated item."""
        return self.CALCULATED_ITEMS.get(self.item_code, [])
    
    def get_calculated_value(self, currency='total'):
        """Calculate value from component items (for vertical totals)."""
        if not self.is_calculated:
            return getattr(self, f'amount_{currency}' if currency != 'total' else 'amount_total')
        
        from decimal import Decimal
        total = Decimal('0')
        
        # Get component items
        components = self.component_items
        if not components:
            return total
        
        # Query component items from the same report
        component_records = MABS1MainItem.query.filter(
            MABS1MainItem.report_id == self.report_id,
            MABS1MainItem.item_code.in_(components)
        ).all()
        
        component_map = {c.item_code: c for c in component_records}
        
        for comp_code in components:
            comp = component_map.get(comp_code)
            if comp:
                if currency == 'hkd':
                    val = comp.amount_hkd or 0
                elif currency == 'usd':
                    val = comp.amount_usd or 0
                elif currency == 'other':
                    val = comp.amount_other or 0
                else:
                    val = comp.amount_total
                
                # Special case for Item 25 (Assets less provisions = 23 - 24)
                if self.item_code == '25' and comp_code == '24':
                    total -= Decimal(str(val))
                else:
                    total += Decimal(str(val))
        
        return total
    
    def __repr__(self):
        total = self.amount_total
        return f'<MABS1MainItem {self.item_code}: {total}>'


class MABS1MemorandumItem(db.Model):
    """
    Parts III - VIII: Memorandum items.
    Various structures for different memorandum sections.
    """
    __tablename__ = 'mabs1_memorandum_items'
    
    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey('mabs1_reports.id'), nullable=False)
    
    # Part reference (III, IV, V, VI)
    part_number = db.Column(db.String(10), nullable=False)  # 'III', 'IV', 'V', 'VI'
    
    # Item reference (e.g., "III.a.1", "IV.b.2.a")
    item_code = db.Column(db.String(20), nullable=False)
    item_name = db.Column(db.String(200), nullable=False)
    
    # Currency amounts in HKD'000
    amount_hkd = db.Column(db.Numeric(18, 2), nullable=False, default=0)
    amount_usd = db.Column(db.Numeric(18, 2), nullable=False, default=0)
    amount_other = db.Column(db.Numeric(18, 2), nullable=False, default=0)
    amount_total = db.Column(db.Numeric(18, 2), nullable=False, default=0)
    
    # Aggregation tracking
    is_aggregated_from_source = db.Column(db.Boolean, default=False)
    aggregation_timestamp = db.Column(db.DateTime, nullable=True)
    is_manually_adjusted = db.Column(db.Boolean, default=False)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('report_id', 'item_code', name='unique_memo_item_per_report'),)
    
    def __repr__(self):
        return f'<MABS1MemorandumItem Part {self.part_number} {self.item_code}: {self.amount_total}>'
    
    def get_calculated_value(self, currency='total'):
        """Get value for display (memorandum items don't have calculated totals like main items)."""
        if currency == 'hkd':
            return self.amount_hkd or 0
        elif currency == 'usd':
            return self.amount_usd or 0
        elif currency == 'other':
            return self.amount_other or 0
        else:
            return self.amount_total or 0


class MABS1CountryBreakdown(db.Model):
    """
    Part IX: Breakdown of liabilities to and claims on banks and non-banks by country.
    
    Countries: Mainland China, Japan, United States, United Kingdom, All other
    Categories: Liabilities to banks, Liabilities to non-banks, Claims on banks, Claims on non-banks
    """
    __tablename__ = 'mabs1_country_breakdowns'
    
    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey('mabs1_reports.id'), nullable=False)
    
    # Category: 'liabilities_to_banks', 'liabilities_to_non_banks', 'claims_on_banks', 'claims_on_non_banks'
    category = db.Column(db.String(50), nullable=False)
    
    # Country: 'mainland_china', 'japan', 'united_states', 'united_kingdom', 'all_other'
    country = db.Column(db.String(50), nullable=False)
    
    # Currency amounts in HKD'000
    amount_hkd = db.Column(db.Numeric(18, 2), nullable=False, default=0)
    amount_usd = db.Column(db.Numeric(18, 2), nullable=False, default=0)
    amount_other = db.Column(db.Numeric(18, 2), nullable=False, default=0)
    amount_total = db.Column(db.Numeric(18, 2), nullable=False, default=0)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('report_id', 'category', 'country', name='unique_country_breakdown'),)
    
    def __repr__(self):
        return f'<MABS1CountryBreakdown {self.category} - {self.country}: {self.amount_total}>'
    
    def get_calculated_value(self, currency='total'):
        """Get value for display (country breakdown items)."""
        if currency == 'hkd':
            return self.amount_hkd or 0
        elif currency == 'usd':
            return self.amount_usd or 0
        elif currency == 'other':
            return self.amount_other or 0
        else:
            return self.amount_total or 0


class MABS1ResidencyBreakdown(db.Model):
    """
    Part X: Breakdown of liability and asset items by residency.
    
    Items: 6.1, 6.2, 6.3, 7.3, 9.1, 15.7, 16.3, 19.2b, 20.3
    Residency: Hong Kong residents, non-Hong Kong residents
    """
    __tablename__ = 'mabs1_residency_breakdowns'
    
    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey('mabs1_reports.id'), nullable=False)
    
    # Item reference (e.g., '6.1', '6.2', '15.7')
    item_code = db.Column(db.String(20), nullable=False)
    
    # Sub-item for nested items (e.g., '1', '2' for 19.2b.1 and 19.2b.2)
    sub_item_code = db.Column(db.String(10), nullable=True)
    
    # Residency: 'hk_residents', 'non_hk_residents'
    residency = db.Column(db.String(30), nullable=False)
    
    # Currency amounts in HKD'000
    amount_hkd = db.Column(db.Numeric(18, 2), nullable=False, default=0)
    amount_usd = db.Column(db.Numeric(18, 2), nullable=False, default=0)
    amount_other = db.Column(db.Numeric(18, 2), nullable=False, default=0)
    amount_total = db.Column(db.Numeric(18, 2), nullable=False, default=0)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('report_id', 'item_code', 'sub_item_code', 'residency', name='unique_residency_breakdown'),)
    
    def __repr__(self):
        return f'<MABS1ResidencyBreakdown {self.item_code}: {self.residency} = {self.amount_total}>'
    
    def get_calculated_value(self, currency='total'):
        """Get value for display (residency breakdown items)."""
        if currency == 'hkd':
            return self.amount_hkd or 0
        elif currency == 'usd':
            return self.amount_usd or 0
        elif currency == 'other':
            return self.amount_other or 0
        else:
            return self.amount_total or 0


class AdjustmentLog(db.Model):
    """Track adjustments made to reports before submission."""
    __tablename__ = 'adjustment_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey('mabs1_reports.id'), nullable=False)
    table_name = db.Column(db.String(30), nullable=False)  # main_items, memorandum_items, etc.
    item_code = db.Column(db.String(20), nullable=False)
    field_name = db.Column(db.String(30), nullable=False)  # amount_hkd, amount_usd, etc.
    old_value = db.Column(db.Numeric(18, 2), nullable=True)
    new_value = db.Column(db.Numeric(18, 2), nullable=True)
    adjusted_by = db.Column(db.String(100), nullable=False)
    adjusted_at = db.Column(db.DateTime, default=datetime.utcnow)
    reason = db.Column(db.Text, nullable=True)
    
    def __repr__(self):
        return f'<AdjustmentLog {self.table_name}.{self.item_code}.{self.field_name}: {self.old_value} -> {self.new_value}>'


class WorkCollection(db.Model):
    """
    Work Collection - stores a snapshot of aggregated data for comparison.
    Each aggregation creates a new work collection with a unique name.
    """
    __tablename__ = 'work_collections'
    
    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey('mabs1_reports.id'), nullable=False)
    
    # Unique name for this work collection (e.g., "MA(BS)1_20240331", "MA(BS)1_20240331_2")
    name = db.Column(db.String(100), nullable=False)
    
    # Report type (MA(BS)1, MA(BS)1C, etc.)
    report_type = db.Column(db.String(20), default='MA(BS)1')
    
    # Description/notes
    description = db.Column(db.Text, nullable=True)
    
    # Source data snapshot info
    source_data_count = db.Column(db.Integer, default=0)
    
    # Status: active, archived
    status = db.Column(db.String(20), default='active')
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_by = db.Column(db.String(100), default='system')
    
    # Relationships
    data_items = db.relationship('WorkCollectionData', backref='collection', lazy='dynamic', cascade='all, delete-orphan')
    
    __table_args__ = (db.UniqueConstraint('report_id', 'name', name='unique_collection_name_per_report'),)
    
    def __repr__(self):
        return f'<WorkCollection {self.name}: {self.report_type}>'
    
    def get_data_for_item(self, item_type, item_code, currency='total'):
        """Get data value for a specific item."""
        data = WorkCollectionData.query.filter_by(
            collection_id=self.id,
            item_type=item_type,
            item_code=item_code
        ).first()
        if not data:
            return None
        return getattr(data, f'amount_{currency}', None) or getattr(data, 'amount_total', None)


class WorkCollectionData(db.Model):
    """
    Stores actual data values for a Work Collection.
    This is a flattened structure that can store any type of item
    (main items, memorandum items, country breakdowns, etc.)
    """
    __tablename__ = 'work_collection_data'
    
    id = db.Column(db.Integer, primary_key=True)
    collection_id = db.Column(db.Integer, db.ForeignKey('work_collections.id'), nullable=False)
    
    # Item type: 'main_item', 'memorandum_item', 'country_breakdown', 'residency_breakdown'
    item_type = db.Column(db.String(30), nullable=False)
    
    # Item identifier (e.g., "1.1", "III.a.1", "liabilities_to_banks_mainland_china")
    item_code = db.Column(db.String(50), nullable=False)
    
    # Optional sub-item code for nested structures
    sub_item_code = db.Column(db.String(20), nullable=True)
    
    # Item name/description
    item_name = db.Column(db.String(200), nullable=True)
    
    # Currency amounts in HKD'000
    amount_hkd = db.Column(db.Numeric(18, 2), nullable=True)
    amount_usd = db.Column(db.Numeric(18, 2), nullable=True)
    amount_other = db.Column(db.Numeric(18, 2), nullable=True)
    
    # Additional fields for specific item types
    section = db.Column(db.String(20), nullable=True)  # 'assets', 'liabilities', etc.
    category = db.Column(db.String(50), nullable=True)  # for country breakdowns
    country = db.Column(db.String(50), nullable=True)  # for country breakdowns
    residency = db.Column(db.String(30), nullable=True)  # for residency breakdowns
    part_number = db.Column(db.String(10), nullable=True)  # for memorandum items
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('collection_id', 'item_type', 'item_code', 'sub_item_code', name='unique_item_per_collection'),)
    
    def __repr__(self):
        return f'<WorkCollectionData {self.item_type}.{self.item_code}: {self.amount_hkd}+{self.amount_usd}+{self.amount_other}>'
    
    @property
    def amount_total(self):
        """Calculate total as sum of HKD + USD + Other."""
        hkd = self.amount_hkd or 0
        usd = self.amount_usd or 0
        other = self.amount_other or 0
        return hkd + usd + other
