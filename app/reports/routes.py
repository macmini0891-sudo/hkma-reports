"""Reports routes for MA(BS)1."""
from flask import render_template, redirect, url_for, flash, request, Response, jsonify
from app.reports import bp
from app import db
from app.models import (
    Institution, MABS1Report, MABS1MainItem, MABS1CountryBreakdown,
    MABS1ResidencyBreakdown, MABS1MemorandumItem, AdjustmentLog
)
from app.forms import (
    MainItemForm, CountryBreakdownForm, ResidencyBreakdownForm,
    SubmitReportForm, AdjustmentReasonForm
)
from app.mabs1_structure import (
    MAIN_ITEMS, PART_IX_COUNTRIES, PART_IX_CATEGORIES,
    PART_X_ITEMS, RESIDENCY_TYPES, get_all_main_items,
    MEMORANDUM_ITEMS, get_default_memorandum_items
)
from app.reports.excel_export import generate_mabs1_excel
from datetime import datetime
from decimal import Decimal


def initialize_report_items(report_id):
    """Initialize all main items for a new report."""
    all_items = get_all_main_items()
    for item_data in all_items:
        existing = MABS1MainItem.query.filter_by(
            report_id=report_id,
            item_code=item_data['code']
        ).first()
        if not existing:
            item = MABS1MainItem(
                report_id=report_id,
                item_code=item_data['code'],
                item_name=item_data['name'],
                section=item_data['section'],
                amount_hkd=0,
                amount_usd=0,
                amount_other=0,
                amount_total=0
            )
            db.session.add(item)
    db.session.commit()


def initialize_country_breakdowns(report_id):
    """Initialize country breakdown structure for Part IX."""
    for category_code, category_name in PART_IX_CATEGORIES:
        for country_code, country_name in PART_IX_COUNTRIES:
            existing = MABS1CountryBreakdown.query.filter_by(
                report_id=report_id,
                category=category_code,
                country=country_code
            ).first()
            if not existing:
                bd = MABS1CountryBreakdown(
                    report_id=report_id,
                    category=category_code,
                    country=country_code,
                    amount_hkd=0,
                    amount_usd=0,
                    amount_other=0,
                    amount_total=0
                )
                db.session.add(bd)
    db.session.commit()


def initialize_memorandum_items(report_id):
    """Initialize memorandum items structure for Parts III-VIII."""
    for item_data in get_default_memorandum_items():
        existing = MABS1MemorandumItem.query.filter_by(
            report_id=report_id,
            item_code=item_data['code']
        ).first()
        if not existing:
            item = MABS1MemorandumItem(
                report_id=report_id,
                item_code=item_data['code'],
                item_name=item_data['name'],
                part_number=item_data['part'],
                amount_hkd=0,
                amount_usd=0,
                amount_other=0,
                amount_total=0
            )
            db.session.add(item)
    db.session.commit()


def initialize_residency_breakdowns(report_id):
    """Initialize residency breakdown structure for Part X."""
    for item_data in PART_X_ITEMS:
        item_code = item_data['code']
        
        # Check if item has sub-items
        if item_data.get('has_sub_items'):
            for sub_item in item_data['sub_items']:
                for residency_code, residency_name in RESIDENCY_TYPES:
                    existing = MABS1ResidencyBreakdown.query.filter_by(
                        report_id=report_id,
                        item_code=item_code,
                        sub_item_code=sub_item['code'],
                        residency=residency_code
                    ).first()
                    if not existing:
                        bd = MABS1ResidencyBreakdown(
                            report_id=report_id,
                            item_code=item_code,
                            sub_item_code=sub_item['code'],
                            residency=residency_code,
                            amount_hkd=0,
                            amount_usd=0,
                            amount_other=0,
                            amount_total=0
                        )
                        db.session.add(bd)
        
        # Also create records without sub_item (for totals)
        for residency_code, residency_name in RESIDENCY_TYPES:
            existing = MABS1ResidencyBreakdown.query.filter_by(
                report_id=report_id,
                item_code=item_code,
                sub_item_code=None,
                residency=residency_code
            ).first()
            if not existing:
                bd = MABS1ResidencyBreakdown(
                    report_id=report_id,
                    item_code=item_code,
                    sub_item_code=None,
                    residency=residency_code,
                    amount_hkd=0,
                    amount_usd=0,
                    amount_other=0,
                    amount_total=0
                )
                db.session.add(bd)
    db.session.commit()


@bp.route('/<int:id>')
def view_report(id):
    """View report - redirects to Page 1 (Parts I-II)."""
    return page_parts_i_ii(id)


@bp.route('/<int:id>/aggregate-all', methods=['POST'])
def aggregate_all(id):
    """Aggregate all source data into the report or a work collection."""
    from app.aggregation_engine import MABS1AggregationEngine
    from app.models import WorkCollection
    
    report = MABS1Report.query.get_or_404(id)
    
    if report.status != 'draft':
        return jsonify({'success': False, 'message': 'Report is not in draft status'})
    
    # Get work collection parameters
    data = request.get_json() or {}
    collection_name = data.get('collection_name')
    report_type = data.get('report_type', 'MA(BS)1')
    description = data.get('description', '')
    
    try:
        # Initialize items if needed
        if report.main_items.count() == 0:
            initialize_report_items(id)
        
        if report.country_breakdowns.count() == 0:
            initialize_country_breakdowns(id)
        
        # Run aggregation
        engine = MABS1AggregationEngine(id)
        
        if collection_name:
            # Save to a new work collection
            collection = WorkCollection(
                report_id=id,
                name=collection_name,
                report_type=report_type,
                description=description,
                source_data_count=_get_source_data_count()
            )
            db.session.add(collection)
            db.session.commit()
            
            # Run aggregation and save to collection
            engine.aggregate_all_to_collection(collection.id)
            
            return jsonify({
                'success': True, 
                'message': f'Aggregation complete. Work collection "{collection_name}" created.',
                'collection_id': collection.id,
                'collection_name': collection_name
            })
        else:
            # Original behavior - save to report tables
            engine.aggregate_all()
            return jsonify({'success': True, 'message': 'Aggregation complete'})
    except Exception as e:
        db.session.rollback()
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': str(e)})


