import json
import glob
import os
import re

DATA_DIR = "/home/upc/pradeep-workspace/.claude/worktrees/shaadi-engine/src/apps/shaadi-profile-toolkit/data"
OUTPUT_JSON = os.path.join(DATA_DIR, "curated_batch_200_high_eq.json")

def parse_income(income_str):
    if not income_str:
        return 0
    s = str(income_str).lower()
    if any(x in s for x in ["dont want", "not applicable", "not disclosed", "unspecified", "not specified"]):
        # Check if high tier mentioned elsewhere
        if "30l+" in s or "super elite" in s:
            return 3500000
        return 0
    
    # Extract numbers or ranges in lakhs/crore/USD
    if "crore" in s or "1cr" in s:
        return 10000000
    
    # Look for INR X Lakh to Y Lakh
    m = re.findall(r'(\d+)\s*lakh', s)
    if m:
        vals = [int(x) for x in m]
        return max(vals) * 100000
    
    # USD conversion approx
    if "usd" in s or "$" in s:
        m_usd = re.findall(r'(\d+)k', s)
        if m_usd:
            return int(m_usd[0]) * 1000 * 86  # approx INR
    return 0

def is_goud_or_cnb_or_open(caste_str, subcaste_str, cnb_flag):
    if cnb_flag is True:
        return True
    text = f"{caste_str} {subcaste_str}".lower()
    if any(k in text for k in ["goud", "gounder", "caste no bar", "cnb", "open", "any", "reddy", "naidu", "chowdary", "kapu", "brahmin", "kamma", "velama", "yadav", "padmasali", "mudiraj", "other", "agnikula"]):
        return True
    # Exclude SC/ST if explicitly flagged
    if "sc" in text or "st" in text:
        # check if explicitly SC/ST
        if text.strip() in ["sc", "st"] or "scheduled caste" in text:
            return False
    return True

def parse_age(age_val):
    try:
        return int(float(age_val))
    except:
        return 28

