import os, re, json, pandas as pd

WORKSPACE_ROOT = '/home/upc/every_thing_claude'
TOOLKIT_DIR = os.path.join(WORKSPACE_ROOT, 'src/apps/shaadi-profile-toolkit')
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
DASHBOARD_DIR = os.path.join(TOOLKIT_DIR, 'dashboard')

OUTPUT_JSON = os.path.join(DATA_DIR, 'telugu_elite_78_curated.json')
OUTPUT_EXCEL = os.path.join(DATA_DIR, 'Telugu_Elite_78_Curated_Tracker.xlsx')
OUTPUT_HTML = os.path.join(DASHBOARD_DIR, 'Shaadi_Telugu_Elite_Review.html')
RAW_SEARCH_JSON = '/tmp/all_78_search_items.json'

SC_PATTERNS = re.compile(
    r'\b(?:'
    r'sc|st|scheduled\s*caste|scheduled\s*tribe|'
    r'madiga|mala|adi\s*dravida|adi\s*andhra|adi\s*karnataka|chamar|jatav|valmiki|'
    r'meghwal|mahar|dalit|matang|paraiyar|pallan|chakkiliyan|arunthathiyar|'
    r'bhambi|koli\s*dhor|dhanka|khatik|pasi|dhobi|balmiki|bhangi|dom|dosadh|'
    r'namasudra|rajbanshi|poundra|sunri|bagdi|lohar|ghasi|musahar|dusadh|bhuiya|'
    r'meena|bhil|gond|santhal|munda|oraon|khasi|garo|mizo|naga|boroboro|bodo|'
    r'lambada|banjara|sugali|yerukula|yanadi|chenchu|koya'
    r')\b',
    re.IGNORECASE
)

def format_height(inches):
    try:
        val = int(inches)
        feet = val // 12
        rem = val % 12
        cm = int(val * 2.54)
        return f"{feet}'{rem}\" ({cm} cm)"
    except Exception:
        return str(inches) if inches else "5'4\""

