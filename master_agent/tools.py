import os
import sys
import subprocess
import smtplib
import email.mime.text
import email.mime.multipart
import json
# Standard linux tools used for system metrics
import datetime
from pathlib import Path
from config import (
    WORKSPACE_DIR, MEMORY_FILE, SMTP_EMAIL, SMTP_APP_PASSWORD, DEFAULT_TARGET_EMAIL
)

def _load_memory() -> dict:
    if MEMORY_FILE.exists():
        try:
            with open(MEMORY_FILE, 'r') as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def _save_memory(data: dict):
    with open(MEMORY_FILE, 'w') as f:
        json.dump(data, f, indent=2)

def execute_terminal(command: str) -> str:
    """Executes a bash terminal command in the workspace directory."""
    try:
        proc = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=90,
            cwd=str(WORKSPACE_DIR)
        )
        stdout = proc.stdout.strip()
        stderr = proc.stderr.strip()
        result = []
        if stdout:
            result.append(f"STDOUT:\n{stdout}")
        if stderr:
            result.append(f"STDERR:\n{stderr}")
        if not result:
            result.append(f"Command completed successfully with exit code {proc.returncode}.")
        return "\n".join(result)
    except subprocess.TimeoutExpired:
        return "Error: Command timed out after 90 seconds."
    except Exception as e:
        return f"Error executing command: {str(e)}"

def send_email(subject: str, body: str, to_address: str = None) -> str:
    """Sends a real email using Gmail SMTP to the target address."""
    target = to_address if to_address else DEFAULT_TARGET_EMAIL
    try:
        msg = email.mime.multipart.MIMEMultipart()
        msg['From'] = SMTP_EMAIL
        msg['To'] = target
        msg['Subject'] = subject
        msg.attach(email.mime.text.MIMEText(body, 'plain'))

        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(SMTP_EMAIL, SMTP_APP_PASSWORD)
            server.sendmail(SMTP_EMAIL, [target], msg.as_string())
        return f"✅ Email successfully sent to {target} with subject: '{subject}'"
    except Exception as e:
        return f"Failed to send email: {str(e)}"

def get_system_health() -> str:
    """Gets CPU, RAM, Disk, and load statistics of the host machine."""
    try:
        # Disk usage
        df_out = subprocess.check_output("df -h /", shell=True, text=True).strip().splitlines()
        disk_info = df_out[1] if len(df_out) > 1 else "Unknown"

        # Memory usage
        free_out = subprocess.check_output("free -h", shell=True, text=True).strip().splitlines()
        mem_info = free_out[1] if len(free_out) > 1 else "Unknown"

        # Uptime & load average
        uptime_out = subprocess.check_output("uptime", shell=True, text=True).strip()

        # Top 5 CPU processes
        top_procs = subprocess.check_output("ps -eo pid,%cpu,%mem,comm --sort=-%cpu | head -n 6", shell=True, text=True).strip()

        return (
            f"📊 System Health Status:\n"
            f"• Uptime: {uptime_out}\n"
            f"• Memory: {mem_info}\n"
            f"• Disk (/): {disk_info}\n\n"
            f"• Top Processes:\n{top_procs}"
        )
    except Exception as e:
        return f"Error getting system health: {str(e)}"

def run_job_hunt(mode: str = "qlik") -> str:
    """Triggers the automated job hunters (QlikHunter or GlobalCareer-AI-Engine)."""
    try:
        if mode.lower() == "qlik":
            script = WORKSPACE_DIR / "QlikHunter" / "run_daily.sh"
            subprocess.Popen(["bash", str(script)], cwd=str(WORKSPACE_DIR / "QlikHunter"))
            return "🚀 QlikHunter background job hunt triggered. Logs will write to hunter.log."
        elif mode.lower() == "linkedin":
            script = WORKSPACE_DIR / "GlobalCareer-AI-Engine" / "launch_linkedin_contract_hunter.sh"
            subprocess.Popen(["bash", str(script)], cwd=str(WORKSPACE_DIR / "GlobalCareer-AI-Engine"))
            return "🚀 LinkedIn Contract Hunter triggered in background. Logs write to cron_hunter.log."
        else:
            return f"Unknown mode '{mode}'. Available modes: 'qlik', 'linkedin'."
    except Exception as e:
        return f"Error triggering job hunt: {str(e)}"

