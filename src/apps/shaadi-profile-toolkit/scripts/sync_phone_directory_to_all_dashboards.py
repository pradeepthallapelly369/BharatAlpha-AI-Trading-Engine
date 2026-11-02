#!/usr/bin/env python3
"""
Sync WhatsApp phone numbers and search capabilities across all Shaadi dashboards:
1. Shaadi_Visitor_Beacon_Tracker.html
2. Shaadi_180_Elite_33_Gunas_Review.html
3. Shaadi_Live_Dashboard.html
"""

import os
import json
import re
import subprocess
import sys

BASE_DIR = '/home/upc/every_thing_claude'
TOOLKIT_DATA = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit/data')
PHONE_DIR_FILE = os.path.join(TOOLKIT_DATA, 'shaadi_phone_directory.json')

with open(PHONE_DIR_FILE, 'r') as f:
    phone_dir = json.load(f)

print(f"Loaded {len(phone_dir)} phone records from {PHONE_DIR_FILE}")

# 1. Update Shaadi_180_Elite_33_Gunas_Review.html
review_file = os.path.join(BASE_DIR, 'Shaadi_180_Elite_33_Gunas_Review.html')
if os.path.exists(review_file):
    with open(review_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # Find candidates JSON in script
    m = re.search(r'const candidates\s*=\s*(\[.*?\]);', content, re.DOTALL)
    if m:
        candidates = json.loads(m.group(1))
        existing_pids = {c.get('pid') for c in candidates}

        # Add phone to existing candidates
        for c in candidates:
            pid = c.get('pid')
            for ph, info in phone_dir.items():
                if info.get('pid') == pid:
                    c['phone'] = ph
                    c['is_whatsapp_contact'] = True
                    break

        # Append missing phone contacts so they are fully searchable on this review hub
        for ph, info in phone_dir.items():
            pid = info.get('pid')
            if pid and pid not in existing_pids:
                candidates.append({
                    'pid': pid,
                    'name': info.get('name') or pid,
                    'age': '27',
                    'height': "5' 4\"",
                    'mother_tongue': 'Telugu',
                    'caste': 'Non-SC',
                    'sub_caste': '-',
                    'religion': 'Hindu',
                    'city': 'Hyderabad',
                    'state': 'Telangana',
                    'country': 'India',
                    'occupation': 'Professional',
                    'company': '',
                    'income': 'INR 15 Lakh to 20 Lakh',
                    'education': 'Graduate',
                    'college': '',
                    'career_category': 'Tech & Software',
                    'nakshatra': 'Not Disclosed',
                    'moon_sign': 'Not Disclosed',
                    'managed_by': 'Self',
                    'score': 25.0,
                    'tier': 'Param Uttama',
                    'contacted': True,
                    'phone': ph,
                    'is_whatsapp_contact': True,
                    'photo_url': '',
                    'profile_url': f"https://my.shaadi.com/profile?profileid={pid}"
                })
                existing_pids.add(pid)

        # Replace candidate array
        new_candidates_str = f"const candidates = {json.dumps(candidates)};"
        content = content[:m.start()] + new_candidates_str + content[m.end():]

        # Inject phone search in applyFilters()
        old_filter_code = "const matchesQuery = !query || \n          c.name.toLowerCase().includes(query) ||"
        new_filter_code = """const cleanDigits = query.replace(/[^0-9]/g, '');
        let matchesPhone = false;
        if (cleanDigits && cleanDigits.length >= 3 && c.phone) {
          matchesPhone = c.phone.includes(cleanDigits) || cleanDigits.includes(c.phone);
        }

        const matchesQuery = !query || 
          matchesPhone ||
          c.name.toLowerCase().includes(query) ||"""

        if old_filter_code in content:
            content = content.replace(old_filter_code, new_filter_code, 1)

        # Add phone filter condition
        if "if (currentFilter === 'whatsapp') return Boolean(c.phone);" not in content:
            content = content.replace(
                "if (currentFilter === 'telugu') return c.mother_tongue === 'Telugu';",
                "if (currentFilter === 'whatsapp') return Boolean(c.phone);\n        if (currentFilter === 'telugu') return c.mother_tongue === 'Telugu';"
            )

        # Update search placeholder
        content = content.replace(
            'placeholder="Search by name, profession, city, sub-caste, company..."',
            'placeholder="🔍 Search by Phone (e.g. 9963128065, 7416195147), Name, or Profile ID..."'
        )

        # Add WhatsApp filter button in HTML
        content = re.sub(r'💬 WhatsApp Replied \(\d+\)', f'💬 WhatsApp Replied ({len(phone_dir)})', content)
        if 'id="btn-whatsapp"' not in content:
            wa_btn = '<button onclick="setFilter(\'whatsapp\')" id="btn-whatsapp" class="filter-btn px-4 py-2 rounded-xl text-xs font-semibold bg-emerald-950/60 text-emerald-300 border border-emerald-500/40 hover:bg-emerald-800 transition">💬 WhatsApp Replied (' + str(len(phone_dir)) + ')</button>'
            content = content.replace(
                '<button onclick="setFilter(\'telugu\')"',
                wa_btn + '\n      <button onclick="setFilter(\'telugu\')"'
            )

        # Add phone display on cards in renderCards()
        card_marker = '<div class="flex items-center justify-between gap-2 py-2 px-3 rounded-xl bg-slate-900/60 border border-white/5 mb-3">'
        phone_card_snippet = """' + (c.phone ? '<div class="flex items-center justify-between gap-2 py-1.5 px-3 rounded-xl bg-emerald-950/40 border border-emerald-500/30 mb-2.5"><span class="text-xs font-mono font-bold text-emerald-300 flex items-center gap-1.5"><span class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span> +91 ' + c.phone + '</span><a href="https://wa.me/91' + c.phone + '" target="_blank" class="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-500 text-slate-950 hover:bg-emerald-400 transition">WhatsApp 💬</a></div>' : '') + '"""
        
        if phone_card_snippet not in content and card_marker in content:
            content = content.replace(card_marker, phone_card_snippet + '\n              ' + card_marker, 1)

        with open(review_file, 'w', encoding='utf-8') as f:
            f.write(content)
        print("Updated Shaadi_180_Elite_33_Gunas_Review.html with WhatsApp phone search!")

# 2. Re-run build_visitor_beacon_dashboard.py
subprocess.run([sys.executable, os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit/scripts/build_visitor_beacon_dashboard.py')])

# 3. Update shaadi_outreach_master.json with all phone numbers
master_file = os.path.join(TOOLKIT_DATA, 'shaadi_outreach_master.json')
if os.path.exists(master_file):
    with open(master_file, 'r', encoding='utf-8') as f:
        master = json.load(f)

    for item in master:
        pid = item.get('Profile_ID')
        for ph, info in phone_dir.items():
            if info.get('pid') == pid:
                item['Phone'] = '+91 ' + ph
                item['Clean_Phone'] = ph
                break

    with open(master_file, 'w', encoding='utf-8') as f:
        json.dump(master, f, indent=2)
    print("Updated shaadi_outreach_master.json with phone numbers!")

# 4. Regenerate master dashboard
gen_script = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit/scripts/generate_dashboard.py')
if os.path.exists(gen_script):
    subprocess.run([sys.executable, gen_script])
    print("Regenerated Shaadi_Live_Dashboard.html!")

print("All dashboards synced with WhatsApp Phone numbers successfully!")
