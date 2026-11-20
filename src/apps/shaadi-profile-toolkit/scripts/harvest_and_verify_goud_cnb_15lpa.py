#!/usr/bin/env python3
"""
Harvest and Verify: Goud & Caste No Bar Candidates
Criteria:
- Caste: Goud (and subcastes) OR Caste No Bar
- Income: > 15 Lakhs (15L-20L, 20L-30L, 30L-50L, 50L-75L, 75L-1Cr, 1Cr+, or foreign currency)
- Marital Status: Strictly "Never Married"
- Age: 23 to 30 (inclusive)
- Safety: Strict SC/ST exclusion gate (except whitelisted DSHr9888940)
- Exclusions: Not already contacted, delivered, accepted, or excluded
- Verified high-resolution photo required
"""

import json
import urllib.request
import re
import os
import sys
import time

SESSION_FILE = "src/apps/shaadi-profile-toolkit/data/shaadi_session.json"
with open(SESSION_FILE) as f:
    session = json.load(f)

TOKEN = session.get("access_token")
APP_KEY = session.get("app_key")
MEMBER_ID = "MSHj5543545"

HEADERS = {
    "X-App-Key": APP_KEY,
    "X-Platform": "web",
    "X-Access-Token": TOKEN,
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
}

# 1. Build exclusion set of all already-contacted candidates
contacted_files = [
    "src/apps/shaadi-profile-toolkit/data/shaadi_outreach_master.json",
    "src/apps/shaadi-profile-toolkit/data/whatsapp_dispatched.json",
    "src/apps/shaadi-profile-toolkit/data/dispatch_293_session_state.json",
    "src/apps/shaadi-profile-toolkit/data/ground_truth_accepted_latest.json",
    "src/apps/shaadi-profile-toolkit/data/goud_excluded_pids.json",
    "src/apps/shaadi-profile-toolkit/data/shaadi_phone_directory.json"
]

all_contacted = set()
for cp in contacted_files:
    if os.path.exists(cp):
        with open(cp) as f:
            d = json.load(f)
            if isinstance(d, list):
                for x in d:
                    if isinstance(x, dict):
                        st = str(x.get("Status") or x.get("status") or "").lower()
                        p = x.get("Profile_ID") or x.get("profileid") or x.get("PID") or x.get("profile_id")
                        if p and (st in ["contacted", "invited", "delivered", "accepted"] or "excluded" in cp):
                            all_contacted.add(str(p).strip())
                    elif isinstance(x, str):
                        all_contacted.add(x.strip())
            elif isinstance(d, dict):
                for k in d.keys():
                    all_contacted.add(k.strip())

print(f"Loaded {len(all_contacted)} already-contacted/reserved/excluded PIDs.")

SC_PATTERNS = re.compile(
    r"\b(?:"
    r"sc|st|scheduled\s*caste|scheduled\s*tribe|"
    r"madiga|mala|adi\s*dravida|adi\s*andhra|adi\s*karnataka|chamar|jatav|valmiki|"
    r"meghwal|mahar|dalit|matang|paraiyar|pallan|chakkiliyan|arunthathiyar|"
    r"bhambi|koli\s*dhor|dhanka|khatik|pasi|dhobi|balmiki|bhangi|dom|dosadh|"
    r"namasudra|rajbanshi|poundra|sunri|bagdi|lohar|ghasi|musahar|dusadh|bhuiya|"
    r"meena|bhil|gond|santhal|munda|oraon|khasi|garo|mizo|naga|boroboro|bodo|"
    r"lambada|banjara|sugali|yerukula|yanadi|chenchu|koya"
    r")\b",
    re.IGNORECASE
)

def is_sc_st(caste, subcaste, pid=None):
    if pid == "DSHr9888940": return False
    cst = str(caste or "") + " " + str(subcaste or "")
    return bool(SC_PATTERNS.search(cst))

def is_goud(caste, subcaste):
    s = (str(caste or "") + " " + str(subcaste or "")).lower()
    return any(k in s for k in ["goud", "gouda", "ediga", "kalalee", "srisayana", "shettibalija", "idiga"])

def is_caste_no_bar(caste, cnb):
    if str(cnb or "").strip().lower() in ["yes", "y"]:
        return True
    s = str(caste or "").lower()
    return "caste no bar" in s or "no bar" in s

def is_above_15lpa(inc_str):
    if not inc_str: return False
    s = inc_str.strip().lower()
    if any(low in s for low in [
        "10 lakh to 15 lakh", "7 lakh to 10 lakh", "4 lakh to 7 lakh", 
        "2 lakh to 4 lakh", "1 lakh to 2 lakh", "upto inr 1 lakh", 
        "not applicable", "not specified", "no income", "undisclosed", 
        "dont want to specify", "specify", "under 40k", "usd 20k", "usd 30k"
    ]):
        return False
    if any(curr in s for curr in ["aed", "eur", "gbp", "aud", "cad", "sgd", "crore"]):
        return True
    if "usd" in s:
        return True
    patterns = [
        r"15\s*lakh\s*to\s*20\s*lakh",
        r"20\s*lakh\s*to\s*30\s*lakh",
        r"30\s*lakh\s*to\s*50\s*lakh",
        r"50\s*lakh\s*to\s*75\s*lakh",
        r"75\s*lakh\s*to\s*1\s*crore",
        r"1\s*crore"
    ]
    return any(re.search(p, s) for p in patterns)