def build_high_eq_message(candidate):
    name = candidate['Name']
    first_name = candidate['First_Name']
    managed_by = candidate['Managed_By']
    occ = candidate['Occupation']
    employer = candidate['Employer']
    edu = candidate['Education']
    college = candidate['College']
    city = candidate['City']
    about = candidate['About_Me']
    caste = candidate['Caste']

    is_parent = 'parent' in managed_by.lower() or 'guardian' in managed_by.lower()
    is_sibling = 'sibling' in managed_by.lower()
    is_self = not is_parent and not is_sibling

    # Clean occupation phrase
    occ_clean = occ.replace('(Others)', '').replace('/ Programmer', '').strip()
    if employer and employer.lower() not in ['private company', 'other', 'null', '']:
        occ_phrase = f"{occ_clean} at {employer}"
    elif college and college.lower() not in ['null', '']:
        occ_phrase = f"{occ_clean} ({college})"
    elif occ_clean and occ_clean.lower() != 'null':
        occ_phrase = f"{occ_clean}"
    else:
        occ_phrase = "professional journey"

    # Specific Bio & Career Hooks based on fields & text
    about_lower = (about or '').lower()
    hook = ""
    
    if any(k in occ_clean.lower() or k in about_lower for k in ['doctor', 'mbbs', 'surgeon', 'physician', 'md', 'dentist']):
        hook = "The devotion, resilience, and compassion required in medicine is something I hold in the highest regard."
    elif any(k in occ_clean.lower() or k in about_lower for k in ['advocate', 'lawyer', 'legal', 'llb', 'llm']):
        hook = "A foundation in law demands keen analytical clarity, intellectual depth, and integrity—qualities I deeply respect."
    elif any(k in occ_clean.lower() or k in about_lower for k in ['chartered accountant', 'ca', 'finance', 'banking', 'investment']):
        hook = "Navigating corporate finance and financial strategy requires exceptional discipline and sharpness, which genuinely stood out."
    elif any(k in occ_clean.lower() or k in about_lower for k in ['ux', 'designer', 'product designer', 'creative']):
        hook = "Working at the intersection of human empathy and design craft is an art I truly appreciate collaborating with."
    elif any(k in occ_clean.lower() or k in about_lower for k in ['entrepreneur', 'business owner', 'founder', 'director', 'cxo']):
        hook = "Building and leading an enterprise takes true vision, courage, and grit. I have immense admiration for independent leadership."
    elif any(k in occ_clean.lower() or k in about_lower for k in ['software', 'architect', 'data', 'cloud', 'engineer', 'developer', 'tech']):
        hook = "Coming from an enterprise tech architecture background myself, I truly appreciate the dedication that goes into engineering and problem-solving."
    elif any(k in about_lower for k in ['travel', 'hiking', 'nature', 'fitness', 'yoga', 'music']):
        hook = "Her vibrant interests and active lifestyle reflect an enriching balance between work and personal life."
    else:
        if is_parent:
            hook = "Her grounded outlook, balanced career dedication, and close family warmth came across very clearly."
        else:
            hook = "Your balanced outlook towards career growth, personal happiness, and grounded values resonated with me."

    # Location hook
    loc_hook = f"in {city}" if city and city.lower() not in ['other', 'null', ''] else ""

    if is_parent:
        if name and not name.startswith('SH'):
            greeting = f"Namaste Uncle & Aunty,\n\nI hope you and your family are doing well. I came across {name}’s profile on Shaadi.com and was truly impressed reading about her {occ_phrase} {loc_hook}."
        else:
            greeting = f"Namaste Uncle & Aunty,\n\nI hope you and your family are doing well. I came across your daughter’s profile on Shaadi.com and was truly impressed reading about her {occ_phrase} {loc_hook}."
        
        body = (
            f"Coming from a cultured and traditional Telugu family with Warangal roots, we hold deep regard for grounded family values, mutual respect, and lifelong companionship.\n\n"
            f"I am Pradeep (30, 6'0\", Senior Data Architect based in Hyderabad, with 100% remote flexibility with an enterprise firm). I maintain clean vegetarian habits and an active, disciplined lifestyle. "
            f"I truly believe marriage means embracing both families with warmth, dignity, and equal respect.\n\n"
            f"{hook}\n\n"
            f"We would be delighted to connect and share more details between our families if you feel our profiles align. Wishing your family peace and happiness!"
        )
    elif is_sibling:
        greeting = f"Hello!\n\nReally appreciate you managing this profile for your sister {name}. Her {occ_phrase} {loc_hook} and family background immediately caught my attention."
        body = (
            f"I am Pradeep (30, 6'0\", Senior Data Architect based in Hyderabad, 100% remote). Coming from a warm Telugu family, I deeply value family bonds, mutual encouragement, and shared growth.\n\n"
            f"{hook}\n\n"
            f"I believe a meaningful relationship is built on open communication, mutual respect, and emotional wavelength. Would be delighted to connect with your family's blessings to take this forward!"
        )
    else:
        salutation = f"Hi {first_name}!" if first_name and not first_name.startswith('SH') else "Hello!"
        greeting = f"{salutation}\n\nLoved reading your bio and career journey as a {occ_phrase} {loc_hook}."
        body = (
            f"As a 6'0\" Senior Data Architect based in Hyderabad with full remote flexibility, your grounded outlook and aspirations stood out.\n\n"
            f"{hook}\n\n"
            f"I lead a healthy, active lifestyle (clean vegetarian, fitness-focused), valuing intellectual wavelength, emotional maturity, and equal companionship with zero male ego. "
            f"For me, marriage is a genuine equal partnership of deep loyalty, celebrating each other's individuality, and keeping both sets of parents close.\n\n"
            f"Would love to connect and see if our goals and wavelength align. Wishing you a wonderful week ahead! 😊"
        )

    return f"{greeting}\n\n{body}"

