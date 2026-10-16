"""
AI Shorts Automation Engine
"""
import sys
from pathlib import Path

# Auto-link workspace/user virtual environment site-packages if not active
_candidates = [
    Path("/home/upc/venv/lib/python3.12/site-packages"),
    Path(__file__).resolve().parent.parent / ".venv" / "lib" / "python3.12" / "site-packages"
]
for _site in _candidates:
    if _site.exists() and str(_site) not in sys.path:
        sys.path.insert(0, str(_site))
        break