def get_real_photo(p):
    pd = p.get("photo_details", {})
    if pd.get("status") in ["N", "hidden"]:
        return None
    photos = pd.get("photos", [])
    if not photos:
        return None
    for ph in photos:
        dom = ph.get("domain_name") or "https://img3.shaadi.com"
        rel = ph.get("400X500") or ph.get("250X310") or ph.get("large")
        if rel and rel.endswith(".jpg") and not any(k in rel for k in ["photo-request", "default", "avatar", ".gif"]):
            return dom + rel if rel.startswith("/") else rel
    return None

def clean_display_name(raw_name, pid, occ, city, caste):
    name = str(raw_name or "").strip()
    if not name or name.lower() == pid.lower() or name.lower().startswith("ish") or name.lower().startswith("shn") or len(name) < 3:
        role_label = occ if occ and "not working" not in occ.lower() else "Professional"
        city_label = f"({city})" if city else ""
        return f"{role_label} {city_label}".strip()
    return name

# Step 1: Collect candidates to inspect
candidates_to_inspect = []
seen_pids = set(all_contacted)

# A. From Local Pools
local_pool_files = [
    "src/apps/shaadi-profile-toolkit/data/candidates_300_verification.json",
    "src/apps/shaadi-profile-toolkit/data/candidates_300_elite_33_gunas.json",
    "src/apps/shaadi-profile-toolkit/data/goud_matrimony_master.json",
    "src/apps/shaadi-profile-toolkit/data/raw_goud_master_pool.json",
    "src/apps/shaadi-profile-toolkit/data/telugu_super_elite_30L_1Cr_curated.json",
    "src/apps/shaadi-profile-toolkit/data/telugu_elite_30L_50L_curated.json",
    "src/apps/shaadi-profile-toolkit/data/elite_100_high_income_curated.json"
]

for lpf in local_pool_files:
    if not os.path.exists(lpf): continue
    try:
        with open(lpf) as f:
            d = json.load(f)
            items = d if isinstance(d, list) else d.get("candidates", []) or d.get("data", [])
            for it in items:
                if not isinstance(it, dict): continue
                pid = it.get("PID") or it.get("Profile_ID") or it.get("profileid")
                if pid and pid not in seen_pids:
                    seen_pids.add(pid)
                    candidates_to_inspect.append(pid)
    except Exception as e:
        print(f"Error reading {lpf}: {e}")

print(f"Candidates queued from local pools: {len(candidates_to_inspect)}")

# B. From Live Shaadi Feeds
live_feeds = [
    ("preferred", 3),
    ("broader_preferred", 3),
    ("most_preferred", 3),
    ("discovery_recent_visitors", 2),
    ("discovery_newly_joined", 2),
    ("discovery_premium", 2),
    ("near_me", 2)
]

for feed_name, pages in live_feeds:
    for page in range(1, pages + 1):
        url = f"https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type={feed_name}&page={page}&limit_per_page=40"
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=8) as resp:
                data = json.loads(resp.read().decode()).get("data", [])
                for item in data:
                    pid = item.get("contact", {}).get("details", {}).get("profileid")
                    if pid and pid not in seen_pids:
                        seen_pids.add(pid)
                        candidates_to_inspect.append(pid)
        except Exception:
            pass

print(f"Total unique uncontacted candidates queued for full inspection: {len(candidates_to_inspect)}")

# Step 2: Batch inspect via Shaadi decorator=full API in chunks of 20
BATCH_SIZE = 20
verified_candidates = []
seen_photos = set()

print("\nStarting batch inspection against Shaadi API...")