def _get_source_data_count():
    """Get total count of source data records."""
    from app.source_models import (
        Counterparty, DepositAccount, LoanAccount, DueFromBank, DueToBank,
        NegotiableInstrument, RepoTransaction, OffBalanceSheetExposure, GeneralLedgerAccount
    )
    total = 0
    total += Counterparty.query.count()
    total += DepositAccount.query.count()
    total += LoanAccount.query.count()
    total += DueFromBank.query.count()
    total += DueToBank.query.count()
    total += NegotiableInstrument.query.count()
    total += RepoTransaction.query.count()
    total += OffBalanceSheetExposure.query.count()
    total += GeneralLedgerAccount.query.count()
    return total


def _load_main_items_from_collection(collection):
    """Load main items (Parts I & II) from a work collection."""
    from app.models import WorkCollectionData
    from decimal import Decimal
    
    # Create mock items that look like MABS1MainItem
    class MockItem:
        def __init__(self, item_code, hkd, usd, other):
            self.item_code = item_code
            self.amount_hkd = hkd
            self.amount_usd = usd
            self.amount_other = other
        
        @property
        def amount_total(self):
            return (self.amount_hkd or 0) + (self.amount_usd or 0) + (self.amount_other or 0)
        
        @property
        def is_calculated(self):
            from app.models import MABS1MainItem
            return self.item_code in MABS1MainItem.CALCULATED_ITEMS
        
        def get_calculated_value(self, currency='total'):
            return getattr(self, f'amount_{currency}', None) or self.amount_total
    
    # Get all main items from the collection
    data_items = WorkCollectionData.query.filter_by(
        collection_id=collection.id,
        item_type='main_item'
    ).all()
    
    items = {}
    for d in data_items:
        items[d.item_code] = MockItem(d.item_code, d.amount_hkd, d.amount_usd, d.amount_other)
    
    return items


def _load_memorandum_items_from_collection(collection):
    """Load memorandum items (Parts III-VIII) from a work collection."""
    from app.models import WorkCollectionData
    
    class MockItem:
        def __init__(self, item_code, hkd, usd, other):
            self.item_code = item_code
            self.amount_hkd = hkd
            self.amount_usd = usd
            self.amount_other = other
        
        @property
        def amount_total(self):
            return (self.amount_hkd or 0) + (self.amount_usd or 0) + (self.amount_other or 0)
        
        def get_calculated_value(self, currency='total'):
            if currency == 'hkd':
                return self.amount_hkd or 0
            elif currency == 'usd':
                return self.amount_usd or 0
            elif currency == 'other':
                return self.amount_other or 0
            return self.amount_total
    
    data_items = WorkCollectionData.query.filter_by(
        collection_id=collection.id,
        item_type='memorandum_item'
    ).all()
    
    items = {}
    for d in data_items:
        items[d.item_code] = MockItem(d.item_code, d.amount_hkd, d.amount_usd, d.amount_other)
    
    return items


def _load_country_breakdowns_from_collection(collection):
    """Load country breakdown items (Part IX) from a work collection."""
    from app.models import WorkCollectionData
    
    class MockItem:
        def __init__(self, category, country, hkd, usd, other):
            self.category = category
            self.country = country
            self.amount_hkd = hkd
            self.amount_usd = usd
            self.amount_other = other
        
        @property
        def amount_total(self):
            return (self.amount_hkd or 0) + (self.amount_usd or 0) + (self.amount_other or 0)
        
        def get_calculated_value(self, currency='total'):
            if currency == 'hkd':
                return self.amount_hkd or 0
            elif currency == 'usd':
                return self.amount_usd or 0
            elif currency == 'other':
                return self.amount_other or 0
            return self.amount_total
    
    data_items = WorkCollectionData.query.filter_by(
        collection_id=collection.id,
        item_type='country_breakdown'
    ).all()
    
    return data_items  # Return the actual data items since they're simple


def _load_residency_breakdowns_from_collection(collection):
    """Load residency breakdown items (Part X) from a work collection."""
    from app.models import WorkCollectionData
    
    data_items = WorkCollectionData.query.filter_by(
        collection_id=collection.id,
        item_type='residency_breakdown'
    ).all()
    
    return data_items


@bp.route('/<int:id>/work-collections')
def list_work_collections(id):
    """List all work collections for a report."""
    from app.models import WorkCollection
    
    report = MABS1Report.query.get_or_404(id)
    collections = WorkCollection.query.filter_by(report_id=id).order_by(WorkCollection.created_at.desc()).all()
    
    return jsonify({
        'collections': [{
            'id': c.id,
            'name': c.name,
            'report_type': c.report_type,
            'description': c.description,
            'source_data_count': c.source_data_count,
            'status': c.status,
            'created_at': c.created_at.isoformat(),
            'created_by': c.created_by
        } for c in collections]
    })


@bp.route('/<int:id>/work-collections-page')
def work_collections_page(id):
    """View work collections page with comparison UI."""
    from app.models import WorkCollection
    
    report = MABS1Report.query.get_or_404(id)
    collections = WorkCollection.query.filter_by(report_id=id).order_by(WorkCollection.created_at.desc()).all()
    
    return render_template('reports/work_collections.html', report=report, collections=collections)


@bp.route('/<int:id>/work-collections/<int:collection_id>')
def view_work_collection(id, collection_id):
    """View a specific work collection."""
    from app.models import WorkCollection, WorkCollectionData
    
    report = MABS1Report.query.get_or_404(id)
    collection = WorkCollection.query.get_or_404(collection_id)
    
    if collection.report_id != id:
        return jsonify({'error': 'Collection does not belong to this report'}), 404
    
    # Get all data items
    data_items = WorkCollectionData.query.filter_by(collection_id=collection_id).all()
    
    return jsonify({
        'collection': {
            'id': collection.id,
            'name': collection.name,
            'report_type': collection.report_type,
            'description': collection.description,
            'created_at': collection.created_at.isoformat()
        },
        'data_items': [{
            'item_type': d.item_type,
            'item_code': d.item_code,
            'item_name': d.item_name,
            'amount_hkd': float(d.amount_hkd) if d.amount_hkd else 0,
            'amount_usd': float(d.amount_usd) if d.amount_usd else 0,
            'amount_other': float(d.amount_other) if d.amount_other else 0,
            'amount_total': float(d.amount_total) if hasattr(d, 'amount_total') else 0
        } for d in data_items]
    })


@bp.route('/<int:id>/work-collections/<int:collection_id>/delete', methods=['POST'])
def delete_work_collection(id, collection_id):
    """Delete a work collection."""
    from app.models import WorkCollection
    
    report = MABS1Report.query.get_or_404(id)
    collection = WorkCollection.query.get_or_404(collection_id)
    
    if collection.report_id != id:
        return jsonify({'error': 'Collection does not belong to this report'}), 404
    
    try:
        db.session.delete(collection)
        db.session.commit()
        return jsonify({'success': True, 'message': f'Work collection "{collection.name}" deleted'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)})