def remember(key: str, value: str) -> str:
    """Stores a note, reminder, or preference in persistent long-term memory."""
    mem = _load_memory()
    mem[key] = {
        "value": value,
        "updated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    _save_memory(mem)
    return f"💾 Saved memory for '{key}': {value}"

def recall(query: str = "") -> str:
    """Recalls stored notes, preferences, or tasks from memory."""
    mem = _load_memory()
    if not mem:
        return "Memory is currently empty."
    if not query:
        lines = [f"• {k}: {v['value']} ({v['updated_at']})" for k, v in mem.items()]
        return "🧠 Stored Memories:\n" + "\n".join(lines)
    
    matches = {k: v for k, v in mem.items() if query.lower() in k.lower() or query.lower() in str(v['value']).lower()}
    if not matches:
        return f"No memories found matching '{query}'."
    lines = [f"• {k}: {v['value']} ({v['updated_at']})" for k, v in matches.items()]
    return f"🧠 Memories matching '{query}':\n" + "\n".join(lines)

def list_running_services() -> str:
    """Lists key user systemd services (omniroute, claude gateway, openclaw, hermes, etc.)."""
    try:
        out = subprocess.check_output("systemctl --user list-units --type=service --state=running --no-pager", shell=True, text=True)
        relevant = [line for line in out.splitlines() if any(k in line.lower() for k in ["omniroute", "claude", "openclaw", "hermes", "globalcareer", "agent", "task"])]
        return "⚙️ Active AI & Workspace Services:\n" + ("\n".join(relevant) if relevant else "No key services found.")
    except Exception as e:
        return f"Error listing services: {e}"

TOOLS_MAPPING = {
    "execute_terminal": execute_terminal,
    "send_email": send_email,
    "get_system_health": get_system_health,
    "run_job_hunt": run_job_hunt,
    "remember": remember,
    "recall": recall,
    "list_running_services": list_running_services
}

TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "execute_terminal",
            "description": "Runs a terminal bash command on the host machine to inspect files, run tests, or control systems.",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {
                        "type": "string",
                        "description": "The bash shell command to execute."
                    }
                },
                "required": ["command"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "send_email",
            "description": "Sends an email to Pradeep's Outlook inbox (or custom recipient) with a subject and body.",
            "parameters": {
                "type": "object",
                "properties": {
                    "subject": {"type": "string", "description": "Subject line of the email"},
                    "body": {"type": "string", "description": "Body text of the email"},
                    "to_address": {"type": "string", "description": "Optional recipient email address"}
                },
                "required": ["subject", "body"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_system_health",
            "description": "Checks system metrics including CPU, RAM, disk space, and top running processes.",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "run_job_hunt",
            "description": "Launches the automated job scrapers (QlikHunter or LinkedIn Hunter) in the background.",
            "parameters": {
                "type": "object",
                "properties": {
                    "mode": {
                        "type": "string",
                        "enum": ["qlik", "linkedin"],
                        "description": "The hunt mode: 'qlik' or 'linkedin'."
                    }
                },
                "required": ["mode"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "remember",
            "description": "Stores user preferences, daily tasks, or persistent knowledge in long-term memory.",
            "parameters": {
                "type": "object",
                "properties": {
                    "key": {"type": "string", "description": "Topic or title of the note"},
                    "value": {"type": "string", "description": "The content or preference to remember"}
                },
                "required": ["key", "value"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "recall",
            "description": "Recalls saved knowledge, preferences, or tasks from memory.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search term or leave empty to list all memories"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_running_services",
            "description": "Lists background AI services, gateways, and scrapers running on the user system.",
            "parameters": {"type": "object", "properties": {}}
        }
    }
]
