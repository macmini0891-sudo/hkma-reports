"""Main routes."""
from flask import render_template, redirect, url_for, flash, request
from app.main import bp
from app import db
from app.models import Institution, MABS1Report, AdjustmentLog
from app.forms import InstitutionForm, ReportForm
from datetime import datetime, date


@bp.route('/')
def index():
    """Home page showing dashboard."""
    # Statistics for dashboard
    total_institutions = Institution.query.count()
    total_reports = MABS1Report.query.count()
    draft_reports = MABS1Report.query.filter_by(status='draft').count()
    submitted_reports = MABS1Report.query.filter_by(status='submitted').count()
    
    # Recent reports
    recent_reports = MABS1Report.query.order_by(MABS1Report.created_at.desc()).limit(5).all()
    
    return render_template('index.html',
                          total_institutions=total_institutions,
                          total_reports=total_reports,
                          draft_reports=draft_reports,
                          submitted_reports=submitted_reports,
                          recent_reports=recent_reports)


@bp.route('/institutions')
def institutions():
    """List all institutions."""
    institutions = Institution.query.all()
    return render_template('institutions.html', institutions=institutions)


@bp.route('/institutions/add', methods=['GET', 'POST'])
def add_institution():
    """Add a new institution."""
    form = InstitutionForm()
    if form.validate_on_submit():
        institution = Institution(
            name=form.name.data,
            institution_code=form.institution_code.data
        )
        db.session.add(institution)
        db.session.commit()
        flash(f'Institution {institution.name} added successfully!', 'success')
        return redirect(url_for('main.institutions'))
    return render_template('institution_form.html', form=form, title='Add Institution')


@bp.route('/institutions/<int:id>/edit', methods=['GET', 'POST'])
def edit_institution(id):
    """Edit an institution."""
    institution = Institution.query.get_or_404(id)
    form = InstitutionForm(obj=institution)
    if form.validate_on_submit():
        institution.name = form.name.data
        institution.institution_code = form.institution_code.data
        db.session.commit()
        flash(f'Institution {institution.name} updated successfully!', 'success')
        return redirect(url_for('main.institutions'))
    return render_template('institution_form.html', form=form, title='Edit Institution')


@bp.route('/reports')
def reports():
    """List all reports."""
    status_filter = request.args.get('status', None)
    query = MABS1Report.query
    if status_filter:
        query = query.filter_by(status=status_filter)
    reports = query.order_by(MABS1Report.report_date.desc()).all()
    return render_template('reports.html', reports=reports, status_filter=status_filter)


@bp.route('/reports/create', methods=['GET', 'POST'])
def create_report():
    """Create a new MA(BS)1 report."""
    form = ReportForm()
    form.institution_id.choices = [(i.id, f"{i.institution_code} - {i.name}") 
                                   for i in Institution.query.all()]
    
    if form.validate_on_submit():
        # Check if report already exists for this month
        existing = MABS1Report.query.filter_by(
            institution_id=form.institution_id.data,
            report_date=form.report_date.data
        ).first()
        
        if existing:
            flash('A report already exists for this institution and month!', 'error')
            return redirect(url_for('main.create_report'))
        
        report = MABS1Report(
            institution_id=form.institution_id.data,
            report_date=form.report_date.data,
            status='draft'
        )
        db.session.add(report)
        db.session.commit()
        flash('Report created successfully!', 'success')
        return redirect(url_for('reports.view_report', id=report.id))
    
    return render_template('create_report.html', form=form)


@bp.route('/adjustments')
def adjustments():
    """View all adjustment history across all reports."""
    item_code = request.args.get('item_code', None)
    report_id = request.args.get('report_id', None)
    
    query = AdjustmentLog.query
    
    if item_code:
        query = query.filter_by(item_code=item_code)
    if report_id:
        query = query.filter_by(report_id=report_id)
    
    adjustments = query.order_by(AdjustmentLog.adjusted_at.desc()).all()
    
    # Get all reports for filter dropdown
    reports = MABS1Report.query.order_by(MABS1Report.report_date.desc()).all()
    
    return render_template('adjustments.html', 
                          adjustments=adjustments, 
                          reports=reports,
                          filter_item_code=item_code,
                          filter_report_id=int(report_id) if report_id else None)