def process_candidates():
    print(f"Loading raw search data from {RAW_SEARCH_JSON}...")
    with open(RAW_SEARCH_JSON, 'r', encoding='utf-8') as f:
        items = json.load(f)

    curated = []
    sc_excluded = []
    idx = 1

    for it in items:
        basic = it.get('basic', {})
        account = it.get('account', {})
        doctrine = it.get('doctrine', {})
        location = it.get('location', {})
        profession = it.get('profession', {})
        education = it.get('education', {})
        family = it.get('family', {})
        trait = it.get('trait', {})
        photo_details = it.get('photo_details', {})
        rel_actions = it.get('relationship_actions', {})
        derived_text = it.get('derived_text', {})

        pid = account.get('memberlogin') or basic.get('username') or ''
        username = basic.get('username') or pid
        raw_name = basic.get('display_name') or ''
        name = raw_name if raw_name and raw_name.lower() != 'null' else username
        first_name = basic.get('first_name') or (name.split()[0] if name else '')

        caste = doctrine.get('caste', '')
        sub_caste = doctrine.get('sub_caste', '')
        comm_blob = f"{caste} {sub_caste}"

        # Strict SC/ST filter
        if SC_PATTERNS.search(comm_blob):
            sc_excluded.append({
                'profile_id': pid,
                'name': name,
                'caste': caste,
                'sub_caste': sub_caste
            })
            continue

        age = basic.get('age') or 27
        height_inches = it.get('appearance', {}).get('height') or 64
        height_formatted = format_height(height_inches)

        city = location.get('city') or ''
        state = location.get('state') or ''
        country = location.get('country') or 'India'

        occ = profession.get('occupation') or ''
        employer = profession.get('employer') or ''
        income = profession.get('income') or 'INR 15 Lakh to 20 Lakh'

        edu = education.get('education') or ''
        college = education.get('college_1') or ''

        managed_by = account.get('posted_by') or 'Self'
        diet = it.get('lifestyle', {}).get('diet') or 'Non-Veg'
        about_me = trait.get('about_me') or ''
        if about_me.lower() == 'null':
            about_me = ''

        family_str = derived_text.get('family_details', {}).get('details') or ''

        photo_url = ''
        photos = photo_details.get('photos', [])
        if photos and isinstance(photos, list):
            p0 = photos[0]
            domain = p0.get('domain_name') or 'https://img3.shaadi.com'
            rel = p0.get('250X310') or p0.get('medium') or p0.get('semilarge') or ''
            if rel:
                photo_url = f"{domain}{rel}" if not rel.startswith('http') else rel

        if not photo_url:
            photo_url = 'https://img3.shaadi.com/imgs/my-shaadi/avatar-female.png'

        cand = {
            'Index': idx,
            'Profile_ID': pid,
            'Username': username,
            'Name': name,
            'First_Name': first_name,
            'Age': int(age) if str(age).isdigit() else 27,
            'Height': height_formatted,
            'Height_Inches': height_inches,
            'Caste': caste if caste else 'Telugu',
            'Sub_Caste': sub_caste if sub_caste and sub_caste != '-' else '',
            'Mother_Tongue': 'Telugu',
            'City': city,
            'State': state,
            'Country': country,
            'Education': edu,
            'College': college,
            'Occupation': occ,
            'Employer': employer,
            'Annual_Salary': income,
            'Managed_By': managed_by,
            'Diet': diet,
            'About_Me': about_me,
            'Family_Details': family_str,
            'Photo_URL': photo_url,
            'Profile_URL': f"https://my.shaadi.com/profile?profileid={pid}",
            'Contacts_Status': rel_actions.get('contacts_status', 'not_contacted'),
            'Selected': True,
            'Status': 'Pending Review'
        }

        cand['Tailored_Message'] = build_high_eq_message(cand)
        curated.append(cand)
        idx += 1

    print(f"Processed: Total Raw={len(items)}, SC Excluded={len(sc_excluded)}, Curated Non-SC={len(curated)}")

    with open(OUTPUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(curated, f, indent=2, ensure_ascii=False)
    print(f"✅ Saved curated JSON to {OUTPUT_JSON}")

    # Save to both worktree and workspace data dir
    alt_json = '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data/telugu_elite_78_curated.json'
    try:
        with open(alt_json, 'w', encoding='utf-8') as f:
            json.dump(curated, f, indent=2, ensure_ascii=False)
        print(f"✅ Synced to worktree: {alt_json}")
    except Exception as e:
        print(f"Sync warning: {e}")

    df = pd.DataFrame(curated)
    excel_cols = [
        'Index', 'Profile_ID', 'Name', 'Age', 'Height', 'Caste', 'Sub_Caste',
        'City', 'State', 'Education', 'College', 'Occupation', 'Employer',
        'Annual_Salary', 'Managed_By', 'Diet', 'Status', 'Selected',
        'Profile_URL', 'Tailored_Message'
    ]
    df_clean = df[[c for c in excel_cols if c in df.columns]]
    df_clean.to_excel(OUTPUT_EXCEL, index=False)
    print(f"✅ Saved curated Excel Tracker to {OUTPUT_EXCEL}")

    alt_excel = '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data/Telugu_Elite_78_Curated_Tracker.xlsx'
    try:
        df_clean.to_excel(alt_excel, index=False)
        print(f"✅ Synced Excel to worktree: {alt_excel}")
    except Exception as e:
        print(f"Sync warning: {e}")

    generate_dashboard_html(curated, len(items), len(sc_excluded))

def generate_dashboard_html(candidates, total_raw, total_sc_excluded):
    cand_json_str = json.dumps(candidates, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="en" class="h-full bg-[#070a12] text-slate-100">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Telugu Elite Match Pool (INR 15L - 30L) • Interactive Review & Validation</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Inter:wght@400;500;600;700&display=swap');
    body {{ font-family: 'Inter', sans-serif; background: #070a12; color: #f1f5f9; }}
    h1, h2, h3, .font-heading {{ font-family: 'Outfit', sans-serif; }}
    .glass-card {{ background: rgba(15, 23, 42, 0.78); backdrop-filter: blur(16px); border: 1px solid rgba(255, 255, 255, 0.08); }}
    .glass-card-hover:hover {{ border-color: rgba(234, 179, 8, 0.4); transform: translateY(-2px); box-shadow: 0 10px 30px -10px rgba(234, 179, 8, 0.15); }}
    .card-deleted {{ opacity: 0.35 !important; filter: grayscale(1) !important; border-color: rgba(239, 68, 68, 0.3) !important; background: rgba(20, 10, 10, 0.6) !important; }}
    .custom-scrollbar::-webkit-scrollbar {{ width: 6px; height: 6px; }}
    .custom-scrollbar::-webkit-scrollbar-track {{ background: rgba(15, 23, 42, 0.6); }}
    .custom-scrollbar::-webkit-scrollbar-thumb {{ background: rgba(234, 179, 8, 0.3); border-radius: 9999px; }}
  </style>

  <script>
    if (window.self !== window.top) {{
      document.documentElement.classList.add('in-portal-iframe');
    }}
  </script>
  <style>
    .in-portal-iframe .standalone-nav-bar {{ display: none !important; }}
    .in-portal-iframe body {{ padding-top: 8px !important; }}
  </style>
</head>
<body class="min-h-full flex flex-col p-4 md:p-8 bg-[#070a12]">

  <!-- STANDALONE NAV BAR -->
  <header class="mb-6">
    <div class="flex flex-wrap items-center justify-between gap-4 p-4 rounded-2xl glass-card border-b border-white/10 mb-6 standalone-nav-bar">
      <div class="flex flex-wrap items-center gap-2">
        <a href="Shaadi_Suite_Portal.html" class="px-3.5 py-2 rounded-xl text-xs font-semibold text-slate-300 hover:text-white hover:bg-slate-800 transition flex items-center gap-1.5">
          <span>🏠</span> Shaadi Suite Pro Portal
        </a>
        <a href="Shaadi_Telugu_Elite_Review.html" class="px-4 py-2 rounded-xl text-xs font-bold bg-gradient-to-r from-amber-500 to-amber-600 text-slate-950 shadow-lg shadow-amber-500/25 transition ring-1 ring-white/20">
          🎯 Telugu Elite Pool ({len(candidates)})
        </a>
        <a href="Shaadi_180_Elite_33_Gunas_Review.html" class="px-3.5 py-2 rounded-xl text-xs font-medium text-slate-400 hover:text-white hover:bg-slate-800 transition">
          ⭐ 33 Gunas Elite (184)
        </a>
        <a href="Shaadi_Live_Dashboard.html" class="px-3.5 py-2 rounded-xl text-xs font-medium text-slate-400 hover:text-white hover:bg-slate-800 transition">
          💍 Master Outreach
        </a>
      </div>
      <div class="flex items-center gap-2 text-xs font-mono text-emerald-400 bg-emerald-500/10 px-3 py-1.5 rounded-xl border border-emerald-500/20">
        <span class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span> VALIDATION ACTIVE
      </div>
    </div>

    <!-- MAIN DASHBOARD BANNER -->
    <div class="glass-card rounded-2xl p-6 border border-white/10 shadow-2xl relative overflow-hidden">
      <div class="absolute -top-24 -right-24 w-80 h-80 rounded-full bg-gradient-to-br from-amber-500/10 via-rose-500/10 to-transparent blur-3xl pointer-events-none"></div>

      <div class="flex flex-wrap items-center justify-between gap-4 mb-4">
        <div class="flex items-center gap-3">
          <div class="w-12 h-12 rounded-2xl bg-gradient-to-tr from-amber-500 to-rose-600 flex items-center justify-center text-2xl shadow-lg shadow-amber-500/20">
            🎯
          </div>
          <div>
            <div class="flex items-center gap-2">
              <h1 class="text-2xl font-bold font-heading text-white">Telugu Elite Candidates (INR 15L - 30L)</h1>
              <span class="px-2.5 py-0.5 rounded-full text-[10px] font-mono font-bold bg-amber-500/20 text-amber-300 border border-amber-500/30 uppercase tracking-wider">
                Non-SC Filtered
              </span>
              <span class="px-2.5 py-0.5 rounded-full text-[10px] font-mono font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
                🛡️ VALIDATION MODE (Nothing Sent)
              </span>
            </div>
            <p class="text-xs text-slate-400 mt-0.5">
              Refined Advanced Search &bull; Exact 78 Profiles &bull; {total_sc_excluded} SC Profiles Filtered Out &bull; {len(candidates)} Active High-EQ Candidates
            </p>
          </div>
        </div>

        <!-- ACTION BUTTONS -->
        <div class="flex items-center gap-2">
          <button onclick="copySelectedPids()" class="px-3.5 py-2 rounded-xl text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-slate-200 border border-white/10 hover:border-white/20 transition flex items-center gap-1.5 shadow">
            📋 Copy Selected PIDs
          </button>
          <button onclick="exportValidatedJson()" class="px-3.5 py-2 rounded-xl text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-slate-200 border border-white/10 hover:border-white/20 transition flex items-center gap-1.5 shadow">
            💾 Export JSON
          </button>
          <a href="../data/Telugu_Elite_78_Curated_Tracker.xlsx" download class="px-3.5 py-2 rounded-xl text-xs font-semibold bg-emerald-600/30 hover:bg-emerald-600/50 text-emerald-300 border border-emerald-500/30 transition flex items-center gap-1.5 shadow">
            📊 Download Excel
          </a>
        </div>
      </div>

      <!-- METRIC CHIPS -->
      <div class="grid grid-cols-2 sm:grid-cols-4 md:grid-cols-6 gap-3 pt-3 border-t border-white/10 text-xs">
        <div class="p-2.5 rounded-xl bg-slate-900/60 border border-white/5">
          <div class="text-[10px] text-slate-400 uppercase font-mono">Raw Search</div>
          <div class="text-lg font-bold text-white font-heading">{total_raw} Profiles</div>
        </div>
        <div class="p-2.5 rounded-xl bg-slate-900/60 border border-rose-500/20">
          <div class="text-[10px] text-rose-400 uppercase font-mono">SC Filtered</div>
          <div class="text-lg font-bold text-rose-300 font-heading">-{total_sc_excluded} Excluded</div>
        </div>
        <div class="p-2.5 rounded-xl bg-slate-900/60 border border-amber-500/20">
          <div class="text-[10px] text-amber-400 uppercase font-mono">Curated Non-SC</div>
          <div class="text-lg font-bold text-amber-300 font-heading">{len(candidates)} Total</div>
        </div>
        <div class="p-2.5 rounded-xl bg-slate-900/60 border border-emerald-500/20">
          <div class="text-[10px] text-emerald-400 uppercase font-mono">Selected (Ready)</div>
          <div id="stat-selected" class="text-lg font-bold text-emerald-300 font-heading">{len(candidates)} Ready</div>
        </div>
        <div class="p-2.5 rounded-xl bg-slate-900/60 border border-white/5">
          <div class="text-[10px] text-slate-400 uppercase font-mono">Deleted / Removed</div>
          <div id="stat-deleted" class="text-lg font-bold text-slate-400 font-heading">0 Excluded</div>
        </div>
        <div class="p-2.5 rounded-xl bg-slate-900/60 border border-white/5">
          <div class="text-[10px] text-slate-400 uppercase font-mono">Income Range</div>
          <div class="text-lg font-bold text-sky-300 font-heading">15L - 30L</div>
        </div>
      </div>
    </div>
  </header>

  <!-- CONTROLS & FILTERS -->
  <section class="mb-6 flex flex-wrap items-center justify-between gap-3 glass-card rounded-2xl p-4 border border-white/10">
    <div class="flex-1 min-w-[280px]">
      <div class="relative">
        <span class="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-500 text-sm">🔍</span>
        <input 
          type="text" 
          id="searchInput" 
          oninput="filterCards()" 
          placeholder="Search by Name, Company, College, Caste, City, Occupation..."
          class="w-full bg-slate-950/80 border border-white/10 rounded-xl pl-9 pr-4 py-2 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-amber-400 transition"
        >
      </div>
    </div>

    <!-- FILTER BUTTONS -->
    <div class="flex flex-wrap items-center gap-2 text-xs">
      <button onclick="setFilter('all')" id="btn-filter-all" class="filter-btn active px-3 py-1.5 rounded-lg bg-amber-500 text-slate-950 font-bold transition">
        All ({len(candidates)})
      </button>
      <button onclick="setFilter('hyd')" id="btn-filter-hyd" class="filter-btn px-3 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-slate-300 border border-white/10 transition">
        Hyderabad
      </button>
      <button onclick="setFilter('blr')" id="btn-filter-blr" class="filter-btn px-3 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-slate-300 border border-white/10 transition">
        Bengaluru
      </button>
      <button onclick="setFilter('parent')" id="btn-filter-parent" class="filter-btn px-3 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-slate-300 border border-white/10 transition">
        Parents (46)
      </button>
      <button onclick="setFilter('self')" id="btn-filter-self" class="filter-btn px-3 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-slate-300 border border-white/10 transition">
        Self (19)
      </button>

      <div class="h-4 w-px bg-white/10 mx-1"></div>

      <button onclick="selectAll()" class="px-2.5 py-1.5 rounded-lg text-xs text-slate-300 hover:text-white hover:bg-slate-800 transition">
        Select All
      </button>
      <button onclick="deselectAll()" class="px-2.5 py-1.5 rounded-lg text-xs text-slate-300 hover:text-white hover:bg-slate-800 transition">
        Deselect All
      </button>
      <button onclick="restoreAllDeleted()" class="px-2.5 py-1.5 rounded-lg text-xs text-amber-400 hover:bg-amber-500/10 rounded-lg transition">
        ↺ Undo All Deletions
      </button>
    </div>
  </section>

  <!-- CANDIDATES GRID -->
  <main id="candidatesGrid" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
    <!-- Rendered via JS -->
  </main>

  <!-- MODAL FOR EDITING MESSAGE -->
  <div id="editModal" class="fixed inset-0 bg-black/80 backdrop-blur-sm z-50 flex items-center justify-center p-4 hidden">
    <div class="glass-card rounded-2xl max-w-2xl w-full p-6 border border-white/15 shadow-2xl flex flex-col gap-4">
      <div class="flex items-center justify-between">
        <h3 id="modalTitle" class="text-base font-bold text-white font-heading">Edit Personalized Message</h3>
        <button onclick="closeModal()" class="text-slate-400 hover:text-white text-lg">✕</button>
      </div>
      <p class="text-xs text-slate-400">Make direct adjustments to the tailored high-EQ note for this candidate.</p>
      <textarea id="modalTextarea" rows="10" class="w-full bg-slate-950 border border-white/10 rounded-xl p-3 text-xs text-slate-200 font-mono leading-relaxed focus:outline-none focus:border-amber-400"></textarea>
      <div class="flex justify-end gap-2">
        <button onclick="closeModal()" class="px-4 py-2 rounded-xl text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-slate-300 transition">Cancel</button>
        <button onclick="saveModalEdit()" class="px-4 py-2 rounded-xl text-xs font-semibold bg-amber-500 hover:bg-amber-400 text-slate-950 font-bold transition">Save Changes</button>
      </div>
    </div>
  </div>

  <script>
    const candidates = {cand_json_str};
    let activeFilter = 'all';
    let currentEditIdx = null;

    function renderCards() {{
      const grid = document.getElementById('candidatesGrid');
      const search = document.getElementById('searchInput').value.toLowerCase().trim();
      let html = '';
      let visibleCount = 0;

      candidates.forEach((c, idx) => {{
        if (activeFilter === 'hyd' && !c.City.toLowerCase().includes('hyderabad')) return;
        if (activeFilter === 'blr' && !c.City.toLowerCase().includes('bengaluru') && !c.City.toLowerCase().includes('bangalore')) return;
        if (activeFilter === 'parent' && !c.Managed_By.toLowerCase().includes('parent') && !c.Managed_By.toLowerCase().includes('guardian')) return;
        if (activeFilter === 'self' && !c.Managed_By.toLowerCase().includes('self')) return;

        const searchBlob = `${{c.Name}} ${{c.Profile_ID}} ${{c.Caste}} ${{c.Occupation}} ${{c.Employer}} ${{c.Education}} ${{c.College}} ${{c.City}} ${{c.Annual_Salary}} ${{c.About_Me}}`.toLowerCase();
        if (search && !searchBlob.includes(search)) return;

        visibleCount++;
        const isDeleted = !c.Selected;
        const cardClass = isDeleted ? 'card-deleted' : 'glass-card-hover';

        html += `
          <div id="card-${{idx}}" class="glass-card ${{cardClass}} rounded-2xl p-5 border flex flex-col justify-between transition-all duration-200">
            <div>
              <div class="flex items-start justify-between gap-2 mb-3">
                <div class="flex items-center gap-2">
                  <input 
                    type="checkbox" 
                    id="chk-${{idx}}" 
                    ${{c.Selected ? 'checked' : ''}} 
                    onchange="toggleSelect(${{idx}})" 
                    class="w-4 h-4 rounded text-amber-500 bg-slate-900 border-white/20 focus:ring-0 cursor-pointer"
                  >
                  <span class="text-[10px] font-mono font-bold px-2 py-0.5 rounded bg-slate-800 text-amber-300 border border-white/10">
                    #${{c.Index}}
                  </span>
                  <span class="text-[10px] font-bold px-2 py-0.5 rounded ${{c.Managed_By.includes('Parent') ? 'bg-indigo-500/20 text-indigo-300 border border-indigo-500/30' : 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/30'}}">
                    ${{c.Managed_By}}
                  </span>
                </div>

                <div>
                  ${{isDeleted ? `
                    <button onclick="restoreCandidate(${{idx}})" class="px-2.5 py-1 rounded-lg text-[10px] font-bold bg-amber-500/20 hover:bg-amber-500/30 text-amber-300 border border-amber-500/40 transition">
                      ↺ Restore
                    </button>
                  ` : `
                    <button onclick="deleteCandidate(${{idx}})" title="Delete / Exclude from campaign" class="px-2 py-1 rounded-lg text-[10px] font-bold bg-rose-500/10 hover:bg-rose-500/20 text-rose-400 hover:text-rose-300 border border-rose-500/20 transition flex items-center gap-1">
                      <span>🗑️</span> Delete
                    </button>
                  `}}
                </div>
              </div>

              <div class="flex items-start gap-3.5 mb-3.5">
                <img 
                  src="${{c.Photo_URL}}" 
                  alt="${{c.Name}}" 
                  onerror="this.src='https://img3.shaadi.com/imgs/my-shaadi/avatar-female.png'"
                  class="w-16 h-20 rounded-xl object-cover bg-slate-800 border border-white/10 shrink-0 shadow"
                >
                <div class="min-w-0 flex-1">
                  <div class="flex items-center gap-1.5 flex-wrap">
                    <h3 class="font-bold text-white text-sm truncate font-heading">${{c.Name}}</h3>
                    <a href="${{c.Profile_URL}}" target="_blank" class="text-[10px] font-mono text-slate-400 hover:text-amber-300 underline">
                      ${{c.Profile_ID}} ↗
                    </a>
                  </div>
                  <p class="text-xs text-slate-300 mt-0.5">${{c.Age}} yrs &bull; ${{c.Height}}</p>
                  <p class="text-xs text-amber-200/90 font-medium truncate mt-0.5">${{c.Caste}} ${{c.Sub_Caste ? '&bull; ' + c.Sub_Caste : ''}}</p>
                  <p class="text-xs text-slate-400 truncate mt-0.5">📍 ${{c.City}}, ${{c.State}}</p>
                </div>
              </div>

              <div class="space-y-1 mb-3 text-xs bg-slate-900/60 rounded-xl p-2.5 border border-white/5">
                <div class="flex items-center justify-between text-slate-300">
                  <span class="text-slate-400 text-[11px]">💼 Profession:</span>
                  <span class="font-semibold text-white truncate max-w-[180px]">${{c.Occupation || 'Professional'}}</span>
                </div>
                ${{c.Employer ? `
                  <div class="flex items-center justify-between text-slate-300">
                    <span class="text-slate-400 text-[11px]">🏢 Company:</span>
                    <span class="text-slate-200 truncate max-w-[180px]">${{c.Employer}}</span>
                  </div>
                ` : ''}}
                <div class="flex items-center justify-between text-slate-300">
                  <span class="text-slate-400 text-[11px]">🎓 Education:</span>
                  <span class="text-slate-200 truncate max-w-[180px]">${{c.Education || 'Graduate'}} ${{c.College ? '(' + c.College + ')' : ''}}</span>
                </div>
                <div class="flex items-center justify-between text-slate-300">
                  <span class="text-slate-400 text-[11px]">💰 Income:</span>
                  <span class="font-bold text-emerald-400">${{c.Annual_Salary}}</span>
                </div>
              </div>

              ${{c.About_Me ? `
                <div class="mb-3 text-[11px] text-slate-400 bg-slate-950/40 p-2 rounded-lg border border-white/5 line-clamp-2 italic">
                  "${{c.About_Me}}"
                </div>
              ` : ''}}

              <div class="mb-3 bg-gradient-to-br from-amber-500/5 to-rose-500/5 rounded-xl p-3 border border-amber-500/20">
                <div class="flex items-center justify-between mb-1.5">
                  <span class="text-[10px] font-bold text-amber-300 flex items-center gap-1 uppercase tracking-wider">
                    <span>✨</span> Bespoke High-EQ Message
                  </span>
                  <div class="flex items-center gap-1.5">
                    <button onclick="copyMessage(${{idx}})" class="text-[10px] text-slate-400 hover:text-white px-1.5 py-0.5 rounded bg-slate-800 transition">Copy</button>
                    <button onclick="openEditModal(${{idx}})" class="text-[10px] text-amber-400 hover:text-amber-300 px-1.5 py-0.5 rounded bg-slate-800 transition">Edit</button>
                  </div>
                </div>
                <p id="msg-text-${{idx}}" class="text-[11px] text-slate-300 font-mono leading-relaxed max-h-28 overflow-y-auto custom-scrollbar whitespace-pre-wrap pr-1">
${{c.Tailored_Message}}
                </p>
              </div>
            </div>

            <div class="pt-2 border-t border-white/5 flex items-center justify-between text-[11px]">
              <span class="${{isDeleted ? 'text-rose-400 font-semibold' : 'text-emerald-400 font-semibold'}}">
                ${{isDeleted ? '❌ Excluded / Deleted' : '✅ Ready for Dispatch'}}
              </span>
              <a href="${{c.Profile_URL}}" target="_blank" class="text-slate-400 hover:text-white transition flex items-center gap-1">
                <span>View on Shaadi</span> &rarr;
              </a>
            </div>
          </div>
        `;
      }});

      if (visibleCount === 0) {{
        grid.innerHTML = '<div class="col-span-full py-16 text-center text-slate-400 glass-card rounded-2xl"><p class="text-3xl mb-2">🔍</p><p class="text-sm font-semibold text-white">No candidates match your current filter.</p></div>';
      }} else {{
        grid.innerHTML = html;
      }}

      updateSummaryCounts();
    }}

    function deleteCandidate(idx) {{
      candidates[idx].Selected = false;
      candidates[idx].Status = 'Excluded by User';
      renderCards();
    }}

    function restoreCandidate(idx) {{
      candidates[idx].Selected = true;
      candidates[idx].Status = 'Pending Review';
      renderCards();
    }}

    function toggleSelect(idx) {{
      candidates[idx].Selected = !candidates[idx].Selected;
      candidates[idx].Status = candidates[idx].Selected ? 'Pending Review' : 'Excluded by User';
      renderCards();
    }}

    function selectAll() {{
      candidates.forEach(c => {{ c.Selected = true; c.Status = 'Pending Review'; }});
      renderCards();
    }}

    function deselectAll() {{
      candidates.forEach(c => {{ c.Selected = false; c.Status = 'Excluded by User'; }});
      renderCards();
    }}

    function restoreAllDeleted() {{
      candidates.forEach(c => {{ c.Selected = true; c.Status = 'Pending Review'; }});
      renderCards();
    }}

    function updateSummaryCounts() {{
      const selected = candidates.filter(c => c.Selected).length;
      const deleted = candidates.filter(c => !c.Selected).length;
      document.getElementById('stat-selected').innerText = `${{selected}} Ready`;
      document.getElementById('stat-deleted').innerText = `${{deleted}} Excluded`;
    }}

    function setFilter(flt) {{
      activeFilter = flt;
      document.querySelectorAll('.filter-btn').forEach(b => {{
        b.classList.remove('bg-amber-500', 'text-slate-950', 'font-bold');
        b.classList.add('bg-slate-900', 'text-slate-300');
      }});
      const activeBtn = document.getElementById('btn-filter-' + flt);
      if (activeBtn) {{
        activeBtn.classList.remove('bg-slate-900', 'text-slate-300');
        activeBtn.classList.add('bg-amber-500', 'text-slate-950', 'font-bold');
      }}
      renderCards();
    }}

    function filterCards() {{
      renderCards();
    }}

    function copyMessage(idx) {{
      const msg = candidates[idx].Tailored_Message;
      navigator.clipboard.writeText(msg).then(() => {{
        alert('Personalized note copied to clipboard!');
      }});
    }}

    function copySelectedPids() {{
      const selected = candidates.filter(c => c.Selected).map(c => c.Profile_ID);
      if (selected.length === 0) {{
        alert('No profiles currently selected.');
        return;
      }}
      navigator.clipboard.writeText(selected.join(',')).then(() => {{
        alert(`Copied ${{selected.length}} selected Profile IDs to clipboard!`);
      }});
    }}

    function exportValidatedJson() {{
      const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(candidates, null, 2));
      const dlAnchor = document.createElement('a');
      dlAnchor.setAttribute("href", dataStr);
      dlAnchor.setAttribute("download", "telugu_elite_validated_selection.json");
      dlAnchor.click();
    }}

    function openEditModal(idx) {{
      currentEditIdx = idx;
      document.getElementById('modalTitle').innerText = `Edit Note for ${{candidates[idx].Name}} (${{candidates[idx].Profile_ID}})`;
      document.getElementById('modalTextarea').value = candidates[idx].Tailored_Message;
      document.getElementById('editModal').classList.remove('hidden');
    }}

    function closeModal() {{
      document.getElementById('editModal').classList.add('hidden');
      currentEditIdx = null;
    }}

    function saveModalEdit() {{
      if (currentEditIdx !== null) {{
        candidates[currentEditIdx].Tailored_Message = document.getElementById('modalTextarea').value;
        renderCards();
      }}
      closeModal();
    }}

    renderCards();
  </script>
</body>
</html>
"""
    with open(OUTPUT_HTML, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"✅ Saved HTML to {OUTPUT_HTML}")

    alt_html = '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/dashboard/Shaadi_Telugu_Elite_Review.html'
    try:
        with open(alt_html, 'w', encoding='utf-8') as f:
            f.write(html)
        print(f"✅ Synced HTML to worktree: {alt_html}")
    except Exception as e:
        print(f"Sync warning: {e}")

if __name__ == '__main__':
    process_candidates()
