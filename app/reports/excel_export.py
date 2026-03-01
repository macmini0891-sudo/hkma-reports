"""Excel export functionality for MA(BS)1 reports."""
import io
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from openpyxl.utils import get_column_letter
from app.mabs1_structure import MEMORANDUM_ITEMS


def generate_mabs1_excel(report):
    """Generate Excel workbook matching HKMA MA(BS)1 format."""
    wb = Workbook()
    
    # Remove default sheet
    wb.remove(wb.active)
    
    # Create Cover Sheet
    ws_cover = wb.create_sheet("Cover")
    _create_cover_sheet(ws_cover, report)
    
    # Create Parts I-II Sheet (Main Items)
    ws_main = wb.create_sheet("Parts I-II")
    _create_main_sheet(ws_main, report)
    
    # Create Parts III-VIII Sheet (Memorandum Items)
    ws_memo = wb.create_sheet("Parts III-VIII")
    _create_memorandum_sheet(ws_memo, report)
    
    # Create Part IX Sheet (Country Breakdown)
    ws_part_ix = wb.create_sheet("Part IX")
    _create_part_ix_sheet(ws_part_ix, report)
    
    # Save to buffer
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    
    return output


def _create_cover_sheet(ws, report):
    """Create cover sheet with report metadata."""
    # Styles
    title_font = Font(bold=True, size=16)
    header_font = Font(bold=True, size=12)
    
    # Title
    ws['A1'] = 'MA(BS)1 - Return of Assets and Liabilities'
    ws['A1'].font = title_font
    
    ws['A3'] = 'HONG KONG MONETARY AUTHORITY'
    ws['A3'].font = header_font
    
    ws['A5'] = 'Institution Information'
    ws['A5'].font = header_font
    
    ws['A6'] = 'Institution Name:'
    ws['B6'] = report.institution.name
    ws['A7'] = 'Institution Code:'
    ws['B7'] = report.institution.institution_code
    
    ws['A9'] = 'Report Information'
    ws['A9'].font = header_font
    
    ws['A10'] = 'Report Date (as at end of month):'
    ws['B10'] = report.report_date.strftime('%Y-%m-%d')
    ws['A11'] = 'Status:'
    ws['B11'] = report.status.upper()
    
    if report.submitted_at:
        ws['A13'] = 'Certification'
        ws['A13'].font = header_font
        ws['A14'] = 'Chief Accountant:'
        ws['B14'] = report.chief_accountant_name
        ws['A15'] = 'Chief Executive:'
        ws['B15'] = report.chief_executive_name
        ws['A16'] = 'Responsible Person:'
        ws['B16'] = report.responsible_person_name
        ws['A17'] = 'Telephone:'
        ws['B17'] = report.responsible_person_telephone
        ws['A18'] = 'Submitted At:'
        ws['B18'] = report.submitted_at.strftime('%Y-%m-%d %H:%M:%S')
    
    # Column widths
    ws.column_dimensions['A'].width = 35
    ws.column_dimensions['B'].width = 50