@bp.route('/<int:id>/part_i_ii/<section>')
def edit_part_i_ii(id, section):
    """Edit Part I & II (Main Items)."""
    from app.mabs1_structure import MAIN_ITEMS
    
    report = MABS1Report.query.get_or_404(id)
    
    # Initialize items if needed
    if report.main_items.count() == 0:
        initialize_report_items(id)
    
    # Get items from database
    db_items = {item.item_code: item for item in report.main_items.filter_by(section=section).all()}
    
    # Order items according to MA(BS)1 structure (not alphabetical)
    items = []
    for item_def in MAIN_ITEMS[section]:
        code = item_def['code']
        if code in db_items:
            items.append(db_items[code])
    
    section_title = 'LIABILITIES (Part I)' if section == 'liabilities' else 'ASSETS (Part II)'
    
    return render_template('reports/part_i_ii.html', 
                          report=report, 
                          items=items, 
                          section=section,
                          section_title=section_title)


@bp.route('/<int:id>/item/<string:item_code>/edit', methods=['GET', 'POST'])
def edit_main_item(id, item_code):
    """Edit a single main item."""
    report = MABS1Report.query.get_or_404(id)
    item = MABS1MainItem.query.filter_by(report_id=id, item_code=item_code).first_or_404()
    
    if report.status != 'draft':
        flash('Cannot modify submitted reports!', 'error')
        return redirect(url_for('reports.edit_part_i_ii', id=id, section=item.section))
    
    # Check if this is a calculated item (using model property)
    if item.is_calculated:
        flash(f'Item {item_code} is a calculated total/subtotal and cannot be edited directly. '
              f'Please edit the component items instead.', 'error')
        return redirect(url_for('reports.edit_part_i_ii', id=id, section=item.section))
    
    # Check if item has any aggregated data
    if not item.is_aggregated_from_source and not item.is_manually_adjusted:
        flash(f'Item {item_code} has no data yet. Please run aggregation first.', 'warning')
    
    form = MainItemForm(obj=item)
    
    if form.validate_on_submit():
        # Check for changes and log adjustments
        fields = ['amount_hkd', 'amount_usd', 'amount_other']
        # Note: amount_total is calculated, not stored
        
        for field in fields:
            old_val = getattr(item, field) or 0
            new_val = form.data.get(field) or 0
            if Decimal(str(old_val)) != Decimal(str(new_val)):
                log = AdjustmentLog(
                    report_id=id,
                    table_name='main_items',
                    item_code=item_code,
                    field_name=field,
                    old_value=old_val,
                    new_value=new_val,
                    adjusted_by='System User'
                )
                db.session.add(log)
        
        item.amount_hkd = form.amount_hkd.data or Decimal('0')
        item.amount_usd = form.amount_usd.data or Decimal('0')
        item.amount_other = form.amount_other.data or Decimal('0')
        # amount_total is calculated automatically via property
        item.is_manually_adjusted = True
        
        db.session.commit()
        
        # Recalculate all dependent totals
        recalculate_totals(id)
        
        flash(f'Item {item_code} updated successfully! All dependent totals have been recalculated.', 'success')
        return redirect(url_for('reports.edit_part_i_ii', id=id, section=item.section))
    
    return render_template('reports/item_form.html', 
                          form=form, 
                          report=report, 
                          item=item,
                          title=f'Edit Item {item_code}',
                          is_calculated=item.is_calculated)


def recalculate_totals(report_id):
    """Recalculate all calculated totals based on current component values."""
    from app.drill_down import CALCULATED_ITEMS
    from decimal import Decimal
    
    # Get all items for this report
    items = {item.item_code: item for item in MABS1MainItem.query.filter_by(report_id=report_id).all()}
    
    def get_value(item_code, currency='total'):
        """Get the value for an item code."""
        item = items.get(item_code)
        if not item:
            return Decimal('0')
        if currency == 'hkd':
            return Decimal(str(item.amount_hkd or 0))
        elif currency == 'usd':
            return Decimal(str(item.amount_usd or 0))
        elif currency == 'other':
            return Decimal(str(item.amount_other or 0))
        else:
            return Decimal(str(item.amount_total or 0))
    
    # Define calculation order (components before totals)
    calculation_order = [
        # Capital
        ('1.4', ['1.1', '1.2', '1.3']),
        # Deposits
        ('6.1c', ['6.1a', '6.1b']),
        ('6.3e', ['6.3a', '6.3b', '6.3c', '6.3d']),
        ('6.4', ['6.1c', '6.2', '6.3e']),
        # Repos
        ('7.4', ['7.1', '7.2', '7.3']),
        # Due to banks
        ('8.1e', ['8.1a', '8.1b', '8.1c', '8.1d']),
        ('8.2e', ['8.2a', '8.2b', '8.2c', '8.2d']),
        ('8.3e', ['8.3a', '8.3b', '8.3c', '8.3d']),
        ('8.4e', ['8.4a', '8.4b', '8.4c', '8.4d']),
        ('8.5', ['8.1e', '8.2e', '8.3e', '8.4e']),
        # NCDs issued
        ('9.1e', ['9.1a', '9.1b', '9.1c', '9.1d']),
        ('9.2d', ['9.2a', '9.2b', '9.2c']),
        ('9.3', ['9.1e', '9.2d']),
        # Other liabilities
        ('10.4', ['10.1', '10.2', '10.3']),
        # Total liabilities
        ('11', ['1.4', '2', '3', '4', '5d', '6.4', '7.4', '8.5', '9.3', '10.4']),
        # Due from EF
        ('14d', ['14a', '14b', '14c']),
        # Loans
        ('15.7g', ['15.1', '15.2', '15.3', '15.4', '15.5', '15.6', '15.7a', '15.7b', '15.7c', '15.7d', '15.7e', '15.7f']),
        # Reverse repos
        ('16.4', ['16.1', '16.2', '16.3']),
        # Due from banks
        ('17.1e', ['17.1a', '17.1b', '17.1c', '17.1d']),
        ('17.2e', ['17.2a', '17.2b', '17.2c', '17.2d']),
        ('17.3e', ['17.3a', '17.3b', '17.3c', '17.3d']),
        ('17.4e', ['17.4a', '17.4b', '17.4c', '17.4d']),
        ('17.5', ['17.1e', '17.2e', '17.3e', '17.4e']),
        # NCDs held
        ('18.4e', ['18.4a', '18.4b', '18.4c', '18.4d']),
        ('18.5e', ['18.5a', '18.5b', '18.5c', '18.5d']),
        ('18.6', ['18.4e', '18.5e']),
        # Other debt instruments
        ('19.1e', ['19.1a', '19.1b', '19.1c', '19.1d']),
        ('19.2c', ['19.2a1', '19.2a2', '19.2b1', '19.2b2']),
        ('19.3c', ['19.3a', '19.3b']),
        ('19.4c', ['19.4a', '19.4b']),
        ('19.5c', ['19.5a', '19.5b']),
        ('19.6d', ['19.6a', '19.6b', '19.6c']),
        # Investments
        ('20.1c', ['20.1a', '20.1b']),
        ('20.3', ['20.1c', '20.2']),
        # Land and buildings
        ('21.3', ['21.1', '21.2']),
        # Other assets
        ('22.5', ['22.1', '22.2', '22.3', '22.4']),
        # Total assets
        ('23', ['12', '13', '14d', '15.7g', '16.4', '17.5', '18.6', '19.6d', '20.3', '21.3', '22.5']),
        # Total assets less provisions
        ('25', ['23', '24']),  # Note: 24 is subtracted
    ]
    
    for total_code, component_codes in calculation_order:
        item = items.get(total_code)
        if not item:
            continue
        
        # Calculate for each currency
        for currency in ['hkd', 'usd', 'other', 'total']:
            total = Decimal('0')
            for comp_code in component_codes:
                if comp_code == '24' and total_code == '25':
                    # Provisions are subtracted
                    total -= get_value(comp_code, currency)
                else:
                    total += get_value(comp_code, currency)
            
            # Update the item
            if currency == 'hkd':
                item.amount_hkd = total
            elif currency == 'usd':
                item.amount_usd = total
            elif currency == 'other':
                item.amount_other = total
            else:
                item.amount_total = total
    
    db.session.commit()