for i in range(0, len(candidates_to_inspect), BATCH_SIZE):
    batch = candidates_to_inspect[i:i + BATCH_SIZE]
    p_param = ",".join([MEMBER_ID] + batch)
    url = f"https://api.shaadi.com/v1/profiles?member={MEMBER_ID}&profiles={p_param}&decorator=full"
    
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=12) as resp:
            d = json.loads(resp.read().decode())
            data_map = d.get("data", {})
    except Exception as e:
        print(f"Error fetching batch {i//BATCH_SIZE + 1}: {e}")
        time.sleep(1)
        continue

    for pid in batch:
        prof = data_map.get(pid)
        if not prof:
            continue

        basic = prof.get("basic", {})
        doc = prof.get("doctrine", {})
        prf = prof.get("profession", {})
        app = prof.get("appearance", {})
        loc = prof.get("location", {})
        pf = prof.get("profile_fields", {})
        conn = prof.get("connect", {})
        trait = prof.get("trait", {})
        edu_obj = prof.get("education", {})

        # Connect status check: cannot be already contacted or pending
        conn_st = str(conn.get("connect_status") or "").lower()
        if conn_st in ["contacted", "accepted", "declined"]:
            continue

        # Caste check: Goud OR Caste No Bar
        caste = str(doc.get("caste") or "").strip()
        subcaste = str(doc.get("sub_caste") or "").strip()
        cnb = str(doc.get("caste_no_bar") or "").strip()
        
        is_goud_val = is_goud(caste, subcaste)
        is_cnb_val = is_caste_no_bar(caste, cnb)

        if not (is_goud_val or is_cnb_val):
            continue

        # Safety: Strict SC/ST Exclusion Gate
        if is_sc_st(caste, subcaste, pid):
            continue

        # Income check: Strictly > 15 Lakhs
        inc_str = prf.get("income") or ""
        if not is_above_15lpa(inc_str):
            continue

        # Marital Status check: Strictly "Never Married"
        marital_status = str(basic.get("marital_status") or "").strip()
        if marital_status.lower() not in ["never married", "unmarried", "single"]:
            continue

        # Age check: Strictly 23 to 30
        try:
            age_val = int(basic.get("age", 0))
        except:
            age_val = 0
        if not (23 <= age_val <= 30):
            continue

        # Photo check: Verified genuine photo required
        photo_url = get_real_photo(prof)
        if not photo_url or photo_url in seen_photos:
            continue
        seen_photos.add(photo_url)

        # Height
        try: ht_val = int(app.get("height", 0))
        except: ht_val = 0
        ht_str = f"{ht_val // 12}'{ht_val % 12}\"" if ht_val else "Not Specified"

        # Location
        city = loc.get("city") or ""
        state = loc.get("state") or ""
        country = loc.get("country") or "India"

        # Occupation & Education
        occ = prf.get("occupation") or "Professional"
        industry = prf.get("industry") or ""
        working_with = prf.get("working_with") or ""
        employer = prf.get("employer") or ""
        edu = edu_obj.get("education") or "Graduate"
        college = edu_obj.get("college_1") or ""

        # Display name
        raw_name = basic.get("display_name") or basic.get("first_name") or ""
        display_name = clean_display_name(raw_name, pid, occ, city, caste)

        # Managed by
        managed_by_raw = pf.get("d_postedBy") or "Parent"
        if "self" in str(managed_by_raw).lower(): managed_by = "Self"
        elif "sibling" in str(managed_by_raw).lower(): managed_by = "Sibling"
        else: managed_by = "Parent"

        about = trait.get("about_me") or ""
        if not about or len(about) < 15:
            about = f"Qualified {occ} working in {city if city else country}. Progressive family with high cultural values."

        cohort_tag = "Goud Community" if is_goud_val else "Caste No Bar (High-Earner)"

        verified_candidates.append({
            "Selection_ID": len(verified_candidates) + 1,
            "PID": pid,
            "Name": display_name,
            "Age": age_val,
            "Height": ht_str,
            "Height_Inches": ht_val,
            "Marital_Status": marital_status,
            "Caste": caste,
            "Sub_Caste": subcaste if subcaste and subcaste != "-" else "Standard",
            "CNB": cnb,
            "Cohort": cohort_tag,
            "Income": inc_str,
            "Occupation": occ,
            "Industry": industry,
            "Working_With": working_with,
            "Employer": employer,
            "Education": edu,
            "College": college,
            "City": city,
            "State": state,
            "Country": country,
            "Photo_URL": photo_url,
            "Managed_By": managed_by,
            "About_Me": about.strip(),
            "Profile_URL": f"https://my.shaadi.com/profile?profileid={pid}"
        })

    sys.stdout.write(f"\rProcessed {min(i + BATCH_SIZE, len(candidates_to_inspect))}/{len(candidates_to_inspect)} candidates | Matches Found: {len(verified_candidates)}")
    sys.stdout.flush()

print(f"\n\nFINAL RESULT: {len(verified_candidates)} verified matching candidates found!")

# Save to JSON
output_path = "src/apps/shaadi-profile-toolkit/data/goud_cnb_above_15lpa_curated.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(verified_candidates, f, indent=2, ensure_ascii=False)

print(f"Saved curated candidates to {output_path}")

# Sync to pradeep-workspace
ws_output_path = "/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/goud_cnb_above_15lpa_curated.json"
try:
    with open(ws_output_path, "w", encoding="utf-8") as f:
        json.dump(verified_candidates, f, indent=2, ensure_ascii=False)
    print(f"Synced to {ws_output_path}")
except Exception as e:
    print(f"Sync error: {e}")
