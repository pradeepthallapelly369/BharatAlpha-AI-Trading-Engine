# 📘 Shaadi Executive Analytics Dashboard: Architecture, System Notes & AI Enhancement Guide

> **Target Audience:** Future AI Agents, Senior BI Engineers, and Developers.  
> **Purpose:** Comprehensive technical manual explaining the design, data architecture, frontend state management, automation engines, and step-by-step instructions for modifying and extending the dashboard.

---

## 1. System Mission & Core Overview

The **Shaadi Executive Analytics Dashboard** is an enterprise-grade matrimonial decision intelligence platform modeled after McKinsey executive briefings and Qlik Sense multidimensional BI cockpits.

### Key Objectives:
1. Provide unified visibility across **5,007 scanned beacon profiles**, **1,270 delivered invitations**, **119 WhatsApp/phone CRM contacts**, and **378 decided responses**.
2. Identify high-conversion profile attributes (profession, age, location, community, education) using **Wilson 95% Confidence Intervals** and **BCG 4-Quadrant Scatter Matrices**.
3. Triage pending invitations across **4 aging buckets (1–7d, 8–15d, 16–30d, 30+d)** to prevent daily quota exhaustion.
4. Deliver an offline-capable, standalone Single Page Application (SPA) with zero external build step dependencies, complete with SheetJS Excel export and Astrological Kundali Dossier modals.

---

## 2. Directory Structure & Key Artifacts

```
/home/upc/shaadi-worktree/
│
├── partner_search_executive_dashboard.html    # Primary compiled standalone dashboard (1.79 MB)
├── dashboard.html                             # Root alias for live local server
├── index.html                                 # Default entry point on port 8090
├── Shaadi_Tableau_Analytics_Master.xlsx       # Multi-sheet Excel workbook for Tableau / Power BI
│
├── tableau_*.csv                              # 6 Normalized Relational CSV Exports:
│   ├── tableau_profile_master.csv             # 1,270 profiles with 24 analytical dimensions
│   ├── tableau_invitation_transactions.csv    # 1,270 transactions partitioned by month & day
│   ├── tableau_conversation_crm.csv           # 119 WhatsApp & Chat CRM dialogues
│   ├── tableau_pending_aging.csv              # 845 pending profiles with recovery probabilities
│   ├── tableau_acceptance_matrix_summary.csv  # 219 multidimensional aggregations with Wilson CIs
│   └── tableau_funnel_stages.csv              # 6 conversion funnel stages
│
├── run_master_hourly_automation.sh            # Orchestrator running hourly via cron (0 * * * *)
│
├── scripts/
│   ├── export_tableau_data.py                 # Generates all Tableau CSVs and Master Excel
│   ├── cloud/
│   │   └── deploy_to_cloud_vps.sh             # 1-command 24/7 cloud deployment for AWS/Oracle VM
│   └── parts/                                 # Modular Python generator files (compiles into HTML):
│       ├── assemble.py                        # Master compiler linking all parts into target HTMLs
│       ├── head.py                            # HTML <head>, Tailwind config, Chart.js, SheetJS, CSS
│       ├── header.py                          # Executive branding bar, candidate chip, theme toggle
│       ├── slicers.py                         # Sticky multi-dimensional filter bar & tag badges
│       ├── nav.py                             # 14 Navigation tab buttons
│       ├── tabs_overview.py                   # 14 KPI cards, Performance banner, Status donut, AI insights
│       ├── tabs_bi_studio.py                  # Qlik Sense Studio: BCG scatter, Radar, Waterfall, Heatmap, What-If
│       ├── tabs_funnel.py                     # 6-Stage conversion funnel & bottleneck diagnostics
│       ├── tabs_intelligence.py               # Acceptance/rejection drivers & odds ratio matrix
│       ├── tabs_demographics.py               # 6 Age cohorts & endogamy vs exogamy analysis
│       ├── tabs_geography.py                  # Domestic vs International, state rankings & heatmaps
│       ├── tabs_profession_income.py          # Tech vs Non-tech, hypergamy, 7 income brackets
│       ├── tabs_education.py                  # Degree analysis (B.Tech, MS, MBA, MBBS) & response velocities
│       ├── tabs_conversations.py              # WhatsApp CRM leaderboard & dialogue depth analysis
│       ├── tabs_time_trends.py                # Daily time-series spline & Day-of-Week response analysis
│       ├── tabs_profile_explorer.py           # Sortable, searchable, paginated data grid with SheetJS export
│       ├── tabs_probability_matrix.py         # Multi-dimensional matrix with Wilson 95% CIs
│       ├── tabs_executive_summary.py          # 4 Pending aging buckets, strategy scorecard, recommendations
│       ├── tabs_data_model.py                 # Star Schema ER diagram & drag-and-drop CSV/XLSX uploader
│       ├── modal_dossier.py                   # Candidate Dossier modal (Kundali score, timeline, High-EQ copy)
│       └── client_js.py                       # All reactive client-side JavaScript logic (90 KB)
│
├── src/apps/shaadi-profile-toolkit/
│   ├── data/
│   │   ├── executive_analytics_dataset.json   # Normalized analytical master JSON
│   │   ├── shaadi_outreach_master.json        # 1,270 core evaluated profiles from live API
│   │   ├── shaadi_phone_directory.json        # 119 verified phone/WhatsApp contacts
│   │   ├── whatsapp_dispatched.json           # 114 dispatched WhatsApp outreach logs
│   │   └── shaadi_visited_beacons.json        # 5,007 scanned beacon profiles
│   └── scripts/
│       ├── refresh_shaadi_pipeline.py         # Polls Shaadi API (batches of 10) for live statuses
│       └── whatsapp_crm_sync.py               # Reconciles WhatsApp logs and phone directory
│
└── docs/
    ├── 24_7_CLOUD_AUTOMATION_GUIDE.md         # Complete guide to running engine when laptop is off
    ├── DASHBOARD_ARCHITECTURE_AND_AI_GUIDE.md # This document
    └── executive_report.html                  # Print/PDF-ready executive briefing report
```