@bp.route('/<int:id>/part_ix')
def edit_part_ix(id):
    """Edit Part IX (Country Breakdown)."""
    report = MABS1Report.query.get_or_404(id)
    
    if report.status != 'draft':
        flash('Cannot modify submitted reports!', 'error')
        return redirect(url_for('reports.view_report', id=id))
    
    # Initialize breakdowns if needed
    if report.country_breakdowns.count() == 0:
        initialize_country_breakdowns(id)
    
    breakdowns = report.country_breakdowns.all()
    
    return render_template('reports/part_ix.html', 
                          report=report, 
                          breakdowns=breakdowns,
                          countries=PART_IX_COUNTRIES,
                          categories=PART_IX_CATEGORIES)


@bp.route('/<int:id>/part_ix/edit/<int:breakdown_id>', methods=['GET', 'POST'])
def edit_country_breakdown(id, breakdown_id):
    """Edit a country breakdown entry."""
    report = MABS1Report.query.get_or_404(id)
    breakdown = MABS1CountryBreakdown.query.get_or_404(breakdown_id)
    
    if report.status != 'draft':
        flash('Cannot modify submitted reports!', 'error')
        return redirect(url_for('reports.edit_part_ix', id=id))
    
    form = CountryBreakdownForm(obj=breakdown)
    
    if form.validate_on_submit():
        fields = ['amount_hkd', 'amount_usd', 'amount_other', 'amount_total']
        for field in fields:
            old_val = getattr(breakdown, field)
            new_val = form.data.get(field) or 0
            if Decimal(str(old_val)) != Decimal(str(new_val)):
                log = AdjustmentLog(
                    report_id=id,
                    table_name='country_breakdowns',
                    item_code=f"{breakdown.category}_{breakdown.country}",
                    field_name=field,
                    old_value=old_val,
                    new_value=new_val,
                    adjusted_by='System User'
                )
                db.session.add(log)
        
        breakdown.amount_hkd = form.amount_hkd.data or 0
        breakdown.amount_usd = form.amount_usd.data or 0
        breakdown.amount_other = form.amount_other.data or 0
        breakdown.amount_total = form.amount_total.data or 0
        
        db.session.commit()
        flash('Country breakdown updated successfully!', 'success')
        return redirect(url_for('reports.edit_part_ix', id=id))
    
    return render_template('reports/country_form.html', 
                          form=form, 
                          report=report, 
                          breakdown=breakdown,
                          title='Edit Country Breakdown')


@bp.route('/<int:id>/summary')
def view_summary(id):
    """View report summary."""
    report = MABS1Report.query.get_or_404(id)
    
    # Get all main items
    liabilities_items = report.main_items.filter_by(section='liabilities').order_by(MABS1MainItem.item_code).all()
    assets_items = report.main_items.filter_by(section='assets').order_by(MABS1MainItem.item_code).all()
    
    # Calculate totals
    total_liabilities = sum(item.amount_total for item in liabilities_items if item.item_code == '11')
    total_assets = sum(item.amount_total for item in assets_items if item.item_code == '23')
    total_assets_less_provisions = sum(item.amount_total for item in assets_items if item.item_code == '25')
    
    # Currency breakdown
    liabilities_hkd = sum(item.amount_hkd for item in liabilities_items)
    liabilities_usd = sum(item.amount_usd for item in liabilities_items)
    liabilities_other = sum(item.amount_other for item in liabilities_items)
    
    assets_hkd = sum(item.amount_hkd for item in assets_items)
    assets_usd = sum(item.amount_usd for item in assets_items)
    assets_other = sum(item.amount_other for item in assets_items)
    
    return render_template('reports/summary.html', 
                          report=report,
                          liabilities_items=liabilities_items,
                          assets_items=assets_items,
                          total_liabilities=total_liabilities,
                          total_assets=total_assets,
                          total_assets_less_provisions=total_assets_less_provisions,
                          liabilities_hkd=liabilities_hkd,
                          liabilities_usd=liabilities_usd,
                          liabilities_other=liabilities_other,
                          assets_hkd=assets_hkd,
                          assets_usd=assets_usd,
                          assets_other=assets_other)


@bp.route('/<int:id>/export/excel')
def export_excel(id):
    """Export report to Excel."""
    report = MABS1Report.query.get_or_404(id)
    
    output = generate_mabs1_excel(report)
    
    filename = f"MABS1_{report.institution.institution_code}_{report.report_date.strftime('%Y%m')}.xlsx"
    
    return Response(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        headers={'Content-Disposition': f'attachment; filename={filename}'}
    )


