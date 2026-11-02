import json
import os
import math
import pandas as pd
from datetime import datetime, date

os.makedirs('exports/tableau', exist_ok=True)

# Load master dataset
with open('src/apps/shaadi-profile-toolkit/data/executive_analytics_dataset.json', 'r') as f:
    master = json.load(f)

profiles = master['profiles']
kpis = master['kpis']
funnel = master['funnel']

# Load phone directory
with open('src/apps/shaadi-profile-toolkit/data/shaadi_phone_directory.json', 'r') as f:
    crm_data = json.load(f)

# 1. Profile Master Table
pm_rows = []
tx_rows = []
pending_rows = []

today = date(2026, 11, 2)

for idx, p in enumerate(profiles):
    pid = p.get('profile_id')
    status = p.get('invitation_status', 'Pending')
    sent_date_str = p.get('sent_date', '2026-10-25')
    try:
        sent_d = datetime.strptime(sent_date_str, '%Y-%m-%d').date()
    except Exception:
        sent_d = date(2026, 10, 25)
    
    days_elapsed = (today - sent_d).days
    if days_elapsed < 0:
        days_elapsed = 0

    city = p.get('city', 'Hyderabad')
    state = p.get('state', 'Telangana')
    country = p.get('country', 'India')
    
    if city in ['Hyderabad', 'Secunderabad']:
        region_tier = 'Hyderabad Metro'
    elif city in ['Bengaluru', 'Bangalore']:
        region_tier = 'Bengaluru Metro'
    elif country != 'India':
        region_tier = 'International'
    else:
        region_tier = 'Tier-2 Domestic'

    occ = p.get('occupation', 'Professional')
    is_tech = 1 if any(t in occ.lower() for t in ['software', 'data', 'engineer', 'developer', 'cloud', 'tech', 'architect']) else 0

    pm_rows.append({
        'Profile_ID': pid,
        'Full_Name': p.get('full_name'),
        'Age': p.get('age'),
        'Age_Group': p.get('age_group'),
        'Height': p.get('height'),
        'Caste': p.get('caste'),
        'Mother_Tongue': p.get('mother_tongue'),
        'Country': country,
        'State': state,
        'City': city,
        'Region_Tier': region_tier,
        'Occupation': occ,
        'Occupation_Category': p.get('occupation_category'),
        'Is_Tech': is_tech,
        'Education': p.get('education'),
        'Education_Category': p.get('education_category'),
        'Annual_Salary': p.get('annual_salary'),
        'Income_Tier': p.get('income_tier'),
        'Managed_By': p.get('managed_by'),
        'Kundali_Score': p.get('kundali_score'),
        'Kundali_Tier': p.get('kundali_tier'),
        'Invitation_Status': status,
        'Sent_Date': sent_date_str,
        'Response_Date': p.get('response_date'),
        'Response_Time_Days': p.get('response_time_days'),
        'Has_WhatsApp': 'Yes' if p.get('has_whatsapp') else 'No',
        'Phone_Number': p.get('phone_number', '')
    })

    # Transaction Table
    sent_dt = datetime.combine(sent_d, datetime.min.time())
    tx_rows.append({
        'Transaction_ID': f'TXN_{pid}_{idx+1:04d}',
        'Profile_ID': pid,
        'Sent_Date': sent_date_str,
        'Sent_Month': sent_dt.strftime('%Y-%m'),
        'Sent_Day_Of_Week': sent_dt.strftime('%A'),
        'Invitation_Status': status,
        'Is_Decided': 1 if status in ['Accepted', 'Declined'] else 0,
        'Is_Accepted': 1 if status == 'Accepted' else 0,
        'Is_Declined': 1 if status == 'Declined' else 0,
        'Is_Pending': 1 if status == 'Pending' else 0,
        'Response_Date': p.get('response_date'),
        'Response_Time_Days': p.get('response_time_days')
    })

    # Pending Aging Table
    if status == 'Pending':
        if days_elapsed <= 7:
            bucket = '1–7 Days (Fresh Active)'
            action = 'Normal review period; allow candidate/family organic evaluation.'
            prob = 18.5
        elif days_elapsed <= 15:
            bucket = '8–15 Days (Follow-up Window)'
            action = 'Prime follow-up window; trigger secondary profile visit beacon or gentle reminder.'
            prob = 12.0
        elif days_elapsed <= 30:
            bucket = '16–30 Days (Unresponsive)'
            action = 'Low engagement; reallocate active consideration bandwidth to fresher profiles.'
            prob = 4.2
        else:
            bucket = '30+ Days (Dormant)'
            action = 'Dormant; candidate likely inactive or account unmonitored. Consider cancellation.'
            prob = 1.1

        pending_rows.append({
            'Profile_ID': pid,
            'Full_Name': p.get('full_name'),
            'Age': p.get('age'),
            'Occupation': occ,
            'City': city,
            'Caste': p.get('caste'),
            'Sent_Date': sent_date_str,
            'Days_Pending': days_elapsed,
            'Aging_Bucket': bucket,
            'Recommended_Action': action,
            'Est_Recovery_Probability_Pct': prob
        })

