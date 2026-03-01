"""WTForms for HKMA Regulatory Reporting - MA(BS)1."""
from flask_wtf import FlaskForm
from wtforms import (
    StringField, DecimalField, DateField, SelectField, TextAreaField,
    HiddenField, SubmitField, BooleanField
)
from wtforms.validators import DataRequired, NumberRange, Optional


class InstitutionForm(FlaskForm):
    """Form for creating/editing institutions."""
    name = StringField('Institution Name', validators=[DataRequired()])
    institution_code = StringField('Institution Code', validators=[DataRequired()])
    submit = SubmitField('Save')


class ReportForm(FlaskForm):
    """Form for creating new reports."""
    institution_id = SelectField('Institution', coerce=int, validators=[DataRequired()])
    report_date = DateField('Report Date (End of Month)', validators=[DataRequired()], format='%Y-%m-%d')
    parts_i_to_viii_reported = BooleanField('Report Parts I to VIII', default=True)
    parts_ix_to_x_reported = BooleanField('Report Parts IX to X', default=True)
    submit = SubmitField('Create Report')


class MainItemForm(FlaskForm):
    """Form for entering Main Items (Parts I-II)."""
    item_id = HiddenField('Item ID')
    item_code = HiddenField('Item Code')
    item_name = HiddenField('Item Name')
    
    amount_hkd = DecimalField('HK$', 
                               validators=[Optional(), NumberRange(min=0)],
                               places=2, default=0)
    amount_usd = DecimalField('US$', 
                               validators=[Optional(), NumberRange(min=0)],
                               places=2, default=0)
    amount_other = DecimalField('Other Currencies', 
                                 validators=[Optional(), NumberRange(min=0)],
                                 places=2, default=0)
    # Note: amount_total is always calculated as sum of currencies
    
    submit = SubmitField('Save')


class MemorandumItemForm(FlaskForm):
    """Form for entering Memorandum Items (Parts III-VI)."""
    item_id = HiddenField('Item ID')
    part_number = HiddenField('Part Number')
    item_code = HiddenField('Item Code')
    item_name = HiddenField('Item Name')
    
    amount_hkd = DecimalField('HK$', 
                               validators=[Optional(), NumberRange(min=0)],
                               places=2, default=0)
    amount_usd = DecimalField('US$', 
                               validators=[Optional(), NumberRange(min=0)],
                               places=2, default=0)
    amount_other = DecimalField('Other Currencies', 
                                 validators=[Optional(), NumberRange(min=0)],
                                 places=2, default=0)
    amount_total = DecimalField('Total (HK$ equiv)', 
                                 validators=[Optional(), NumberRange(min=0)],
                                 places=2, default=0)
    
    submit = SubmitField('Save')


class CountryBreakdownForm(FlaskForm):
    """Form for Part IX: Country Breakdown."""
    breakdown_id = HiddenField('Breakdown ID')
    
    category = SelectField('Category', choices=[
        ('liabilities_to_banks', 'Liabilities to banks outside Hong Kong'),
        ('liabilities_to_non_banks', 'Liabilities to non-bank customers outside Hong Kong'),
        ('claims_on_banks', 'Claims on banks outside Hong Kong'),
        ('claims_on_non_banks', 'Claims on non-bank customers outside Hong Kong'),
    ], validators=[DataRequired()])
    
    country = SelectField('Country/Jurisdiction', choices=[
        ('mainland_china', 'Mainland China'),
        ('japan', 'Japan'),
        ('united_states', 'United States'),
        ('united_kingdom', 'United Kingdom'),
        ('all_other', 'All other countries/jurisdictions'),
    ], validators=[DataRequired()])
    
    amount_hkd = DecimalField('HK$', 
                               validators=[Optional(), NumberRange(min=0)],
                               places=2, default=0)
    amount_usd = DecimalField('US$', 
                               validators=[Optional(), NumberRange(min=0)],
                               places=2, default=0)
    amount_other = DecimalField('Other Currencies', 
                                 validators=[Optional(), NumberRange(min=0)],
                                 places=2, default=0)
    amount_total = DecimalField('Total (HK$ equiv)', 
                                 validators=[Optional(), NumberRange(min=0)],
                                 places=2, default=0)
    
    submit = SubmitField('Save')


class ResidencyBreakdownForm(FlaskForm):
    """Form for Part X: Residency Breakdown."""
    breakdown_id = HiddenField('Breakdown ID')
    item_code = HiddenField('Item Code')
    sub_item_code = HiddenField('Sub Item Code', validators=[Optional()])
    
    residency = SelectField('Residency', choices=[
        ('hk_residents', 'Hong Kong residents'),
        ('non_hk_residents', 'non-Hong Kong residents'),
    ], validators=[DataRequired()])
    
    amount_hkd = DecimalField('HK$', 
                               validators=[Optional(), NumberRange(min=0)],
                               places=2, default=0)
    amount_usd = DecimalField('US$', 
                               validators=[Optional(), NumberRange(min=0)],
                               places=2, default=0)
    amount_other = DecimalField('Other Currencies', 
                                 validators=[Optional(), NumberRange(min=0)],
                                 places=2, default=0)
    amount_total = DecimalField('Total (HK$ equiv)', 
                                 validators=[Optional(), NumberRange(min=0)],
                                 places=2, default=0)
    
    submit = SubmitField('Save')


class SubmitReportForm(FlaskForm):
    """Form for submitting reports."""
    chief_accountant_name = StringField('Chief Accountant Name', validators=[DataRequired()])
    chief_executive_name = StringField('Chief Executive Name', validators=[DataRequired()])
    responsible_person_name = StringField('Responsible Person Name', validators=[DataRequired()])
    responsible_person_telephone = StringField('Telephone Number', validators=[DataRequired()])
    confirmation = BooleanField('I confirm that this return is, to the best of my knowledge and belief, correct', 
                                 validators=[DataRequired()])
    submit = SubmitField('Submit to HKMA')


class AdjustmentReasonForm(FlaskForm):
    """Form for recording adjustment reasons."""
    reason = TextAreaField('Reason for Adjustment', validators=[DataRequired()])
    submit = SubmitField('Confirm Adjustment')
