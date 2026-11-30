import json
import os
import sys
import shutil

# Ensure workspace root is in sys.path
WORKSPACE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if WORKSPACE_DIR not in sys.path:
    sys.path.insert(0, WORKSPACE_DIR)

from scripts.parts.head import get_head
from scripts.parts.header import get_header
from scripts.parts.slicers import get_slicers
from scripts.parts.nav import get_nav
from scripts.parts.tabs_overview import get_tab_overview
from scripts.parts.tabs_bi_studio import get_tab_bi_studio
from scripts.parts.tabs_funnel import get_tab_funnel
from scripts.parts.tabs_intelligence import get_tab_intelligence
from scripts.parts.tabs_demographics import get_tab_demographics
from scripts.parts.tabs_geography import get_tab_geography
from scripts.parts.tabs_profession_income import get_tab_profession_income
from scripts.parts.tabs_education import get_tab_education
from scripts.parts.tabs_conversations import get_tab_conversations
from scripts.parts.tabs_time_trends import get_tab_time_trends
from scripts.parts.tabs_profile_explorer import get_tab_profile_explorer
from scripts.parts.tabs_probability_matrix import get_tab_probability_matrix
from scripts.parts.tabs_executive_summary import get_tab_executive_summary
from scripts.parts.tabs_data_model import get_tab_data_model
from scripts.parts.modal_dossier import get_modal_dossier
from scripts.parts.client_js import get_client_js

WORKSPACE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATASET_PATH = os.path.join(WORKSPACE_DIR, "src/apps/shaadi-profile-toolkit/data/executive_analytics_dataset.json")

def main():
    print("Reading master dataset...")
    with open(DATASET_PATH, 'r', encoding='utf-8') as f:
        dataset = json.load(f)

    dataset_json_str = json.dumps(dataset)

    print("Assembling HTML components...")
    html_parts = []
    
    # 1. Head
    html_parts.append(get_head())
    
    # 2. Header
    html_parts.append(get_header())
    
    # 3. Slicers
    html_parts.append(get_slicers())
    
    # 4. Nav
    html_parts.append(get_nav())
    
    # Main container
    html_parts.append('<main class="max-w-7xl mx-auto px-4 lg:px-8 py-6">')
    
    # 5. Tab panes
    html_parts.append(get_tab_overview())
    html_parts.append(get_tab_bi_studio())
    html_parts.append(get_tab_funnel())
    html_parts.append(get_tab_intelligence())
    html_parts.append(get_tab_demographics())
    html_parts.append(get_tab_geography())
    html_parts.append(get_tab_profession_income())
    html_parts.append(get_tab_education())
    html_parts.append(get_tab_conversations())
    html_parts.append(get_tab_time_trends())
    html_parts.append(get_tab_profile_explorer())
    html_parts.append(get_tab_probability_matrix())
    html_parts.append(get_tab_executive_summary())
    html_parts.append(get_tab_data_model())
    
    html_parts.append('</main>')
    
    # 6. Dossier Modal
    html_parts.append(get_modal_dossier())
    
    # 7. Embedded Dataset Script
    html_parts.append(f'<script>\nwindow.EXECUTIVE_ANALYTICS_DATA = {dataset_json_str};\n</script>')
    
    # 8. Client JS
    html_parts.append(get_client_js())
    
    # 9. Closing tags
    html_parts.append('</body>\n</html>')
    
    full_html = "\n".join(html_parts)
    
    dest_paths = [
        # Worktree toolkit dashboard
        os.path.join(WORKSPACE_DIR, "src/apps/shaadi-profile-toolkit/dashboard/partner_search_executive_dashboard.html"),
        os.path.join(WORKSPACE_DIR, "src/apps/shaadi-profile-toolkit/dashboard/analytics.html"),
        os.path.join(WORKSPACE_DIR, "src/apps/shaadi-profile-toolkit/dashboard/analysis_portal.html"),
        # Worktree root
        os.path.join(WORKSPACE_DIR, "partner_search_executive_dashboard.html"),
        os.path.join(WORKSPACE_DIR, "analytics.html"),
        os.path.join(WORKSPACE_DIR, "analysis_portal.html"),
        # every_thing_claude toolkit dashboard (served by goud_portal_server)
        "/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/dashboard/partner_search_executive_dashboard.html",
        "/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/dashboard/analytics.html",
        "/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/dashboard/analysis_portal.html",
        # every_thing_claude root
        "/home/upc/every_thing_claude/partner_search_executive_dashboard.html",
        "/home/upc/every_thing_claude/analytics.html",
        "/home/upc/every_thing_claude/analysis_portal.html",
        # Documents backup
        "/home/upc/Documents/partner_search_executive_dashboard.html",
        "/home/upc/Documents/analytics.html",
        "/home/upc/Documents/analysis_portal.html"
    ]

    for p in dest_paths:
        try:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding='utf-8') as f:
                f.write(full_html)
            print(f"  • Deployed to: {p} ({len(full_html):,} bytes)")
        except Exception as e:
            print(f"  ✗ Failed to write {p}: {e}")

    print("Successfully assembled & deployed Partner Search Executive Analytics Dashboard across all environments!")

if __name__ == "__main__":
    main()