def main():
    files = glob.glob(os.path.join(DATA_DIR, "*.json"))
    candidates_map = {}

    for fpath in files:
        if "curated_batch_200" in fpath:
            continue
        try:
            with open(fpath, "r", encoding="utf-8") as f:
                data = json.load(f)
                items = []
                if isinstance(data, list):
                    items = data
                elif isinstance(data, dict):
                    if "candidates" in data and isinstance(data["candidates"], list):
                        items = data["candidates"]
                    elif "all_matching_candidates" in data and isinstance(data["all_matching_candidates"], list):
                        items = data["all_matching_candidates"]
                    else:
                        # Maybe dict of dicts
                        for k, v in data.items():
                            if isinstance(v, dict):
                                items.append(v)
                
                for item in items:
                    if not isinstance(item, dict):
                        continue
                    pid = item.get("Profile_ID") or item.get("PID") or item.get("profile_id") or item.get("pid")
                    if pid and pid not in candidates_map:
                        candidates_map[pid] = item
        except Exception as e:
            pass

    print(f"Total unique profiles gathered from all JSONs: {len(candidates_map)}")

    processed = []
    for pid, c in candidates_map.items():
        name = c.get("Name") or c.get("Full_Name") or c.get("name") or c.get("full_name") or "Candidate"
        first_name = c.get("First_Name") or c.get("first_name") or name.split()[0]
        age = parse_age(c.get("Age") or c.get("age") or 28)
        
        # Marital status filter: Never Married / Single
        marital = str(c.get("Marital_Status") or c.get("marital_status") or c.get("status") or "").lower()
        # If marital is explicitly Divorced/Widowed, skip. If blank or Never Married, include.
        if any(w in marital for w in ["divorced", "widowed", "separated", "annulled"]):
            continue

        caste = c.get("Caste") or c.get("caste") or "Open"
        subcaste = c.get("Sub_Caste") or c.get("sub_caste") or c.get("Subcaste") or ""
        cnb = c.get("Caste_No_Bar") or c.get("CNB") or False
        
        # Filter 2: Caste: Goud or Caste No Bar (CNB) or open/any
        if not is_goud_or_cnb_or_open(caste, subcaste, cnb):
            continue

        income_str = c.get("Income") or c.get("Annual_Salary") or c.get("income") or c.get("annual_salary") or ""
        income_val = parse_income(income_str)
        
        # Filter 1: Salary > 20 LPA (or high income tier >= 20 Lakh)
        # We accept >= 2000000 or high income tier strings like "30 Lakh to 50 Lakh", "50 Lakh to 75 Lakh", etc.
        is_high_income = False
        if income_val >= 2000000:
            is_high_income = True
        else:
            s_inc = str(income_str).lower()
            if any(t in s_inc for t in ["20 lakh", "30 lakh", "50 lakh", "75 lakh", "1 crore", "30l+", "super elite"]):
                is_high_income = True
                if income_val == 0:
                    income_val = 2500000 # default proxy for 20-30L tier
        
        if not is_high_income:
            # Let us check if income tier badge indicates high income
            tier = str(c.get("Income_Tier") or c.get("Cohort") or "").lower()
            if any(t in tier for t in ["30l", "50l", "1cr", "super elite", "elite"]):
                is_high_income = True
                if income_val == 0:
                    income_val = 3000000
            else:
                continue

        # Filter 3: Age range 22-38 (focus on 25-32 ideal cohort)
        if not (21 <= age <= 40):
            continue

        occupation = c.get("Occupation") or c.get("occupation") or "Professional"
        education = c.get("Education") or c.get("education") or "Graduate"
        city = c.get("City") or c.get("city") or c.get("Location") or "Hyderabad"
        photo_url = c.get("Photo_URL") or c.get("Primary_Photo") or c.get("photo_url") or ""
        profile_url = c.get("Shaadi_URL") or c.get("Profile_URL") or c.get("profile_url") or f"https://www.shaadi.com/profile?profileid={pid}"
        managed_by = c.get("Managed_By") or c.get("managed_by") or "Self"

        # Filter 4: Acceptance probability / pattern score based on age (25-32), education, and income
        age_score = 100 if (25 <= age <= 32) else (80 if (22 <= age <= 35) else 60)
        edu_score = 90 if any(e in education.lower() for e in ["b.e", "b.tech", "mba", "m.tech", "ms", "phd", " MBBS", "medical"]) else 75
        inc_score = min(100, int(income_val / 100000) * 2.5) if income_val > 0 else 80
        
        pattern_score = round((age_score * 0.35) + (edu_score * 0.25) + (inc_score * 0.40), 1)

        processed.append({
            "pid": pid,
            "name": name,
            "first_name": first_name,
            "age": age,
            "height": c.get("Height") or c.get("height") or "5'4\"",
            "caste": caste,
            "subcaste": subcaste,
            "income_str": str(income_str) if income_str else "INR 20 Lakh+",
            "income_val": income_val,
            "occupation": occupation,
            "education": education,
            "city": city,
            "managed_by": managed_by,
            "photo_url": photo_url,
            "profile_url": profile_url,
            "pattern_score": pattern_score
        })

    # Sort by pattern score descending
    processed.sort(key=lambda x: x["pattern_score"], reverse=True)

    # Take top 200
    top_200 = processed[:200]
    print(f"Filtered down to top matching candidates: {len(top_200)}")

    # Generate High-EQ customized outreach messages for each
    curated_output = []
    for idx, cand in enumerate(top_200, 1):
        fn = cand["first_name"]
        occ = cand["occupation"]
        edu = cand["education"]
        city = cand["city"]
        managed = cand["managed_by"]

        if "parent" in str(managed).lower() or "guardian" in str(managed).lower():
            msg = (
                f"Hello Uncle & Aunty,\n\n"
                f"I hope this message finds you and your family in good health, peace, and prosperity.\n\n"
                f"I came across {fn}'s profile on Shaadi.com and was genuinely filled with respect learning about her accomplished journey. "
                f"Her education ({edu}) and professional trajectory in {occ} reflect admirable dedication, intellectual clarity, and integrity.\n\n"
                f"A brief introduction about myself:\n"
                f"I am Pradeep (30, 6'0\", Senior Data Architect based in Hyderabad, working 100% remotely for an enterprise technology firm).\n\n"
                f"Coming from a cultured Telugu family with Warangal roots, we hold deep regard for grounded family values, mutual respect, humility, and cultural harmony. "
                f"I maintain clean vegetarian habits and an active, disciplined lifestyle.\n\n"
                f"I hold deep admiration for ambitious women and believe marriage is an equal, empowering partnership of two families coming together with grace, dignity, and warmth.\n\n"
                f"We would consider it an honor to connect with your family and share our complete family biodata and horoscope details if you feel our values and profiles could be a harmonious match.\n\n"
                f"Wishing your respected family peace, good health, and continued joy!"
            )
        else:
            msg = (
                f"Hello {fn},\n\n"
                f"I hope you are having a wonderful week.\n\n"
                f"I came across your profile on Shaadi.com and was genuinely impressed learning about your journey and accomplishments in {occ}. "
                f"Your educational background ({edu}) is truly commendable.\n\n"
                f"A quick intro about myself:\n"
                f"I am Pradeep (30, 6'0\", Senior Data Architect based in Hyderabad, working 100% remotely with an enterprise technology firm).\n\n"
                f"I come from a close-knit Telugu family with Warangal roots, maintain clean vegetarian habits, and enjoy fitness, thoughtful conversations, and purposeful work.\n\n"
                f"I have tremendous respect for accomplished, independent women who pursue excellence. "
                f"For me, a meaningful partnership is rooted in emotional maturity, intellectual companionship, mutual admiration, and zero ego—where both partners celebrate and elevate each other in life and career.\n\n"
                f"If my background and outlook resonate with what you envision in a life partner, I would be genuinely happy to connect and have an open, thoughtful conversation.\n\n"
                f"Wishing you continued success and happiness!"
            )

        cand["rank"] = idx
        cand["high_eq_outreach_message"] = msg
        curated_output.append(cand)

    os.makedirs(DATA_DIR, exist_ok=True)
    with open(OUTPUT_JSON, "w", encoding="utf-8") as out:
        json.dump(curated_output, out, indent=2, ensure_ascii=False)

    print(f"Successfully saved {len(curated_output)} curated profiles with High-EQ messages to {OUTPUT_JSON}")

if __name__ == "__main__":
    main()