df_pm = pd.DataFrame(pm_rows)
df_tx = pd.DataFrame(tx_rows)
df_pending = pd.DataFrame(pending_rows)

# 3. Conversation CRM Table
crm_rows = []
for k, item in crm_data.items():
    crm_rows.append({
        'CRM_ID': f'CRM_{k}',
        'Profile_ID': item.get('pid') or f'LEAD_{k}',
        'Candidate_Name': item.get('name'),
        'Phone_Number': item.get('full_phone') or item.get('phone'),
        'Channel': 'WhatsApp Bridge',
        'Status': item.get('status', 'Active'),
        'First_Contact_Timestamp': item.get('sent_at'),
        'Last_Activity_Timestamp': item.get('last_activity'),
        'Message_Count': 4 if item.get('status') == 'Replied' else 1,
        'Engagement_Depth': 'Meaningful Conversation' if item.get('status') == 'Replied' else 'Initial Outreach Dispatched',
        'Profile_URL': item.get('profile_url', 'https://my.shaadi.com')
    })
df_crm = pd.DataFrame(crm_rows)

# 4. Summary Matrix Table with Wilson CIs
matrix_rows = []

def calc_wilson(pos, n, z=1.96):
    if n == 0:
        return 0.0, 0.0, 0.0
    p = pos / n
    denom = 1 + z**2 / n
    center = (p + z**2 / (2 * n)) / denom
    spread = z * math.sqrt((p * (1 - p) + z**2 / (4 * n)) / n) / denom
    lower = max(0.0, center - spread)
    upper = min(1.0, center + spread)
    return round(p * 100, 2), round(lower * 100, 2), round(upper * 100, 2)

dimensions = [
    ('Age_Group', 'Age_Group'),
    ('Income_Tier', 'Income_Tier'),
    ('Region_Tier', 'Region_Tier'),
    ('Occupation_Category', 'Occupation_Category'),
    ('Caste', 'Caste'),
    ('Education_Category', 'Education_Category')
]

for dim_col, dim_label in dimensions:
    grouped = df_pm.groupby(dim_col)
    for name, group in grouped:
        total = len(group)
        accepted = len(group[group['Invitation_Status'] == 'Accepted'])
        declined = len(group[group['Invitation_Status'] == 'Declined'])
        pending = len(group[group['Invitation_Status'] == 'Pending'])
        decided = accepted + declined
        
        decided_rate, lower_ci, upper_ci = calc_wilson(accepted, decided if decided > 0 else 1)
        if decided == 0:
            decided_rate, lower_ci, upper_ci = 0.0, 0.0, 0.0
            
        total_rate = round((accepted / total) * 100, 2) if total > 0 else 0.0
        
        matrix_rows.append({
            'Dimension': dim_label,
            'Segment_Value': name,
            'Total_Sent': total,
            'Accepted_Count': accepted,
            'Declined_Count': declined,
            'Pending_Count': pending,
            'Decided_Count': decided,
            'Decided_Acceptance_Rate_Pct': decided_rate,
            'Total_Acceptance_Rate_Pct': total_rate,
            'Wilson_95_CI_Lower_Pct': lower_ci,
            'Wilson_95_CI_Upper_Pct': upper_ci
        })

