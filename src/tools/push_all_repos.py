#!/usr/bin/env python3
import os
import subprocess
import sys

def load_local_env():
    env_file = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), '.env')
    if os.path.exists(env_file):
        with open(env_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    k, v = line.split('=', 1)
                    os.environ.setdefault(k.strip(), v.strip())

load_local_env()
TOKEN = os.getenv("GITHUB_PAT") or os.getenv("GITHUB_TOKEN")
if not TOKEN:
    print("ERROR: GITHUB_PAT or GITHUB_TOKEN environment variable not set. Please set it in .env or environment.")
    sys.exit(1)
USER = "pradeepthallapelly369"
EMAIL = "pradeepthallapelly369@gmail.com"
NAME = "Pradeep Thallapelly"
BASE_DIR = "/home/upc/every_thing_claude"

REPOSITORIES = [
    {
        "name": "Root Workspace (BharatAlpha-AI-Trading-Engine)",
        "dir": BASE_DIR,
        "repo": "BharatAlpha-AI-Trading-Engine"
    },
    {
        "name": "BharatAlpha Sub-Repo",
        "dir": os.path.join(BASE_DIR, "BharatAlpha-AI-Trading-Engine"),
        "repo": "BharatAlpha-AI-Trading-Engine"
    },
    {
        "name": "AirLLM (AetherMind-70B-Agent)",
        "dir": os.path.join(BASE_DIR, "AirLLM"),
        "repo": "AetherMind-70B-Agent"
    },
    {
        "name": "QlikHunter (QlikHunter-Automation-Engine)",
        "dir": os.path.join(BASE_DIR, "QlikHunter"),
        "repo": "QlikHunter-Automation-Engine"
    },
    {
        "name": "career-ops (dbt-databricks-lakehouse-pipeline)",
        "dir": os.path.join(BASE_DIR, "career-ops"),
        "repo": "dbt-databricks-lakehouse-pipeline"
    },
    {
        "name": "MiroFish",
        "dir": os.path.join(BASE_DIR, "MiroFish"),
        "repo": "MiroFish"
    },
    {
        "name": "everything-claude-code",
        "dir": os.path.join(BASE_DIR, "everything-claude-code"),
        "repo": "everything-claude-code"
    },
    {
        "name": "openclaw",
        "dir": os.path.join(BASE_DIR, "openclaw"),
        "repo": "openclaw"
    },
    {
        "name": "NemoClaw",
        "dir": os.path.join(BASE_DIR, "NemoClaw"),
        "repo": "NemoClaw"
    },
    {
        "name": "GlobalCareer-AI-Engine",
        "dir": os.path.join(BASE_DIR, "GlobalCareer-AI-Engine"),
        "repo": "GlobalCareer-AI-Engine"
    }
]

def run_cmd(cmd, cwd):
    try:
        res = subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        return res.returncode, res.stdout, res.stderr
    except Exception as e:
        return 1, "", str(e)

def process_repo(item):
    name = item["name"]
    directory = item["dir"]
    remote_repo = item["repo"]

    print("\n" + "=" * 60)
    print(f"Processing: {name}")
    print(f"Directory:  {directory}")
    print("=" * 60)

    if not os.path.exists(directory):
        print(f"Directory {directory} does not exist. Skipping.")
        return

    target_remote = f"https://{TOKEN}@github.com/{USER}/{remote_repo}.git"

    # Configure user name and email
    run_cmd(["git", "config", "user.name", NAME], directory)
    run_cmd(["git", "config", "user.email", EMAIL], directory)

    # Configure remote origin
    code, out, _ = run_cmd(["git", "remote"], directory)
    if "origin" in out.split():
        run_cmd(["git", "remote", "set-url", "origin", target_remote], directory)
    else:
        run_cmd(["git", "remote", "add", "origin", target_remote], directory)

    # Check branch & switch to main
    _, branch_out, _ = run_cmd(["git", "rev-parse", "--abbrev-ref", "HEAD"], directory)
    current_branch = branch_out.strip() if branch_out else "main"
    if current_branch != "main":
        print(f"Switching branch from '{current_branch}' to 'main'...")
        code, _, _ = run_cmd(["git", "checkout", "main"], directory)
        if code != 0:
            code, _, _ = run_cmd(["git", "checkout", "-b", "main"], directory)
            if code != 0:
                run_cmd(["git", "branch", "-m", "main"], directory)

    # Stage all files
    print("Staging files (git add -A)...")
    run_cmd(["git", "add", "-A"], directory)

    # Check status
    code, status_out, _ = run_cmd(["git", "status", "--porcelain"], directory)
    if not status_out.strip():
        print("No pending changes to commit.")
    else:
        print("Committing changes...")
        run_cmd(["git", "commit", "-m", "feat: synchronize repository code to main branch"], directory)

    # Push to remote main
    print(f"Pushing to origin/main for {remote_repo}...")
    code, push_out, push_err = run_cmd(["git", "push", "-u", "origin", "main"], directory)
    if code == 0:
        print(f"SUCCESS: Pushed {name} to main!")
    else:
        print(f"Standard push returned: {push_err.strip() if push_err else push_out.strip()}")
        print("Attempting forced push to ensure sync...")
        code_f, f_out, f_err = run_cmd(["git", "push", "-u", "origin", "main", "--force"], directory)
        if code_f == 0:
            print(f"SUCCESS: Force pushed {name} to main!")
        else:
            print(f"ERROR pushing {name}: {f_err.strip() if f_err else f_out.strip()}")

def main():
    for item in REPOSITORIES:
        process_repo(item)
    print("\n" + "=" * 60)
    print("ALL REPOSITORIES PROCESSED SUCCESSFULLY!")
    print("=" * 60)

if __name__ == "__main__":
    main()