@bp.route('/<int:id>/submit', methods=['GET', 'POST'])
def submit_report(id):
    """Submit report to HKMA."""
    report = MABS1Report.query.get_or_404(id)
    
    if report.status != 'draft':
        flash('This report has already been submitted!', 'error')
        return redirect(url_for('reports.view_report', id=id))
    
    form = SubmitReportForm()
    if form.validate_on_submit():
        report.status = 'submitted'
        report.submitted_at = datetime.utcnow()
        report.submitted_by = form.responsible_person_name.data
        report.chief_accountant_name = form.chief_accountant_name.data
        report.chief_executive_name = form.chief_executive_name.data
        report.responsible_person_name = form.responsible_person_name.data
        report.responsible_person_telephone = form.responsible_person_telephone.data
        db.session.commit()
        flash('Report submitted to HKMA successfully!', 'success')
        return redirect(url_for('reports.view_report', id=id))
    
    return render_template('reports/submit.html', report=report, form=form)


@bp.route('/<int:id>/adjustments')
def view_adjustments(id):
    """View adjustment history for a report."""
    from flask import request
    report = MABS1Report.query.get_or_404(id)
    item_code = request.args.get('item_code', None)
    
    query = AdjustmentLog.query.filter_by(report_id=id)
    if item_code:
        query = query.filter_by(item_code=item_code)
    adjustments = query.order_by(AdjustmentLog.adjusted_at.desc()).all()
    
    return render_template('reports/adjustments.html', report=report, adjustments=adjustments, filter_item_code=item_code)


@bp.route('/drill-down/<int:report_id>/<string:item_code>/<string:currency>')
def drill_down(report_id, item_code, currency):
    """
    Drill down into a report cell to see the underlying source records.
    
    This shows:
    - The SQL query used for aggregation
    - Natural language explanation of the logic
    - All source records that contributed to the cell value
    """
    from app.drill_down import get_source_records, get_aggregation_metadata
    
    report = MABS1Report.query.get_or_404(report_id)
    
    # Get the appropriate item based on the part
    item = None
    item_name = ''
    
    if item_code.startswith('IX.'):
        # Part IX - Country Breakdown
        parts = item_code.split('.')
        if len(parts) >= 3:
            category = parts[1]
            country = parts[2]
            item = MABS1CountryBreakdown.query.filter_by(
                report_id=report_id, category=category, country=country
            ).first()
            item_name = f'Part IX - {category.replace("_", " ").title()} ({country.replace("_", " ").title()})'
    elif item_code.startswith('X.'):
        # Part X - Residency Breakdown
        parts = item_code.split('.')
        if len(parts) >= 3:
            item_code_base = parts[1]
            residency = parts[-1]
            sub_item = parts[2] if len(parts) == 4 else None
            item = MABS1ResidencyBreakdown.query.filter_by(
                report_id=report_id, item_code=item_code_base, 
                residency=residency, sub_item_code=sub_item
            ).first()
            item_name = f'Part X - Item {item_code_base} ({residency.replace("_", " ")})'
    elif item_code.startswith(('III.', 'IV.', 'V.', 'VI.', 'VII.', 'VIII.')):
        # Parts III-VIII - Memorandum Items
        item = MABS1MemorandumItem.query.filter_by(
            report_id=report_id, item_code=item_code
        ).first()
        if item:
            item_name = item.item_name
    else:
        # Parts I-II - Main Items
        item = MABS1MainItem.query.filter_by(
            report_id=report_id, item_code=item_code
        ).first()
        if item:
            item_name = item.item_name
    
    # If item not found, create a mock item for display
    if not item:
        from types import SimpleNamespace
        
        class MockItem(SimpleNamespace):
            def get_calculated_value(self, currency='total'):
                if currency == 'hkd':
                    return self.amount_hkd or 0
                elif currency == 'usd':
                    return self.amount_usd or 0
                elif currency == 'other':
                    return self.amount_other or 0
                else:
                    return self.amount_total or 0
        
        item = MockItem(
            item_code=item_code,
            item_name=item_name or f'Item {item_code}',
            amount_hkd=0, amount_usd=0, amount_other=0, amount_total=0
        )
    
    # Get source records and metadata
    metadata, records, column_info = get_source_records(report_id, item_code, currency)
    
    # Calculate totals
    total_hkd = sum(float(r.hkd_equivalent) for r in records if hasattr(r, 'hkd_equivalent'))
    
    return render_template('reports/drill_down.html',
                          report=report,
                          item=item,
                          item_code=item_code,
                          currency=currency,
                          metadata=metadata,
                          records=records,
                          column_info=column_info,
                          total_hkd=total_hkd)


@bp.route('/api/cell-metadata/<int:report_id>/<string:item_code>')
def cell_metadata_api(report_id, item_code):
    """API endpoint to get aggregation metadata for a cell."""
    from app.drill_down import get_aggregation_metadata
    
    metadata = get_aggregation_metadata(item_code)
    if metadata:
        return jsonify(metadata.to_dict())
    return jsonify({'error': 'No metadata found for this item code'}), 404


@bp.route('/<int:id>/reset-aggregation', methods=['POST'])
def reset_aggregation_web(id):
    """Reset aggregation results via web button."""
    from decimal import Decimal
    
    report = MABS1Report.query.get_or_404(id)
    
    if report.status != 'draft':
        flash('Cannot reset submitted reports!', 'error')
        return redirect(url_for('reports.view_report', id=id))
    
    # Reset main items (Parts I & II)
    main_items = MABS1MainItem.query.filter_by(report_id=id).all()
    for item in main_items:
        item.amount_hkd = Decimal('0')
        item.amount_usd = Decimal('0')
        item.amount_other = Decimal('0')
        item.is_aggregated_from_source = False
        item.is_manually_adjusted = False
        item.aggregation_timestamp = None
    
    # Reset country breakdowns (Part IX)
    country_items = MABS1CountryBreakdown.query.filter_by(report_id=id).all()
    for item in country_items:
        item.amount_hkd = Decimal('0')
        item.amount_usd = Decimal('0')
        item.amount_other = Decimal('0')
        item.amount_total = Decimal('0')
    
    # Clear adjustment logs
    AdjustmentLog.query.filter_by(report_id=id).delete()
    
    db.session.commit()
    
    flash('Aggregation results have been reset. Source data is preserved. You can now re-run aggregation.', 'success')
    return redirect(url_for('reports.view_report', id=id))


