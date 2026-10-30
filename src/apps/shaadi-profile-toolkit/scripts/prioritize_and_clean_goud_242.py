import json
import os
import pandas as pd

raw_path = 'src/apps/shaadi-profile-toolkit/data/raw_goud_242_batch.json'
curated_path = 'src/apps/shaadi-profile-toolkit/data/goud_242_curated.json'
excel_path = 'src/apps/shaadi-profile-toolkit/data/Telugu_Goud_242_Curated_Tracker.xlsx'

with open(raw_path, 'r', encoding='utf-8') as f:
    raw = json.load(f)

with open(curated_path, 'r', encoding='utf-8') as f:
    curated = json.load(f)

raw_map = {r['basic']['username']: r for r in raw}

for c in curated:
    pid = c['Profile_ID']
    r = raw_map.get(pid) or raw_map.get(pid[1:]) or raw_map.get(pid[pid.find('SH'):])
    if r:
        cd = r.get('chat_details', {})
        pd_info = r.get('photo_details', {})
        c['Photo_Count'] = pd_info.get('count', 0)
        c['Has_Photo'] = 1 if (c['Photo_Count'] > 0 and c.get('Photo_URL') and 'photo-request' not in c.get('Photo_URL')) else 0
        c['Last_Online_Time'] = int(cd.get('lastonlinestatus_time') or 0)
        c['Last_Online_Text'] = cd.get('lastonlinetext') or ''
        c['Activity_Text'] = cd.get('activity_text') or ''
    else:
        c['Has_Photo'] = 1 if c.get('Photo_Count', 0) > 0 else 0
        c['Last_Online_Time'] = 0
        c['Last_Online_Text'] = ''
        c['Activity_Text'] = ''

    # Replace Data Architect with Data Engineer in all notes
    for note_key in ['Personalized_High_EQ_Note', 'Personalized_High_EQ_Note_Self', 'Personalized_High_EQ_Note_Family']:
        if note_key in c and isinstance(c[note_key], str):
            c[note_key] = c[note_key].replace('Data Architect & Analytics Lead', 'Data Engineer & Analytics Lead')
            c[note_key] = c[note_key].replace('Data Architect', 'Data Engineer')

# Sort priority:
# 1. Has_Photo descending (1 first, 0 last)
# 2. Last_Online_Time descending (Online / recent activity first)
# 3. Gunas descending (highest compatibility first)
sorted_cohort = sorted(
    curated,
    key=lambda x: (x['Has_Photo'], x['Last_Online_Time'], x.get('Gunas', 0)),
    reverse=True
)

for idx, c in enumerate(sorted_cohort, 1):
    c['Index'] = idx
    c['Priority_Rank'] = idx

with open(curated_path, 'w', encoding='utf-8') as f:
    json.dump(sorted_cohort, f, indent=2)

# Copy to every_thing_claude
dest_json = '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data/goud_242_curated.json'
with open(dest_json, 'w', encoding='utf-8') as f:
    json.dump(sorted_cohort, f, indent=2)

# Export Excel Tracker
df = pd.DataFrame(sorted_cohort)
df.to_excel(excel_path, index=False)
df.to_excel('/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data/Telugu_Goud_242_Curated_Tracker.xlsx', index=False)

print(f"Successfully prioritized and cleaned {len(sorted_cohort)} candidates!")
print(f"Candidates with photos: {sum(1 for c in sorted_cohort if c['Has_Photo'] == 1)}")
print(f"Candidates without photos: {sum(1 for c in sorted_cohort if c['Has_Photo'] == 0)}")
print("\nTop 5 Candidates in Queue:")
for c in sorted_cohort[:5]:
    print(f"#{c['Index']} {c['Name']} ({c['Profile_ID']}) | Photos: {c['Photo_Count']} | Active: {c['Last_Online_Text']} | Gunas: {c['Gunas']} | {c['Occupation']}")

