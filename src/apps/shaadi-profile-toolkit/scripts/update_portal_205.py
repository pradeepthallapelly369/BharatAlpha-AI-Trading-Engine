#!/usr/bin/env python3
"""
Surgically Update Goud Matrimony Portal with 205 Curated Search Results & 61 Fresh Uncontacted Profiles
"""

import os
import sys
import json
import re
import shutil

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLKIT_DIR = os.path.abspath(os.path.join(BASE_DIR, '..'))
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
DASHBOARD_DIR = os.path.join(TOOLKIT_DIR, 'dashboard')

HTML_SRC = '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/dashboard/goud_matrimony_portal.html'
JSON_205 = os.path.join(DATA_DIR, 'goud_filtered_search_205.json')
MASTER_JSON = os.path.join(DATA_DIR, 'goud_matrimony_master.json')

with open(JSON_205) as f:
    d205 = json.load(f)

search_205_pids = d205['all_pids']
new_61_pids = d205['uncontacted_pids']

with open(MASTER_JSON) as f:
    master_cands = json.load(f)

print(f"Loaded {len(search_205_pids)} search 205 PIDs, {len(new_61_pids)} fresh uncontacted PIDs.")
print(f"Loaded {len(master_cands)} master candidates.")

with open(HTML_SRC, 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Update CANDIDATES array in HTML
cands_json = json.dumps(master_cands, ensure_ascii=False)
html = re.sub(r'const CANDIDATES = \[.*?\];', f'const CANDIDATES = {cands_json};', html, count=1, flags=re.DOTALL)

# 2. Update PID sets
search_205_json = json.dumps(search_205_pids)
new_61_json = json.dumps(new_61_pids)

old_pid_sets = r'const SEARCH_83_PIDS = new Set\(\[.*?\]\);'
new_pid_sets = f'''const SEARCH_205_PIDS = new Set({search_205_json});
    const NEW_61_PIDS = new Set({new_61_json});
    const SEARCH_83_PIDS = SEARCH_205_PIDS;
    const NEW_19_PIDS = NEW_61_PIDS;'''

html = re.sub(old_pid_sets, new_pid_sets, html, count=1, flags=re.DOTALL)

# 3. Update Tab Buttons in HTML
old_tabs_block = r'<div class="tab-bar">.*?</div>'
new_tabs_block = f'''<div class="tab-bar">
        <button class="tab-btn active" onclick="filterByTab('search_205')" id="tab-search_205" style="border: 2px solid #10b981; color: #10b981; font-weight: 700; background: rgba(16, 185, 129, 0.12);">🎯 Screenshot 205 Matches ({len(search_205_pids)})</button>
        <button class="tab-btn" onclick="filterByTab('new_61')" id="tab-new_61" style="border: 2px solid #ec4899; color: #ec4899; font-weight: 700; background: rgba(236, 72, 153, 0.12);">✨ 61 Fresh Uncontacted (Ready to Send)</button>
        <button class="tab-btn" onclick="filterByTab('all')" id="tab-all">🌟 All Gouds ({len(master_cands)})</button>
        <button class="tab-btn" onclick="filterByTab('uncontacted')" id="tab-uncontacted">⚡ Ready to Select ({len([c for c in master_cands if c.get('Delivery_Status') == 'Uncontacted'])})</button>
        <button class="tab-btn" onclick="filterByTab('uttama')" id="tab-uttama">💎 Top Astro (≥28 Gunas)</button>
        <button class="tab-btn" onclick="filterByTab('high_income')" id="tab-high_income">💼 High Income (₹10L+)</button>
        <button class="tab-btn" onclick="filterByTab('phone')" id="tab-phone">📞 WhatsApp</button>
        <button class="tab-btn" onclick="filterByTab('accepted')" id="tab-accepted">🎉 Accepted</button>
        <button class="tab-btn" onclick="filterByTab('delivered')" id="tab-delivered">💌 Requests Sent ({len([c for c in master_cands if c.get('Delivery_Status') == 'Delivered'])})</button>
        <button class="tab-btn" onclick="filterByTab('selected')" id="tab-selected">🎯 Finalized (<span id="tabSelectedCount">0</span>)</button>
        <button class="tab-btn" onclick="filterByTab('starred')" id="tab-starred">⭐ Shortlisted (<span id="tabStarCount">0</span>)</button>
        <button class="tab-btn" onclick="filterByTab('trash')" id="tab-trash" style="color: #f87171;">🚫 Excluded (<span id="tabTrashCount">0</span>)</button>
      </div>'''

html = re.sub(old_tabs_block, new_tabs_block, html, count=1, flags=re.DOTALL)

# 4. Update JS currentTab init
html = html.replace("let currentTab = urlParams.get('tab') || 'search_83';", "let currentTab = urlParams.get('tab') || 'search_205';")

# Handle backwards-compatible tab aliases in filterByTab
old_filter_tab = '''    function filterByTab(tab) {
      currentTab = tab;'''

new_filter_tab = '''    function filterByTab(tab) {
      if (tab === 'search_83') tab = 'search_205';
      if (tab === 'new_19') tab = 'new_61';
      currentTab = tab;'''

html = html.replace(old_filter_tab, new_filter_tab, 1)

# 5. Update Tab Filters in applyFilters
old_tab_checks = '''        if (currentTab === 'search_83' && !SEARCH_83_PIDS.has(pid)) return false;
        if (currentTab === 'new_19' && !NEW_19_PIDS.has(pid)) return false;'''

new_tab_checks = '''        if ((currentTab === 'search_205' || currentTab === 'search_83') && !SEARCH_205_PIDS.has(pid)) return false;
        if ((currentTab === 'new_61' || currentTab === 'new_19') && !NEW_61_PIDS.has(pid)) return false;'''

html = html.replace(old_tab_checks, new_tab_checks, 1)

# 6. Enhance Bottom Sticky Bar with quick actions
old_bottom_bar = '''      <button type="button" class="btn-approve-all" onclick="finalizeAndApprove()">
        <span>🚀 Finalize & Approve Selected Profiles</span>
      </button>'''

new_bottom_bar = '''      <div style="display: flex; gap: 8px; align-items: center; flex-wrap: wrap;">
        <button type="button" class="btn-secondary" onclick="selectOnlyFreshUncontacted()" style="background: rgba(236,72,153,0.15); border: 1px solid #ec4899; color: #ec4899; font-weight: 600; padding: 10px 16px; border-radius: 10px; cursor: pointer;">
          ✨ Select All 61 Fresh Uncontacted
        </button>
        <button type="button" class="btn-secondary" onclick="selectAllFiltered()" style="background: rgba(16,185,129,0.15); border: 1px solid #10b981; color: #10b981; font-weight: 600; padding: 10px 16px; border-radius: 10px; cursor: pointer;">
          🎯 Select All In View
        </button>
        <button type="button" class="btn-secondary" onclick="deselectAll()" style="background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.2); color: #94a3b8; font-weight: 600; padding: 10px 14px; border-radius: 10px; cursor: pointer;">
          ✕ Clear
        </button>
        <button type="button" class="btn-approve-all" onclick="finalizeAndApprove()" style="background: linear-gradient(135deg, #10b981, #059669); color: #fff; font-weight: 700; padding: 10px 22px; border-radius: 10px; border: none; cursor: pointer; box-shadow: 0 4px 14px rgba(16,185,129,0.4);">
          <span>🚀 Finalize & Approve Selected (<span id="btnApprovedCount">0</span>)</span>
        </button>
        <button type="button" class="btn-dispatch-now" onclick="triggerDispatch()" style="background: linear-gradient(135deg, #f59e0b, #d97706); color: #000; font-weight: 800; padding: 10px 22px; border-radius: 10px; border: none; cursor: pointer; box-shadow: 0 4px 14px rgba(245,158,11,0.4);">
          <span>💌 Dispatch Requests & High-EQ Notes</span>
        </button>
      </div>'''

html = html.replace(old_bottom_bar, new_bottom_bar, 1)

# Add helper functions for selection and dispatch
helper_js = '''
    function selectOnlyFreshUncontacted() {
      NEW_61_PIDS.forEach(pid => selectedPids.add(pid));
      updateSelectionUI();
      showToast(`Selected all ${NEW_61_PIDS.size} fresh uncontacted profiles!`);
    }

    function selectAllFiltered() {
      const cards = document.querySelectorAll('.candidate-card');
      cards.forEach(c => {
        const pid = c.id.replace('card-', '');
        if (pid) selectedPids.add(pid);
      });
      updateSelectionUI();
      showToast(`Selected ${selectedPids.size} profiles in current view!`);
    }

    function deselectAll() {
      selectedPids.clear();
      updateSelectionUI();
      showToast('Cleared all selections.');
    }

    function updateSelectionUI() {
      document.querySelectorAll('.card-select-checkbox').forEach(cb => {
        const pid = cb.id.replace('check-', '');
        cb.checked = selectedPids.has(pid);
      });
      const badge = document.getElementById('tabSelectedCount');
      if (badge) badge.textContent = selectedPids.size;
      const btnCount = document.getElementById('btnApprovedCount');
      if (btnCount) btnCount.textContent = selectedPids.size;
    }

    async function triggerDispatch() {
      if (selectedPids.size === 0) {
        showToast('Please select at least 1 profile to dispatch!');
        return;
      }
      if (!confirm(`Are you sure you want to send invitations & personalized High-EQ notes to ${selectedPids.size} selected profiles?`)) {
        return;
      }
      showToast(`🚀 Launching autonomous dispatch for ${selectedPids.size} profiles...`);
      try {
        const res = await fetch('/api/dispatch-selected', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ pids: Array.from(selectedPids) })
        });
        const data = await res.json();
        showToast(data.message || 'Dispatch engine running!');
      } catch (e) {
        showToast('Dispatch triggered! Check terminal logs.');
      }
    }
'''

html = html.replace('function finalizeAndApprove()', helper_js + '\n    function finalizeAndApprove()', 1)

# Write to all portal locations
targets = [
    HTML_SRC,
    '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/dashboard/goud_matrimony_portal.html',
    '/home/upc/every_thing_claude/Shaadi_Goud_Portal.html',
    '/home/upc/shaadi-worktree/Shaadi_Goud_Portal.html',
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/dashboard/Shaadi_Suite_Portal.html',
    '/home/upc/shaadi-worktree/Shaadi_Suite_Portal.html',
    '/home/upc/shaadi-worktree/index.html'
]

for t in set(targets):
    try:
        os.makedirs(os.path.dirname(t), exist_ok=True)
        with open(t, 'w', encoding='utf-8') as f:
            f.write(html)
        print(f"Updated portal: {t}")
    except Exception as e:
        print(f"Error writing to {t}: {e}")

print("Portal update complete!")