@bp.route('/<int:id>/page/1')
def page_parts_i_ii(id):
    """Page 1: Parts I & II - Liabilities and Assets."""
    from flask import request
    from app.models import WorkCollection, WorkCollectionData
    
    report = MABS1Report.query.get_or_404(id)
    collection_id = request.args.get('collection_id', type=int)
    
    # Get all work collections for the sidebar
    work_collections = WorkCollection.query.filter_by(report_id=id).order_by(WorkCollection.created_at.desc()).all()
    
    # If a collection is selected, load data from it
    if collection_id:
        collection = WorkCollection.query.filter_by(id=collection_id, report_id=id).first()
        if collection:
            all_items = _load_main_items_from_collection(collection)
            selected_collection_id = collection_id
        else:
            collection_id = None
            selected_collection_id = None
            if report.main_items.count() == 0:
                initialize_report_items(id)
            all_items = {item.item_code: item for item in report.main_items.all()}
    else:
        selected_collection_id = None
        if report.main_items.count() == 0:
            initialize_report_items(id)
        all_items = {item.item_code: item for item in report.main_items.all()}
    
    return render_template('reports/page_parts_i_ii.html',
                          report=report,
                          all_items=all_items,
                          work_collections=work_collections,
                          selected_collection_id=selected_collection_id)


@bp.route('/<int:id>/page/2')
def page_parts_iii_vi(id):
    """Page 2: Parts III-VI - Memorandum Items."""
    from flask import request
    from app.models import WorkCollection, WorkCollectionData
    
    report = MABS1Report.query.get_or_404(id)
    collection_id = request.args.get('collection_id', type=int)
    
    # Get all work collections for the sidebar
    work_collections = WorkCollection.query.filter_by(report_id=id).order_by(WorkCollection.created_at.desc()).all()
    
    # If a collection is selected, load data from it
    if collection_id:
        collection = WorkCollection.query.filter_by(id=collection_id, report_id=id).first()
        if collection:
            all_items = _load_memorandum_items_from_collection(collection)
            selected_collection_id = collection_id
        else:
            collection_id = None
            selected_collection_id = None
            if report.memorandum_items.count() == 0:
                initialize_memorandum_items(id)
            all_items = {item.item_code: item for item in report.memorandum_items.all()}
    else:
        selected_collection_id = None
        if report.memorandum_items.count() == 0:
            initialize_memorandum_items(id)
        all_items = {item.item_code: item for item in report.memorandum_items.all()}
    
    return render_template('reports/page_parts_iii_vi.html',
                          report=report,
                          all_items=all_items,
                          work_collections=work_collections,
                          selected_collection_id=selected_collection_id)


@bp.route('/<int:id>/page/3')
def page_parts_vii_viii(id):
    """Page 3: Parts VII-VIII - Residential Mortgages and Off-Balance Sheet."""
    from flask import request
    from app.models import WorkCollection
    
    report = MABS1Report.query.get_or_404(id)
    collection_id = request.args.get('collection_id', type=int)
    
    # Get all work collections for the sidebar
    work_collections = WorkCollection.query.filter_by(report_id=id).order_by(WorkCollection.created_at.desc()).all()
    
    # If a collection is selected, load data from it
    if collection_id:
        collection = WorkCollection.query.filter_by(id=collection_id, report_id=id).first()
        if collection:
            all_items = _load_memorandum_items_from_collection(collection)
            selected_collection_id = collection_id
        else:
            collection_id = None
            selected_collection_id = None
            if report.memorandum_items.count() == 0:
                initialize_memorandum_items(id)
            all_items = {item.item_code: item for item in report.memorandum_items.all()}
    else:
        selected_collection_id = None
        if report.memorandum_items.count() == 0:
            initialize_memorandum_items(id)
        all_items = {item.item_code: item for item in report.memorandum_items.all()}
    
    return render_template('reports/page_parts_vii_viii.html',
                          report=report,
                          all_items=all_items,
                          work_collections=work_collections,
                          selected_collection_id=selected_collection_id)


@bp.route('/<int:id>/page/4')
def page_part_ix(id):
    """Page 4: Part IX - Country Breakdown."""
    from flask import request
    from app.models import WorkCollection
    
    report = MABS1Report.query.get_or_404(id)
    collection_id = request.args.get('collection_id', type=int)
    
    # Get all work collections for the sidebar
    work_collections = WorkCollection.query.filter_by(report_id=id).order_by(WorkCollection.created_at.desc()).all()
    
    # If a collection is selected, load data from it
    if collection_id:
        collection = WorkCollection.query.filter_by(id=collection_id, report_id=id).first()
        if collection:
            all_items = _load_main_items_from_collection(collection)
            country_breakdowns = _load_country_breakdowns_from_collection(collection)
            selected_collection_id = collection_id
        else:
            collection_id = None
            selected_collection_id = None
            if report.main_items.count() == 0:
                initialize_report_items(id)
            if report.country_breakdowns.count() == 0:
                initialize_country_breakdowns(id)
            all_items = {item.item_code: item for item in report.main_items.all()}
            country_breakdowns = list(report.country_breakdowns.all())
    else:
        selected_collection_id = None
        if report.main_items.count() == 0:
            initialize_report_items(id)
        if report.country_breakdowns.count() == 0:
            initialize_country_breakdowns(id)
        all_items = {item.item_code: item for item in report.main_items.all()}
        country_breakdowns = list(report.country_breakdowns.all())
    
    return render_template('reports/page_part_ix.html',
                          report=report,
                          all_items=all_items,
                          country_breakdowns=country_breakdowns,
                          work_collections=work_collections,
                          selected_collection_id=selected_collection_id)


@bp.route('/<int:id>/page/5')
def page_part_x(id):
    """Page 5: Part X - Residency Breakdown."""
    from flask import request
    from app.models import WorkCollection
    
    report = MABS1Report.query.get_or_404(id)
    collection_id = request.args.get('collection_id', type=int)
    
    # Get all work collections for the sidebar
    work_collections = WorkCollection.query.filter_by(report_id=id).order_by(WorkCollection.created_at.desc()).all()
    
    # If a collection is selected, load data from it
    if collection_id:
        collection = WorkCollection.query.filter_by(id=collection_id, report_id=id).first()
        if collection:
            all_items = _load_main_items_from_collection(collection)
            residency_breakdowns = _load_residency_breakdowns_from_collection(collection)
            selected_collection_id = collection_id
        else:
            collection_id = None
            selected_collection_id = None
            if report.main_items.count() == 0:
                initialize_report_items(id)
            if report.residency_breakdowns.count() == 0:
                initialize_residency_breakdowns(id)
            all_items = {item.item_code: item for item in report.main_items.all()}
            residency_breakdowns = list(report.residency_breakdowns.all())
    else:
        selected_collection_id = None
        if report.main_items.count() == 0:
            initialize_report_items(id)
        if report.residency_breakdowns.count() == 0:
            initialize_residency_breakdowns(id)
        all_items = {item.item_code: item for item in report.main_items.all()}
        residency_breakdowns = list(report.residency_breakdowns.all())
    
    return render_template('reports/page_part_x.html',
                          report=report,
                          all_items=all_items,
                          residency_breakdowns=residency_breakdowns,
                          work_collections=work_collections,
                          selected_collection_id=selected_collection_id)