def _create_main_sheet(ws, report):
    """Create Parts I & II sheet matching HKMA format."""
    # Headers
    headers = ['Item', 'Description', 'HK$', 'US$', 'Other Currencies', 'Total (HK$ equiv)']
    ws.append(headers)
    
    # Style header
    header_fill = PatternFill(start_color='003366', end_color='003366', fill_type='solid')
    header_font = Font(bold=True, color='FFFFFF')
    
    for col_num, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_num)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center')
    
    # Part I: LIABILITIES
    ws.append(['', 'I. LIABILITIES', '', '', '', ''])
    ws['B2'].font = Font(bold=True, size=12)
    
    row = 3
    liabilities_items = report.main_items.filter_by(section='liabilities').order_by('item_code').all()
    for item in liabilities_items:
        ws.append([
            item.item_code,
            item.item_name,
            float(item.amount_hkd) if item.amount_hkd else 0,
            float(item.amount_usd) if item.amount_usd else 0,
            float(item.amount_other) if item.amount_other else 0,
            float(item.amount_total) if item.amount_total else 0
        ])
        
        # Style total rows
        if item.item_code in ['1.4', '6.4', '7.4', '8.5', '9.3', '10.4', '11']:
            for col in range(1, 7):
                cell = ws.cell(row=row, column=col)
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color='E6F2FF', end_color='E6F2FF', fill_type='solid')
        
        row += 1
    
    # Part II: ASSETS
    ws.append(['', '', '', '', '', ''])
    row += 1
    ws.append(['', 'II. ASSETS', '', '', '', ''])
    ws[f'B{row}'].font = Font(bold=True, size=12)
    row += 1
    
    assets_items = report.main_items.filter_by(section='assets').order_by('item_code').all()
    for item in assets_items:
        ws.append([
            item.item_code,
            item.item_name,
            float(item.amount_hkd) if item.amount_hkd else 0,
            float(item.amount_usd) if item.amount_usd else 0,
            float(item.amount_other) if item.amount_other else 0,
            float(item.amount_total) if item.amount_total else 0
        ])
        
        # Style total rows
        if item.item_code in ['14d', '15.7g', '16.4', '17.5', '18.6', '19.6d', '20.3', '21.3', '22.5', '23', '25']:
            for col in range(1, 7):
                cell = ws.cell(row=row, column=col)
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color='E6F2FF', end_color='E6F2FF', fill_type='solid')
        
        # Grand total row
        if item.item_code == '25':
            for col in range(1, 7):
                cell = ws.cell(row=row, column=col)
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color='003366', end_color='003366', fill_type='solid')
                cell.font = Font(bold=True, color='FFFFFF')
        
        row += 1
    
    # Column widths
    ws.column_dimensions['A'].width = 10
    ws.column_dimensions['B'].width = 70
    ws.column_dimensions['C'].width = 18
    ws.column_dimensions['D'].width = 18
    ws.column_dimensions['E'].width = 18
    ws.column_dimensions['F'].width = 20
    
    # Number format for currency columns
    for row_num in range(2, row):
        for col_num in range(3, 7):  # Columns C-F
            cell = ws.cell(row=row_num, column=col_num)
            cell.number_format = '#,##0.00'
            cell.alignment = Alignment(horizontal='right')


def _create_memorandum_sheet(ws, report):
    """Create Parts III-VIII sheet (Memorandum Items)."""
    # Headers
    headers = ['Part', 'Item', 'Description', 'HK$', 'US$', 'Other Currencies', 'Total (HK$ equiv)']
    ws.append(headers)
    
    # Style header
    header_fill = PatternFill(start_color='003366', end_color='003366', fill_type='solid')
    header_font = Font(bold=True, color='FFFFFF')
    
    for col_num, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_num)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center')
    
    row = 2
    
    # Loop through all memorandum parts
    for part_code, part_data in MEMORANDUM_ITEMS.items():
        # Add part title row
        title_text = part_data['title']
        if part_data.get('subtitle'):
            title_text += f"\n{part_data['subtitle']}"
        
        ws.append([part_code, '', title_text, '', '', '', ''])
        ws.merge_cells(f'C{row}:G{row}')
        ws[f'A{row}'].font = Font(bold=True, size=12)
        ws[f'A{row}'].fill = PatternFill(start_color='E6F2FF', end_color='E6F2FF', fill_type='solid')
        ws[f'C{row}'].font = Font(bold=True, size=11)
        ws[f'C{row}'].fill = PatternFill(start_color='E6F2FF', end_color='E6F2FF', fill_type='solid')
        row += 1
        
        # Add items for this part
        for item in part_data['items']:
            # For now, we use placeholder values (0) since we don't have the data model yet
            # In the future, this would pull from the database
            ws.append([
                '',
                item['code'],
                item['name'],
                0,  # HK$
                0,  # US$
                0,  # Other
                0   # Total
            ])
            
            # Style total rows
            if item['code'] in ['IV.a.5', 'IV.b.5', 'V.a.4', 'V.b.4', 'V.c.4', 'V.d.4', 'VII.c', 'VIII.l']:
                for col in range(1, 8):
                    cell = ws.cell(row=row, column=col)
                    cell.font = Font(bold=True)
                    cell.fill = PatternFill(start_color='E6F2FF', end_color='E6F2FF', fill_type='solid')
            
            row += 1
        
        # Add empty row between parts
        ws.append(['', '', '', '', '', '', ''])
        row += 1
    
    # Column widths
    ws.column_dimensions['A'].width = 8
    ws.column_dimensions['B'].width = 12
    ws.column_dimensions['C'].width = 65
    ws.column_dimensions['D'].width = 18
    ws.column_dimensions['E'].width = 18
    ws.column_dimensions['F'].width = 18
    ws.column_dimensions['G'].width = 20
    
    # Number format for currency columns
    for row_num in range(2, row):
        for col_num in range(4, 8):  # Columns D-G
            cell = ws.cell(row=row_num, column=col_num)
            cell.number_format = '#,##0.00'
            cell.alignment = Alignment(horizontal='right')


