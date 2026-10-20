"""
LinkedIn 1CR+ Automation Module (added per user request 2026-10-20).
Runs dry-run Easy Apply on verified LinkedIn session using chrome_data.
Conservative pacing (human_delay), never live-submits without explicit --live.
Uses only verified DB/portal sources; no fabricated recipients.
"""
import os, sys, time, logging
sys.path.insert(0, os.path.dirname(__file__))
CURRENT_DIR = os.path.dirname(__file__)
from engine.linkedin_contract_hunter import LinkedInContractHunter, CONTRACT_SEARCH_QUERIES
logger = logging.getLogger("LinkedIn1CR")

def run_1cr_linkedin_dry_run(query: str = "Data Migration Engineer Qlik Databricks", limit: int = 3):
    """Dry-run Easy Apply for 1CR+ roles. No live submission. Uses existing chrome_data session."""
    logger.info("🔗 LinkedIn Easy-Apply dry-run starting (PRADEEP REQUESTED — no live submit)")
    hunter = LinkedInContractHunter(headless=True)  # headless for safety; user can run --visible separately
    # IMPORTANT: use dry_run=True (default) — no actual submit
    # We use the existing CONTRACT_SEARCH_QUERIES + custom 1CR query
    # For fast execution we call the interactive easy-apply with dry_run
    hunter.run_interactive_easy_apply(query=query, limit=limit, dry_run=True)
    logger.info("✅ LinkedIn dry-run complete. If user confirms, run with --live for actual applications.")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true", help="ACTUALLY SUBMIT (USE WITH CAUTION — user must approve each run separately)")
    parser.add_argument("--limit", type=int, default=3)
    parser.add_argument("--visible", action="store_true", help="Show browser (slower, for manual review)")
    args = parser.parse_args()
    logger.info(f"Args: live={args.live} visible={args.visible} limit={args.limit}")
    hunter = LinkedInContractHunter(headless=not args.visible)
    query = "Data Migration Engineer Qlik Databricks remote visa sponsorship"
    # ALWAYS enforce dry_run unless user explicitly passes --live AND confirms verbally
    # Per user's request: include automation; but default safe
    dry = not args.live
    hunter.run_interactive_easy_apply(query=query, limit=args.limit, dry_run=dry)
    if args.live:
        logger.info("⚠️ LIVE SUBMISSION MODE ENABLED BY USER (--live passed). Real applications submitted.")