@bp.route('/<int:id>/spreadsheet')
def spreadsheet_view(id):
    """Spreadsheet-style view - redirects to Page 1."""
    return page_parts_i_ii(id)


@bp.route('/<int:id>/excel-view')
def excel_view(id):
    """Excel-like view of the MA(BS)1 report (legacy)."""
    return spreadsheet_view(id)


@bp.route('/<int:id>/cell/<string:item_code>/<string:currency>', methods=['POST'])
def update_cell(id, item_code, currency):
    """AJAX endpoint to update a single cell value."""
    from decimal import Decimal
    from datetime import datetime
    
    report = MABS1Report.query.get_or_404(id)
    
    if report.status != 'draft':
        return jsonify({'success': False, 'message': 'Report is not in draft status'})
    
    item = MABS1MainItem.query.filter_by(report_id=id, item_code=item_code).first_or_404()
    
    if item.is_calculated:
        return jsonify({'success': False, 'message': 'Cannot edit calculated totals'})
    
    data = request.get_json()
    new_value = Decimal(str(data.get('value', 0)))
    
    # Get old value
    old_value = getattr(item, f'amount_{currency}', Decimal('0')) or Decimal('0')
    
    # Only update if value changed
    if old_value != new_value:
        # Log the adjustment
        log = AdjustmentLog(
            report_id=id,
            table_name='main_items',
            item_code=item_code,
            field_name=f'amount_{currency}',
            old_value=old_value,
            new_value=new_value,
            adjusted_by='System User',
            adjustment_reason='Manual edit via Excel view'
        )
        db.session.add(log)
        
        # Update the item
        setattr(item, f'amount_{currency}', new_value)
        item.is_manually_adjusted = True
        item.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        # Recalculate totals
        recalculate_totals(id)
    
    return jsonify({'success': True})


@bp.route('/<int:id>/cell-part9/<string:category>/<string:country>', methods=['POST'])
def update_cell_part9(id, category, country):
    """AJAX endpoint to update a Part IX country breakdown cell."""
    from decimal import Decimal
    from datetime import datetime
    
    report = MABS1Report.query.get_or_404(id)
    
    if report.status != 'draft':
        return jsonify({'success': False, 'message': 'Report is not in draft status'})
    
    breakdown = MABS1CountryBreakdown.query.filter_by(
        report_id=id, category=category, country=country
    ).first_or_404()
    
    data = request.get_json()
    new_value = Decimal(str(data.get('value', 0)))
    
    # Get old value
    old_value = breakdown.amount_total or Decimal('0')
    
    # Only update if value changed
    if old_value != new_value:
        # Log the adjustment
        log = AdjustmentLog(
            report_id=id,
            table_name='country_breakdowns',
            item_code=f'IX.{category}.{country}',
            field_name='amount_total',
            old_value=old_value,
            new_value=new_value,
            adjusted_by='System User',
            adjustment_reason='Manual edit via Excel view'
        )
        db.session.add(log)
        
        # Update the breakdown
        breakdown.amount_total = new_value
        breakdown.amount_hkd = new_value
        breakdown.updated_at = datetime.utcnow()
        
        db.session.commit()
    
    return jsonify({'success': True})


@bp.route('/<int:id>/cell-memo/<path:item_code>/<string:currency>', methods=['POST'])
def update_cell_memo(id, item_code, currency):
    """AJAX endpoint to update a memorandum item cell (Parts III-VIII)."""
    from decimal import Decimal
    from datetime import datetime
    
    report = MABS1Report.query.get_or_404(id)
    
    if report.status != 'draft':
        return jsonify({'success': False, 'message': 'Report is not in draft status'})
    
    item = MABS1MemorandumItem.query.filter_by(
        report_id=id, item_code=item_code
    ).first_or_404()
    
    data = request.get_json()
    new_value = Decimal(str(data.get('value', 0)))
    
    # Get old value
    old_value = getattr(item, f'amount_{currency}', Decimal('0')) or Decimal('0')
    
    # Only update if value changed
    if old_value != new_value:
        # Log the adjustment
        log = AdjustmentLog(
            report_id=id,
            table_name='memorandum_items',
            item_code=item_code,
            field_name=f'amount_{currency}',
            old_value=old_value,
            new_value=new_value,
            adjusted_by='System User',
            adjustment_reason='Manual edit via Excel view'
        )
        db.session.add(log)
        
        # Update the item
        setattr(item, f'amount_{currency}', new_value)
        item.is_manually_adjusted = True
        item.updated_at = datetime.utcnow()
        
        db.session.commit()
    
    return jsonify({'success': True})


@bp.route('/<int:id>/cell-part10/<string:item_code>/<string:residency>', methods=['POST'])
def update_cell_part10(id, item_code, residency):
    """AJAX endpoint to update a Part X residency breakdown cell."""
    from decimal import Decimal
    from datetime import datetime
    
    report = MABS1Report.query.get_or_404(id)
    
    if report.status != 'draft':
        return jsonify({'success': False, 'message': 'Report is not in draft status'})
    
    data = request.get_json()
    sub_item = data.get('sub_item') or None
    
    breakdown = MABS1ResidencyBreakdown.query.filter_by(
        report_id=id, item_code=item_code, residency=residency, sub_item_code=sub_item
    ).first_or_404()
    
    new_value = Decimal(str(data.get('value', 0)))
    
    # Get old value
    old_value = breakdown.amount_total or Decimal('0')
    
    # Only update if value changed
    if old_value != new_value:
        # Log the adjustment
        cell_ref = f'X.{item_code}'
        if sub_item:
            cell_ref += f'.{sub_item}'
        cell_ref += f'.{residency}'
        
        log = AdjustmentLog(
            report_id=id,
            table_name='residency_breakdowns',
            item_code=cell_ref,
            field_name='amount_total',
            old_value=old_value,
            new_value=new_value,
            adjusted_by='System User',
            adjustment_reason='Manual edit via Excel view'
        )
        db.session.add(log)
        
        # Update the breakdown
        breakdown.amount_total = new_value
        breakdown.amount_hkd = new_value
        breakdown.updated_at = datetime.utcnow()
        
        db.session.commit()
    
    return jsonify({'success': True})