---

## 3. Analytical Data Model & Mathematics

### The Star Schema
```
                      ┌──────────────────────┐
                      │  LOCATION_DIMENSION  │
                      └──────────┬───────────┘
                                 │
┌──────────────────────┐         │          ┌───────────────────────┐
│ PROFESSION_DIMENSION ├─────────┼──────────┤  EDUCATION_DIMENSION  │
└──────────────────────┘         │          └───────────────────────┘
                                 ▼
                     ┌───────────────────────┐
                     │    PROFILE_MASTER     │
                     │  (1,270 Core Entities)│
                     └───────────┬───────────┘
                                 │ 1:N
                                 ▼
                   ┌───────────────────────────┐
                   │  INVITATION_TRANSACTIONS  │
                   │   (Sent, Status, Dates)   │
                   └──────┬─────────────┬──────┘
                          │ 1:1         │ 1:1
                          ▼             ▼
             ┌─────────────────┐   ┌──────────────────────┐
             │ RESPONSE_HISTORY│   │ CONVERSATION_TRACKING│
             │ (Accepted/Dec)  │   │   (WhatsApp & Chat)  │
             └─────────────────┘   └──────────────────────┘
```

### Mathematical Definitions

1. **Decided Acceptance Rate ($\text{AR}_{\text{decided}}$):**
   $$\text{AR}_{\text{decided}} = \frac{\text{Accepted}}{\text{Accepted} + \text{Declined}} = \frac{30}{30 + 348} = 7.94\%$$

2. **Total Sent Acceptance Rate ($\text{AR}_{\text{total}}$):**
   $$\text{AR}_{\text{total}} = \frac{\text{Accepted}}{\text{Total Sent}} = \frac{30}{1,270} = 2.36\%$$

3. **Pending Inactivity Rate:**
   $$\text{PR} = \frac{\text{Pending}}{\text{Total Sent}} = \frac{892}{1,270} = 70.24\%$$

4. **Wilson Score Interval (95% Confidence):**
   To quantify statistical uncertainty on sample size $n$ with observed proportion $p = \frac{\text{Accepted}}{n}$:
   $$w = \frac{p + \frac{z^2}{2n} \pm z \sqrt{\frac{p(1-p)}{n} + \frac{z^2}{4n^2}}}{1 + \frac{z^2}{n}} \quad (z = 1.96)$$
   *Rule for AI:* Always present Wilson lower and upper bounds alongside sample size $N$ so the user does not mistake low-sample noise (e.g. 2 out of 3 = 66%) for true high probability.

---

## 4. Frontend Architecture & Client State Management

The dashboard runs as a reactive Single Page Application inside `partner_search_executive_dashboard.html`.

### Global State Variables (`client_js.py`):
* `masterData`: Parsed object from embedded `window.EXECUTIVE_ANALYTICS_DATA`.
* `currentProfiles`: Full active pool of candidate profiles (1,270).
* `filteredProfiles`: Sliced subset matching active user filters (recalculated on every filter change).
* `activeFilters`: Object holding current filter states:
  ```javascript
  { search: '', status: 'all', dateRange: 'all', ageGroup: 'all', caste: 'all', region: 'all', profession: 'all', income: 'all' }
  ```
* `chartInstances`: Registry of active Chart.js instances (`scatterPortfolioChart`, `radarProfileBenchmarkChart`, `waterfallPipelineChart`, etc.). When re-rendering, always check `if (chartInstances[id]) chartInstances[id].destroy()` before creating a new instance.