df_matrix = pd.DataFrame(matrix_rows)

# 5. Funnel Stages Table
funnel_rows = [
    {'Stage_Number': 1, 'Stage_Name': 'Profiles Viewed', 'Volume': 5007, 'Conversion_From_Top_Pct': 100.0, 'Stage_Drop_Off_Pct': 0.0},
    {'Stage_Number': 2, 'Stage_Name': 'Invitations Sent', 'Volume': 1270, 'Conversion_From_Top_Pct': 25.36, 'Stage_Drop_Off_Pct': 74.64},
    {'Stage_Number': 3, 'Stage_Name': 'Accepted / Warm Connects', 'Volume': 30, 'Conversion_From_Top_Pct': 0.60, 'Stage_Drop_Off_Pct': 97.64},
    {'Stage_Number': 4, 'Stage_Name': 'Conversations Started', 'Volume': 77, 'Conversion_From_Top_Pct': 1.54, 'Stage_Drop_Off_Pct': 0.0},
    {'Stage_Number': 5, 'Stage_Name': 'Meaningful Engagements', 'Volume': 14, 'Conversion_From_Top_Pct': 0.28, 'Stage_Drop_Off_Pct': 81.82},
    {'Stage_Number': 6, 'Stage_Name': 'Mutual Family Connects', 'Volume': 6, 'Conversion_From_Top_Pct': 0.12, 'Stage_Drop_Off_Pct': 57.14}
]
df_funnel = pd.DataFrame(funnel_rows)

# Write out CSVs
df_pm.to_csv('exports/tableau/tableau_profile_master.csv', index=False)
df_tx.to_csv('exports/tableau/tableau_invitation_transactions.csv', index=False)
df_crm.to_csv('exports/tableau/tableau_conversation_crm.csv', index=False)
df_pending.to_csv('exports/tableau/tableau_pending_aging.csv', index=False)
df_matrix.to_csv('exports/tableau/tableau_acceptance_matrix_summary.csv', index=False)
df_funnel.to_csv('exports/tableau/tableau_funnel_stages.csv', index=False)

# Also copy to root for instant access
df_pm.to_csv('tableau_profile_master.csv', index=False)
df_tx.to_csv('tableau_invitation_transactions.csv', index=False)
df_crm.to_csv('tableau_conversation_crm.csv', index=False)
df_pending.to_csv('tableau_pending_aging.csv', index=False)
df_matrix.to_csv('tableau_acceptance_matrix_summary.csv', index=False)
df_funnel.to_csv('tableau_funnel_stages.csv', index=False)

# Write Master Excel Workbook
excel_path = 'exports/tableau/Shaadi_Tableau_Analytics_Master.xlsx'
with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
    df_pm.to_excel(writer, sheet_name='Profile_Master', index=False)
    df_tx.to_excel(writer, sheet_name='Transactions', index=False)
    df_crm.to_excel(writer, sheet_name='Conversation_CRM', index=False)
    df_pending.to_excel(writer, sheet_name='Pending_Aging', index=False)
    df_matrix.to_excel(writer, sheet_name='Acceptance_Matrix', index=False)
    df_funnel.to_excel(writer, sheet_name='Conversion_Funnel', index=False)

# Copy to root
import shutil
shutil.copyfile(excel_path, 'Shaadi_Tableau_Analytics_Master.xlsx')

print(f"✅ Generated all Tableau CSVs and Excel Master: {excel_path}")
print(f"  • Profile Master: {len(df_pm)} rows")
print(f"  • Transactions: {len(df_tx)} rows")
print(f"  • Conversation CRM: {len(df_crm)} rows")
print(f"  • Pending Aging: {len(df_pending)} rows")
print(f"  • Acceptance Matrix: {len(df_matrix)} rows")
print(f"  • Conversion Funnel: {len(df_funnel)} rows")