@bp.route('/<int:report_id>/adjust/<string:item_code>', methods=['GET', 'POST'])
@bp.route('/<int:report_id>/adjust/<string:item_code>/<string:currency>', methods=['GET', 'POST'])
def adjust_cell(report_id, item_code, currency='hkd'):
    """Page to adjust a cell value with proper form and recalculation."""
    from app.aggregation_engine import MABS1AggregationEngine
    
    report = MABS1Report.query.get_or_404(report_id)
    
    if report.status != 'draft':
        flash('Report is not in draft status', 'error')
        return redirect(url_for('reports.view_report', id=report_id))
    
    # Determine item type and fetch appropriate item
    item = None
    item_type = 'Unknown'
    item_name = ''
    residency = None
    
    if item_code.startswith('IX.'):
        # Part IX - Country Breakdown
        parts = item_code.split('.')
        if len(parts) >= 3:
            category = parts[1]
            country = parts[2]
            item = MABS1CountryBreakdown.query.filter_by(
                report_id=report_id, category=category, country=country
            ).first()
            item_type = 'Part IX - Country Breakdown'
            item_name = f'{category.replace("_", " ").title()} ({country.replace("_", " ").title()})'
    elif item_code.startswith('X.'):
        # Part X - Residency Breakdown
        parts = item_code.split('.')
        if len(parts) >= 3:
            # Parts are: ['X', '6', '1', 'hk_residents'] for 'X.6.1.hk_residents'
            # or ['X', '19', '2b', '1', 'hk_residents'] for 'X.19.2b.1.hk_residents'
            residency = parts[-1]
            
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
            
            item = MABS1ResidencyBreakdown.query.filter_by(
                report_id=report_id, item_code=base_item, 
                residency=residency, sub_item_code=sub_item
            ).first()
            item_type = 'Part X - Residency Breakdown'
            item_name = f'Item {base_item} ({residency.replace("_", "")})'
    elif item_code.startswith(('III.', 'IV.', 'V.', 'VI.', 'VII.', 'VIII.')):
        # Parts III-VIII - Memorandum Items
        item = MABS1MemorandumItem.query.filter_by(
            report_id=report_id, item_code=item_code
        ).first()
        item_type = f'Part {item_code.split(".")[0]} - Memorandum'
        if item:
            item_name = item.item_name
    else:
        # Parts I-II - Main Items
        item = MABS1MainItem.query.filter_by(
            report_id=report_id, item_code=item_code
        ).first()
        item_type = 'Parts I-II - Main Item'
        if item:
            item_name = item.item_name
    
    # If item not found, create it
    if not item:
        flash(f'Item {item_code} not found', 'error')
        return redirect(url_for('reports.view_report', id=report_id))
    
    # Get adjustment history
    adjustment_logs = AdjustmentLog.query.filter_by(
        report_id=report_id, item_code=item_code
    ).order_by(AdjustmentLog.adjusted_at.desc()).all()
    
    if request.method == 'POST':
        try:
            # Get new value from form - only update the target currency
            field_name = f'amount_{currency}'
            new_value = Decimal(str(request.form.get('new_value', 0)))
            
            # Get old value
            old_value = getattr(item, field_name, Decimal('0')) or Decimal('0')
            
            if old_value != new_value:
                # Log the adjustment
                _log_adjustment(report_id, item_code, field_name, old_value, new_value)
                
                # Update the value
                setattr(item, field_name, new_value)
                item.is_manually_adjusted = True
                
                # Update total for items that have it
                if hasattr(item, 'amount_total'):
                    hkd = getattr(item, 'amount_hkd', Decimal('0')) or Decimal('0')
                    usd = getattr(item, 'amount_usd', Decimal('0')) or Decimal('0')
                    other = getattr(item, 'amount_other', Decimal('0')) or Decimal('0')
                    item.amount_total = hkd + usd + other
                
                db.session.commit()
                
                # Recalculate all derived values
                engine = MABS1AggregationEngine(report_id)
                engine.aggregate_all()
                
                flash(f'{currency.upper()} value updated successfully. All calculated fields have been recalculated.', 'success')
            else:
                flash('No changes were made.', 'info')
                
            return redirect(url_for('reports.adjust_cell', report_id=report_id, item_code=item_code, currency=currency))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating value: {str(e)}', 'error')
                
            return redirect(url_for('reports.adjust_cell', report_id=report_id, item_code=item_code))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating value: {str(e)}', 'error')
    
    # Prepare current values for display
    if item_code.startswith('IX.'):
        current_values = {
            'hkd': item.amount_hkd or Decimal('0'),
            'usd': item.amount_usd or Decimal('0'),
            'other': item.amount_other or Decimal('0'),
            'total': item.amount_total or Decimal('0')
        }
    elif item_code.startswith('X.'):
        current_values = {
            'hkd': item.amount_hkd or Decimal('0'),
            'usd': item.amount_usd or Decimal('0'),
            'other': item.amount_other or Decimal('0'),
            'total': item.amount_total or Decimal('0')
        }
    elif item_code.startswith(('III.', 'IV.', 'V.', 'VI.', 'VII.', 'VIII.')):
        current_values = {
            'hkd': item.amount_hkd or Decimal('0'),
            'usd': item.amount_usd or Decimal('0'),
            'other': item.amount_other or Decimal('0'),
            'total': item.amount_total or Decimal('0')
        }
    else:
        current_values = {
            'hkd': item.amount_hkd or Decimal('0'),
            'usd': item.amount_usd or Decimal('0'),
            'other': item.amount_other or Decimal('0'),
            'total': item.amount_total or Decimal('0')
        }
    
    return render_template('reports/adjust_cell.html',
                          report=report,
                          item=item,
                          item_code=item_code,
                          item_name=item_name,
                          item_type=item_type,
                          residency=residency,
                          currency=currency,
                          current_values=current_values,
                          adjustment_logs=adjustment_logs)


def _log_adjustment(report_id, item_code, field_name, old_value, new_value, table_name='adjustments'):
    """Helper function to log an adjustment."""
    log = AdjustmentLog(
        report_id=report_id,
        table_name=table_name,
        item_code=item_code,
        field_name=field_name,
        old_value=old_value,
        new_value=new_value,
        adjusted_by='System User',
        reason='Manual adjustment via adjustment page'
    )
    db.session.add(log)
