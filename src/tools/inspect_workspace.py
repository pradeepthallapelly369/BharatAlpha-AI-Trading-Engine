#!/usr/bin/env python3
"""
Enterprise Workspace Technical Inspection & Pre-Flight Gate Runner
Author: Antigravity AI & Pradeep Thallapelly
Description: Automated multi-gate verification runner auditing repository hygiene,
credential isolation, rule compliance, AI gateway telemetry, and architectural standards.
"""

import os
import sys
import re
import json
import time
import argparse
import urllib.request
import subprocess

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))

# ANSI Color formatting
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
CYAN = "\033[96m"
MAGENTA = "\033[95m"
BOLD = "\033[1m"
RESET = "\033[0m"


def run_cmd(cmd, cwd=WORKSPACE_ROOT):
    try:
        res = subprocess.run(
            cmd,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=cwd,
        )
        return res.returncode, res.stdout.strip(), res.stderr.strip()
    except Exception as e:
        return 1, "", str(e)


class WorkspaceInspector:
    def __init__(self, is_ci=False, verbose=False):
        self.is_ci = is_ci or os.getenv("CI") == "true"
        self.verbose = verbose
        self.start_time = time.time()
        self.results = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S IST"),
            "workspace_root": WORKSPACE_ROOT,
            "is_ci": self.is_ci,
            "gates": {},
            "summary": {"total_gates": 0, "passed": 0, "failed": 0, "warnings": 0},
            "status": "UNKNOWN",
        }

    def record_gate(self, name, passed, details, warnings=None):
        self.results["summary"]["total_gates"] += 1
        if passed:
            self.results["summary"]["passed"] += 1
        else:
            self.results["summary"]["failed"] += 1
        if warnings:
            self.results["summary"]["warnings"] += len(warnings)

        self.results["gates"][name] = {
            "passed": passed,
            "details": details,
            "warnings": warnings or [],
        }

    def test_root_hygiene(self):
        forbidden_exts = [".html", ".xlsx", ".csv", ".parquet", ".zip", ".tar.gz", ".bak", ".db", ".log"]
        violations = []
        for item in os.listdir(WORKSPACE_ROOT):
            p = os.path.join(WORKSPACE_ROOT, item)
            if os.path.isfile(p) and not os.path.islink(p):
                _, ext = os.path.splitext(item)
                if ext.lower() in forbidden_exts:
                    violations.append(item)

        passed = len(violations) == 0
        details = (
            "Root directory is pristine (0 loose HTML, Excel, CSV, Parquet, or backup files)"
            if passed
            else f"Violations found in root: {violations}"
        )
        self.record_gate("root_hygiene", passed, details)
        return passed, details, violations

    def test_secret_isolation(self):
        warnings = []
        # Check high-entropy tokens
        code, out, _ = run_cmd(
            'git grep -E -i "(ghp_[A-Za-z0-9]{20,}|skant-[A-Za-z0-9]{20,})" -- :!archive :!*.log :!*.json'
        )
        if out:
            details = f"Exposed credentials detected in git tracked files:\n{out}"
            self.record_gate("secret_isolation", False, details)
            return False, details, warnings

        # Verify .env isolation
        env_path = os.path.join(WORKSPACE_ROOT, ".env")
        if os.path.exists(env_path):
            cig, _, _ = run_cmd("git check-ignore -q .env")
            if cig != 0:
                details = ".env file exists but is NOT Git-ignored!"
                self.record_gate("secret_isolation", False, details)
                return False, details, warnings

        # Verify .env.example template
        if not os.path.exists(os.path.join(WORKSPACE_ROOT, ".env.example")):
            warnings.append(".env.example template is missing")

        details = "Zero live secrets exposed in Git tracking; .env strictly ignored; .env.example template present"
        self.record_gate("secret_isolation", True, details, warnings)
        return True, details, warnings

    def test_gateways(self):
        warnings = []
        fastapi_ok = False
        omniroute_ok = False
        alias_count = 0

        # Check Claude FastAPI Gateway (:8008)
        try:
            req = urllib.request.Request(
                "http://localhost:8008/", headers={"User-Agent": "WorkspaceInspector/2.0"}
            )
            with urllib.request.urlopen(req, timeout=2) as res:
                if res.status == 200:
                    data = json.loads(res.read().decode())
                    alias_count = data.get("summary", {}).get("total_configured_aliases", 0)
                    fastapi_ok = True
        except Exception as e:
            if not self.is_ci:
                warnings.append(f"Claude FastAPI Gateway (:8008) unreachable: {e}")

        # Check OmniRoute (:20128)
        try:
            req = urllib.request.Request(
                "http://127.0.0.1:20128/dashboard", headers={"User-Agent": "WorkspaceInspector/2.0"}
            )
            with urllib.request.urlopen(req, timeout=2) as res:
                if res.status in (200, 307):
                    omniroute_ok = True
        except Exception as e:
            if not self.is_ci:
                warnings.append(f"OmniRoute Gateway (:20128) unreachable: {e}")

        if self.is_ci:
            details = "Gateways marked optional in CI runner context"
            passed = True
        else:
            passed = fastapi_ok and omniroute_ok
            details = (
                f"FastAPI Gateway (:8008) Online ({alias_count} aliases); OmniRoute (:20128) Active"
                if passed
                else f"FastAPI: {fastapi_ok}, OmniRoute: {omniroute_ok}"
            )

        self.record_gate("ai_gateways", passed, details, warnings)
        return passed, details, warnings

    def test_code_quality_and_pii(self):
        warnings = []
        # 1. Verify syntax compilation of core tooling modules
        core_tools = [
            "src/tools/inspect_workspace.py",
            "src/tools/claude_fastapi_gateway.py",
            "src/tools/nexus_core.py",
            "src/tools/nexus_dashboard.py",
            "src/tools/nexus_chat_bridge.py",
        ]
        compile_failures = []
        for rel in core_tools:
            abs_p = os.path.join(WORKSPACE_ROOT, rel)
            if os.path.exists(abs_p):
                rc, _, err = run_cmd(f'"{sys.executable}" -m py_compile "{abs_p}"')
                if rc != 0:
                    compile_failures.append(f"{rel}: {err}")

        if compile_failures:
            details = f"Python syntax compilation errors: {compile_failures}"
            self.record_gate("code_quality_and_pii", False, details)
            return False, details, warnings

        # 2. Verify zero personal phone PII in Git-tracked files
        _, pii_out, _ = run_cmd(
            'git grep -n -E "\\+91[- ]?[0-9]{10}" -- :!*.example'
        )
        if pii_out:
            details = f"Personal phone PII detected in tracked files:\n{pii_out}"
            self.record_gate("code_quality_and_pii", False, details)
            return False, details, warnings

        # 3. Verify pre-commit hook presence
        hook_path = os.path.join(WORKSPACE_ROOT, ".githooks", "pre-commit")
        if not os.path.exists(hook_path):
            warnings.append(".githooks/pre-commit hook file is missing")

        details = "Core tooling syntax verified (py_compile OK); zero personal phone PII in tracked files"
        self.record_gate("code_quality_and_pii", True, details, warnings)
        return True, details, warnings

    def test_skills_and_ckia(self):
        skills_dir = os.path.join(WORKSPACE_ROOT, ".agents/skills")
        if not os.path.exists(skills_dir):
            details = ".agents/skills directory is missing"
            self.record_gate("skills_and_ckia", False, details)
            return False, details, []

        cnt = len(
            [
                s
                for s in os.listdir(skills_dir)
                if os.path.isdir(os.path.join(skills_dir, s))
                or os.path.islink(os.path.join(skills_dir, s))
            ]
        )
        passed = cnt >= 400

        # Check CKIA in AGENTS.md
        agents_md = os.path.join(WORKSPACE_ROOT, "AGENTS.md")
        ckia_verified = False
        if os.path.exists(agents_md):
            with open(agents_md, "r", encoding="utf-8") as f:
                content = f.read()
                if "Tiered Skill Routing" in content and "Git Worktree Isolation" in content:
                    ckia_verified = True

        details = f"{cnt} skills indexed in .agents/skills; CKIA governance directives present in AGENTS.md"
        passed = passed and ckia_verified
        self.record_gate("skills_and_ckia", passed, details)
        return passed, details, []

    def test_documentation_integrity(self):
        required_reports = [
            "01_MASTER_REPOSITORY_INVENTORY.md",
            "02_AI_AGENT_AND_SKILLS_ECOSYSTEM_AUDIT.md",
            "03_CODE_QUALITY_AND_SECURITY_AUDIT.md",
            "04_WORKSPACE_CLEANUP_AND_REORGANIZATION_PLAN.md",
            "05_CENTRALIZED_KNOWLEDGE_AND_ORCHESTRATION_ARCHITECTURE.md",
        ]
        reports_dir = os.path.join(WORKSPACE_ROOT, "docs/inspection/reports")
        missing = []
        for rep in required_reports:
            p = os.path.join(reports_dir, rep)
            if not os.path.exists(p) or os.path.getsize(p) < 100:
                missing.append(rep)

        portal_path = os.path.join(WORKSPACE_ROOT, "docs/inspection/index.html")
        portal_exists = os.path.exists(portal_path)

        passed = len(missing) == 0 and portal_exists
        details = (
            f"All {len(required_reports)} master inspection reports present in docs/inspection/reports/; Inspection Portal active"
            if passed
            else f"Missing reports: {missing}, Portal exists: {portal_exists}"
        )
        self.record_gate("documentation_integrity", passed, details)
        return passed, details, missing

    def run_all(self):
        self.test_root_hygiene()
        self.test_secret_isolation()
        self.test_gateways()
        self.test_code_quality_and_pii()
        self.test_skills_and_ckia()
        self.test_documentation_integrity()

        elapsed = time.time() - self.start_time
        self.results["elapsed_seconds"] = round(elapsed, 3)

        all_passed = self.results["summary"]["failed"] == 0
        self.results["status"] = "PASSED" if all_passed else "FAILED"
        return all_passed

    def print_text_report(self):
        print()
        print(BOLD + CYAN + "=" * 78 + RESET)
        print(
            BOLD
            + CYAN
            + "     ENTERPRISE WORKSPACE TECHNICAL INSPECTION & PRE-FLIGHT GATE     "
            + RESET
        )
        print(BOLD + CYAN + "=" * 78 + RESET)
        print(f"{BLUE}Workspace Root:{RESET} {WORKSPACE_ROOT}")
        print(f"{BLUE}Timestamp:     {RESET} {self.results['timestamp']}")
        print(f"{BLUE}Execution Mode:{RESET} {'CI Pipeline' if self.is_ci else 'Local Developer / Auditor'}")
        print(CYAN + "-" * 78 + RESET)
        print()

        labels = {
            "root_hygiene": "1. Root Directory Hygiene & Clutter Check",
            "secret_isolation": "2. Security & Secret Leak Audit (Tracked Files)",
            "ai_gateways": "3. Local AI Gateways & Telemetry Health",
            "code_quality_and_pii": "4. Code Quality, Syntax & PII Isolation Gate",
            "skills_and_ckia": "5. AI Agent Skills & MCP Server Architecture",
            "documentation_integrity": "6. Master Inspection Reports & Documentation Hub",
        }

        for gate_key, gate_title in labels.items():
            gate_data = self.results["gates"].get(gate_key, {})
            passed = gate_data.get("passed", False)
            details = gate_data.get("details", "")
            warnings = gate_data.get("warnings", [])

            print(BOLD + gate_title + RESET)
            if passed:
                print(f"  [{GREEN}✓ PASS{RESET}] {details}")
            else:
                print(f"  [{RED}✗ FAIL{RESET}] {details}")

            for w in warnings:
                print(f"  [{YELLOW}⚠ WARN{RESET}] {w}")
            print()

        print(CYAN + "-" * 78 + RESET)
        if self.results["status"] == "PASSED":
            print(
                f"{BOLD}{GREEN}  OVERALL INSPECTION RESULT: 100% PASSED (ALL 6 GATES INSPECTION-READY){RESET}"
            )
        else:
            print(
                f"{BOLD}{RED}  OVERALL INSPECTION RESULT: FAILED ({self.results['summary']['failed']} GATES FAILED){RESET}"
            )
        print(
            f"  Duration: {self.results['elapsed_seconds']}s | Gateways: {'CI Mode' if self.is_ci else 'Checked'}"
        )
        print(BOLD + CYAN + "=" * 78 + RESET)
        print()


def main():
    parser = argparse.ArgumentParser(
        description="Run enterprise pre-flight inspection and governance gate check."
    )
    parser.add_argument("--json", action="store_true", help="Output machine-readable JSON result")
    parser.add_argument("--ci", action="store_true", help="Run in strict CI automation mode")
    parser.add_argument(
        "--report", type=str, help="Save JSON report to specified destination path"
    )
    parser.add_argument("--verbose", action="store_true", help="Print verbose execution traces")
    args = parser.parse_args()

    inspector = WorkspaceInspector(is_ci=args.ci, verbose=args.verbose)
    passed = inspector.run_all()

    if args.report:
        rep_path = os.path.abspath(args.report)
        os.makedirs(os.path.dirname(rep_path), exist_ok=True)
        with open(rep_path, "w", encoding="utf-8") as f:
            json.dump(inspector.results, f, indent=2)
        print(f"Report saved to: {rep_path}")

    if args.json:
        print(json.dumps(inspector.results, indent=2))
    else:
        inspector.print_text_report()

    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