def _create_part_ix_sheet(ws, report):
    """Create Part IX sheet (Country Breakdown)."""
    # Headers
    headers = ['Category', 'Country/Jurisdiction', 'HK$', 'US$', 'Other Currencies', 'Total (HK$ equiv)']
    ws.append(headers)
    
    # Style header
    header_fill = PatternFill(start_color='003366', end_color='003366', fill_type='solid')
    header_font = Font(bold=True, color='FFFFFF')
    
    for col_num, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_num)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center')
    
    # Data
    categories = [
        ('liabilities_to_banks', 'Liabilities to banks outside Hong Kong'),
        ('liabilities_to_non_banks', 'Liabilities to non-bank customers outside Hong Kong'),
        ('claims_on_banks', 'Claims on banks outside Hong Kong'),
        ('claims_on_non_banks', 'Claims on non-bank customers outside Hong Kong'),
    ]
    
    countries = [
        ('mainland_china', 'Mainland China'),
        ('japan', 'Japan'),
        ('united_states', 'United States'),
        ('united_kingdom', 'United Kingdom'),
        ('all_other', 'All other countries/jurisdictions'),
    ]
    
    row = 2
    for cat_code, cat_name in categories:
        ws.append(['', cat_name, '', '', '', ''])
        ws.merge_cells(f'B{row}:F{row}')
        ws[f'B{row}'].font = Font(bold=True, size=11)
        ws[f'B{row}'].fill = PatternFill(start_color='E6F2FF', end_color='E6F2FF', fill_type='solid')
        row += 1
        
        for country_code, country_name in countries:
            bd = report.country_breakdowns.filter_by(category=cat_code, country=country_code).first()
            if bd:
                ws.append([
                    '',
                    country_name,
                    float(bd.amount_hkd) if bd.amount_hkd else 0,
                    float(bd.amount_usd) if bd.amount_usd else 0,
                    float(bd.amount_other) if bd.amount_other else 0,
                    float(bd.amount_total) if bd.amount_total else 0
                ])
            else:
                ws.append(['', country_name, 0, 0, 0, 0])
            row += 1
        
        # Add empty row between categories
        ws.append(['', '', '', '', '', ''])
        row += 1
    
    # Column widths
    ws.column_dimensions['A'].width = 5
    ws.column_dimensions['B'].width = 45
    ws.column_dimensions['C'].width = 18
    ws.column_dimensions['D'].width = 18
    ws.column_dimensions['E'].width = 18
    ws.column_dimensions['F'].width = 20
    
    # Number format for currency columns
    for row_num in range(2, row):
        for col_num in range(3, 7):  # Columns C-F
            cell = ws.cell(row=row_num, column=col_num)
            cell.number_format = '#,##0.00'
            cell.alignment = Alignment(horizontal='right')


def generate_mabs1_summary(report):
    """Generate summary data for report overview."""
    summary = {
        'liabilities': {
            'by_currency': {'hkd': 0, 'usd': 0, 'other': 0},
            'total': 0,
            'key_items': {}
        },
        'assets': {
            'by_currency': {'hkd': 0, 'usd': 0, 'other': 0},
            'total': 0,
            'key_items': {}
        }
    }
    
    # Liabilities summary
    for item in report.main_items.filter_by(section='liabilities'):
        summary['liabilities']['by_currency']['hkd'] += float(item.amount_hkd or 0)
        summary['liabilities']['by_currency']['usd'] += float(item.amount_usd or 0)
        summary['liabilities']['by_currency']['other'] += float(item.amount_other or 0)
        
        # Key items
        if item.item_code in ['6.4', '8.5', '11']:
            summary['liabilities']['key_items'][item.item_code] = {
                'name': item.item_name,
                'total': float(item.amount_total or 0)
            }
    
    # Assets summary
    for item in report.main_items.filter_by(section='assets'):
        summary['assets']['by_currency']['hkd'] += float(item.amount_hkd or 0)
        summary['assets']['by_currency']['usd'] += float(item.amount_usd or 0)
        summary['assets']['by_currency']['other'] += float(item.amount_other or 0)
        
        # Key items
        if item.item_code in ['15.7g', '17.5', '23', '25']:
            summary['assets']['key_items'][item.item_code] = {
                'name': item.item_name,
                'total': float(item.amount_total or 0)
            }
    
    return summary
