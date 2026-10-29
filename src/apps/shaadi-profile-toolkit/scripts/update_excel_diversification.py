import json
import os
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

BASE_DIR = '/home/upc/every_thing_claude'
DATA_FILE = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit/data/candidates_150_elite_33_gunas.json')
OUT_XLSX = os.path.join(BASE_DIR, 'Shaadi_150_Elite_33_Gunas_Curation.xlsx')
DOCS_XLSX = os.path.join('/home/upc/Documents', 'Shaadi_150_Elite_33_Gunas_Curation.xlsx')

with open(DATA_FILE, 'r', encoding='utf-8') as f:
    candidates = json.load(f)

def is_high_salary(inc):
    s = str(inc).lower()
    return any(k in s for k in ['10 lakh', '15 lakh', '20 lakh', '30 lakh', '50 lakh', '75 lakh', 'crore', '$', '£', '€'])

wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Elite 150 - 33 Gunas"

headers = [
    "#", "Profile ID", "Candidate Name", "Gunas Score", "Celestial Tier",
    "Career Sector", "Income Tier", "Annual Income", "Occupation", "Employer",
    "Education", "College", "Age", "Height", "Mother Tongue",
    "Caste / Community", "Nakshatra", "City", "State", "Managed By",
    "Outreach Status", "Shaadi Profile URL"
]

header_fill = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
header_font = Font(name="Calibri", size=11, bold=True, color="F59E0B")
center_align = Alignment(horizontal="center", vertical="center")
left_align = Alignment(horizontal="left", vertical="center")
thin_border = Border(
    left=Side(style='thin', color='CBD5E1'),
    right=Side(style='thin', color='CBD5E1'),
    top=Side(style='thin', color='CBD5E1'),
    bottom=Side(style='thin', color='CBD5E1')
)

ws.append(headers)
for col_idx in range(1, len(headers) + 1):
    cell = ws.cell(row=1, column=col_idx)
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = center_align

contacted_fill = PatternFill(start_color="ECFDF5", end_color="ECFDF5", fill_type="solid")
tech_fill = PatternFill(start_color="EEF2FF", end_color="EEF2FF", fill_type="solid")
bank_fill = PatternFill(start_color="ECFDF5", end_color="ECFDF5", fill_type="solid")
health_fill = PatternFill(start_color="ECFEFF", end_color="ECFEFF", fill_type="solid")

for idx, c in enumerate(candidates, 1):
    inc = c.get('income', 'Confidential')
    cat = c.get('career_category', 'Professional')
    
    if is_high_salary(inc):
        inc_tier = "High Earner (₹10L+)"
    elif inc and 'not' in inc.lower():
        inc_tier = "Family Focus / Non-earning"
    elif inc and 'dont' in inc.lower():
        inc_tier = "Private / Confidential"
    else:
        inc_tier = "Standard Professional"

    status = "Contacted (Awaiting Reply)" if c.get('contacted') else "Approved in Queue"
    
    row = [
        idx,
        c.get('pid'),
        c.get('name'),
        c.get('score', 33.0),
        c.get('tier', 'Param Uttama'),
        cat,
        inc_tier,
        inc,
        c.get('occupation', '-'),
        c.get('company', '-'),
        c.get('education', '-'),
        c.get('college', '-'),
        c.get('age', '-'),
        c.get('height', '-'),
        c.get('mother_tongue', '-'),
        c.get('caste', '-'),
        c.get('nakshatra', '-'),
        c.get('city', '-'),
        c.get('state', '-'),
        c.get('managed_by', '-'),
        status,
        c.get('profile_url', '')
    ]
    ws.append(row)
    
    current_row = idx + 1
    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=current_row, column=col_idx)
        cell.border = thin_border
        if col_idx in [1, 2, 4, 5, 7, 13, 14, 15, 21]:
            cell.alignment = center_align
        else:
            cell.alignment = left_align
            
        if c.get('contacted') and col_idx == 21:
            cell.fill = contacted_fill

# Column widths
for col in ws.columns:
    max_len = max(len(str(cell.value or '')) for cell in col)
    col_letter = openpyxl.utils.get_column_letter(col[0].column)
    ws.column_dimensions[col_letter].width = max(max_len + 3, 12)

wb.save(OUT_XLSX)
try:
    wb.save(DOCS_XLSX)
except Exception as e:
    print('Docs save error:', e)

print(f"Updated Excel workbook written to: {OUT_XLSX}")