### Navigation Tab Switching (`switchTab`):
```javascript
function switchTab(tabId) {
  document.querySelectorAll('.tab-pane').forEach(el => el.classList.add('hidden'));
  const activePane = document.getElementById('tabContent-' + tabId);
  if (activePane) activePane.classList.remove('hidden');
  renderTabContent(tabId);
}
```

---

## 5. Step-by-Step Instructions for Future AI Modifications

### How to Add a New Tab:
1. **Create the Tab HTML File:**
   Create `scripts/parts/tabs_<new_name>.py` with a function `get_tab_<new_name>()` returning HTML wrapped in `<div id="tabContent-<new_name>" class="tab-pane hidden space-y-6">`.
2. **Add Navigation Button in `scripts/parts/nav.py`:**
   Add a `<button onclick="switchTab('<new_name>')" id="navBtn-<new_name>" class="nav-tab ...">`.
3. **Register in `scripts/parts/assemble.py`:**
   * Import `from scripts.parts.tabs_<new_name> import get_tab_<new_name>`.
   * Add `html_parts.append(get_tab_<new_name>())` inside `main()`.
4. **Implement Render Function in `scripts/parts/client_js.py`:**
   * In `renderTabContent(tabId)`, add: `else if (tabId === '<new_name>') render<NewName>Tab();`.
   * Implement `function render<NewName>Tab() { ... }`.
5. **Recompile and Validate:**
   Run `python3 -m scripts.parts.assemble`.
   Validate with:
   ```bash
   node -e "const fs = require('fs'); new Function(fs.readFileSync('partner_search_executive_dashboard.html','utf8').match(/<script[\s\S]*?<\/script>/gi)[5].replace(/<script[^>]*>/i,'').replace(/<\/script>/i,'')); console.log('Syntax OK!');"
   ```

### Critical Rules to Avoid Syntax Errors (Learned from Trajectory):
1. **Never use unescaped double quotes inside Python triple-quoted JavaScript strings.**
2. **Never create literal unescaped newlines inside JavaScript single-quoted strings:**
   * *Incorrect:* `labels: items.map(o => o.replace(' & ', ' &\n'))` (In Python, `\n` becomes a literal newline, breaking JS parsing).
   * *Correct:* `labels: items.map(o => o.replace(' & ', ' / '))`.
3. **Never embed dynamic variable interpolation inside inline HTML event handlers:**
   * *Incorrect:* `span.innerHTML = '...<button onclick="removeFilter(\'' + k + '\')">...'`
   * *Correct:* Create DOM elements directly:
     ```javascript
     const btn = document.createElement('button');
     btn.textContent = '×';
     btn.onclick = () => removeFilter(k);
     span.appendChild(btn);
     ```

---

## 6. 24/7 Automation Maintenance Runbook

### Local Pipeline (When Laptop is Running):
* Managed by **Cron** at `0 * * * *`:
  ```bash
  /home/upc/shaadi-worktree/run_master_hourly_automation.sh >> /home/upc/shaadi-worktree/logs/hourly_master.log 2>&1
  ```
* Daemons managed by **systemd --user**:
  - `shaadi-inbound.service` (listens for inbound chat replies)
  - `whatsapp-bridge.service` (maintains active WhatsApp Web session)
  - `shaadi-portal.service` (serves web app on port 8090)

### Cloud Pipeline (When Laptop is Off):
* Follow [docs/24_7_CLOUD_AUTOMATION_GUIDE.md](file:///home/upc/shaadi-worktree/docs/24_7_CLOUD_AUTOMATION_GUIDE.md).
* Run `./scripts/cloud/deploy_to_cloud_vps.sh` on an AWS or Oracle Cloud Always Free instance.
* Scan the QR code once via `journalctl --user -u whatsapp-bridge -f`. WhatsApp authentication persists indefinitely in `.wwebjs_auth/`.

---

## 7. Mandatory Executive Communication Rule (User Mandate)

> [!IMPORTANT]
> **STRICT COMMUNICATION DIRECTIVE: NEVER USE "NAMASTE" OR "NAMASTHE"**  
> * **Rationale:** For modern, urban, and metro-based professionals (Hyderabad, Bengaluru, USA, UK), greetings like *"Namaste"* or *"Namasthe"* read as archaic, excessively formal, synthetic, or weird.
> * **Approved Greetings:**
>   - **Candidate-Managed (Self):** Always use natural, clean greetings: *"Hi [First Name],"* or *"Hello [First Name],"*.
>   - **Parent-Managed (Parents/Family):** Use respectful contemporary greetings: *"Hello Uncle & Aunty,"* or *"Hello [Family Name] Family,"*.
>   - **WhatsApp & SMS:** *"Hello! Greetings from Pradeep Thallapelly & family."* or *"Hi [First Name], hope you're having a good week."*.
> * **Enforcement:** Every AI agent, automated outreach script, auto-responder daemon, and communication draft must strictly adhere to this rule.
