# -*- coding: utf-8 -*-
"""
Organize Medium Elite Cohort (5'3" to 5'6") into 4 Curated Batches:
- Batch 1: 🌟 Uttama Tier (28.0 - 36.0 Gunas) -> 84 profiles (sorted highest Gunas first)
- Batch 2: 💫 Height 5'6" (66 in) & Active 5'5" (65 in) -> 150 profiles (sorted height high to low, then recency)
- Batch 3: 💫 Remaining 5'5" & Active 5'4" (64 in) -> 150 profiles
- Batch 4: 💫 Remaining 5'4" & Height 5'3" (63 in) -> 153 profiles
"""

import os, json

DATA_DIRS = [
    '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data'
]

PRIMARY_DATA_DIR = DATA_DIRS[0]
CURATED_FILE = os.path.join(PRIMARY_DATA_DIR, 'elite_5_3_to_5_6_curated.json')

with open(CURATED_FILE, 'r', encoding='utf-8') as f:
    candidates = json.load(f)

print(f"Total candidates loaded: {len(candidates)}")

# 1. Separate Batch 1: Gunas >= 28.0
batch1 = []
remaining = []

for c in candidates:
    g = c.get('Kundali_Gunas')
    if g is not None and g >= 28.0:
        batch1.append(c)
    else:
        remaining.append(c)

# Sort Batch 1: Highest Gunas first, then Height descending, then Photo count
batch1.sort(key=lambda x: (
    x.get('Kundali_Gunas') or 0,
    x.get('Height_Inches') or 0,
    x.get('Photo_Count') or 0
), reverse=True)

for i, c in enumerate(batch1, 1):
    c['Batch_Number'] = 1
    c['Batch_Name'] = 'Batch 1: 🌟 Uttama Elite (28-36 Gunas)'
    c['Batch_Priority_Rank'] = i

print(f"Batch 1 (Gunas >= 28): {len(batch1)} candidates")

# 2. Sort remaining: Height High to Low (66 -> 65 -> 64 -> 63), then Gunas descending, then Photos
remaining.sort(key=lambda x: (
    x.get('Height_Inches') or 0,
    x.get('Kundali_Gunas') or 0,
    x.get('Photo_Count') or 0
), reverse=True)

# Split remaining into Batch 2 (150), Batch 3 (150), Batch 4 (remaining ~153)
batch2 = remaining[:150]
batch3 = remaining[150:300]
batch4 = remaining[300:]

for i, c in enumerate(batch2, 1):
    c['Batch_Number'] = 2
    c['Batch_Name'] = "Batch 2: 💫 Height 5'6\" & Active 5'5\""
    c['Batch_Priority_Rank'] = i

for i, c in enumerate(batch3, 1):
    c['Batch_Number'] = 3
    c['Batch_Name'] = "Batch 3: 💫 Active 5'5\" & 5'4\""
    c['Batch_Priority_Rank'] = i

for i, c in enumerate(batch4, 1):
    c['Batch_Number'] = 4
    c['Batch_Name'] = "Batch 4: 💫 Active 5'4\" & 5'3\""
    c['Batch_Priority_Rank'] = i

print(f"Batch 2: {len(batch2)} candidates")
print(f"Batch 3: {len(batch3)} candidates")
print(f"Batch 4: {len(batch4)} candidates")

ordered_all = batch1 + batch2 + batch3 + batch4

# Save to all data directories
for d in DATA_DIRS:
    json_path = os.path.join(d, 'elite_5_3_to_5_6_curated.json')
    try:
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(ordered_all, f, indent=2, ensure_ascii=False)
        print(f"Saved: {json_path}")
    except Exception as e:
        print(f"Error saving {json_path}: {e}")

# Save Excel Tracker with Batch columns
import pandas as pd
df_data = []
for r in ordered_all:
    df_data.append({
        'Batch': f"Batch {r.get('Batch_Number')}",
        'Batch Name': r.get('Batch_Name'),
        'Priority Rank': r.get('Batch_Priority_Rank'),
        'Profile ID': r.get('Profile_ID'),
        'Full Name': r.get('Full_Name'),
        'Age': r.get('Age'),
        'Height': r.get('Height'),
        'Height (in)': r.get('Height_Inches'),
        'Kundali Gunas': f"{r.get('Kundali_Gunas')}/36" if r.get('Kundali_Gunas') is not None else "Not Available",
        'Gunas Tier': r.get('Gunas_Category'),
        'Nakshatra': r.get('Nakshatra'),
        'Rashi': r.get('Rashi'),
        'Caste': r.get('Caste'),
        'Mother Tongue': r.get('Mother_Tongue'),
        'Location': r.get('Location'),
        'Education': r.get('Education'),
        'Occupation': r.get('Occupation'),
        'Employer': r.get('Employer'),
        'Annual Salary': r.get('Annual_Salary'),
        'Diet': r.get('Diet'),
        'Managed By': r.get('Managed_By'),
        'Photo Count': r.get('Photo_Count'),
        'Delivery Status': r.get('Delivery_Status'),
        'Shaadi URL': r.get('Shaadi_URL'),
        'High-EQ Family Note': r.get('High_EQ_Message_Family'),
        'High-EQ Direct Note': r.get('High_EQ_Message_Self')
    })

df = pd.DataFrame(df_data)
for d in DATA_DIRS:
    excel_path = os.path.join(d, 'Elite_5_3_to_5_6_Curated_Tracker.xlsx')
    try:
        df.to_excel(excel_path, index=False)
        print(f"Saved Excel: {excel_path}")
    except Exception as e:
        print(f"Error saving {excel_path}: {e}")

print("SUCCESS: Medium Elite cohort partitioned into 4 prioritized batches!")
