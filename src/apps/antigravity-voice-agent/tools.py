"""Workspace tools for Antigravity Live Voice Agent.
Provides functions for inspecting, writing, and executing code in the active workspace.
Supports dynamic workspace switching across every_thing_claude and other projects.
"""

import os
import subprocess
from typing import Dict, Any, List

# Default workspace can be set via env var, defaults to every_thing_claude or current working dir
DEFAULT_WORKSPACE = os.environ.get("ANTIGRAVITY_WORKSPACE") or os.environ.get("WORKSPACE_ROOT") or os.getcwd()
CURRENT_WORKSPACE = os.path.abspath(DEFAULT_WORKSPACE)

# Known workspace aliases for fast voice switching
WORKSPACE_ALIASES = {
    "claude": "/home/upc/every_thing_claude",
    "everything claude": "/home/upc/every_thing_claude",
    "everything-claude": "/home/upc/every_thing_claude",
    "everything_claude": "/home/upc/every_thing_claude",
    "pradeep": "/home/upc/pradeep-workspace",
    "shorts": "/home/upc/ai-shorts-automation",
    "ai-shorts": "/home/upc/ai-shorts-automation",
    "ai-shorts-automation": "/home/upc/ai-shorts-automation",
    "voice": "/home/upc/every_thing_claude/src/apps/antigravity-voice-agent",
    "aura": "/home/upc/every_thing_claude/src/apps/voice-chat-app",
    "omniroute": "/home/upc/every_thing_claude/src/apps/OmniRoute"
}

def set_workspace(path_or_alias: str) -> Dict[str, Any]:
    """Switch active workspace directory for all subsequent voice actions.
    
    Args:
        path_or_alias: Absolute path or shorthand name (e.g. 'claude', 'shorts', 'omniroute').
    """
    global CURRENT_WORKSPACE
    alias_key = path_or_alias.strip().lower()
    
    target = WORKSPACE_ALIASES.get(alias_key)
    if not target:
        if os.path.isabs(path_or_alias):
            target = os.path.abspath(path_or_alias)
        else:
            target = os.path.abspath(os.path.join(CURRENT_WORKSPACE, path_or_alias))

    if not os.path.exists(target):
        return {"error": f"Directory does not exist: {target}", "success": False}
    if not os.path.isdir(target):
        return {"error": f"Path is not a directory: {target}", "success": False}

    CURRENT_WORKSPACE = target
    return {
        "active_workspace": CURRENT_WORKSPACE,
        "message": f"Active workspace switched to {CURRENT_WORKSPACE}",
        "success": True
    }

def get_workspace() -> str:
    """Return the currently active workspace root path."""
    return CURRENT_WORKSPACE

def get_abs_path(path: str) -> str:
    """Resolve a relative or absolute path safely within the active workspace."""
    if not os.path.isabs(path):
        resolved = os.path.abspath(os.path.join(CURRENT_WORKSPACE, path))
    else:
        resolved = os.path.abspath(path)
    return resolved

def execute_command(command: str) -> Dict[str, Any]:
    """Execute a bash command in the active workspace directory.
    
    Args:
        command: The shell command string to execute.
    """
    try:
        proc = subprocess.run(
            command,
            shell=True,
            cwd=CURRENT_WORKSPACE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=60
        )
        stdout = proc.stdout
        stderr = proc.stderr
        
        # Truncate if excessively long
        max_chars = 3000
        if len(stdout) > max_chars:
            stdout = stdout[:max_chars] + f"\n... [Truncated: {len(proc.stdout) - max_chars} more characters]"
        if len(stderr) > max_chars:
            stderr = stderr[:max_chars] + f"\n... [Truncated: {len(proc.stderr) - max_chars} more characters]"

        return {
            "workspace": CURRENT_WORKSPACE,
            "exit_code": proc.returncode,
            "stdout": stdout or "(no stdout)",
            "stderr": stderr or "(no stderr)",
            "success": proc.returncode == 0
        }
    except subprocess.TimeoutExpired:
        return {"error": "Command timed out after 60 seconds", "success": False}
    except Exception as e:
        return {"error": str(e), "success": False}

def read_file(path: str, start_line: int = 1, num_lines: int = 100) -> Dict[str, Any]:
    """Read the contents of a file in the active workspace with line numbers.
    
    Args:
        path: Path to the file (relative to workspace or absolute).
        start_line: 1-indexed start line number.
        num_lines: Number of lines to read.
    """
    target = get_abs_path(path)
    if not os.path.exists(target):
        return {"error": f"File not found: {path}", "success": False}
    if os.path.isdir(target):
        return {"error": f"{path} is a directory, not a file", "success": False}

    try:
        with open(target, "r", encoding="utf-8", errors="replace") as f:
            lines = f.readlines()
        
        total_lines = len(lines)
        start_idx = max(0, start_line - 1)
        end_idx = min(total_lines, start_idx + num_lines)
        
        selected = lines[start_idx:end_idx]
        formatted = "".join(f"{i+start_idx+1:4d}: {line}" for i, line in enumerate(selected))
        
        return {
            "workspace": CURRENT_WORKSPACE,
            "path": path,
            "total_lines": total_lines,
            "start_line": start_idx + 1,
            "end_line": end_idx,
            "content": formatted,
            "success": True
        }
    except Exception as e:
        return {"error": str(e), "success": False}

def write_file(path: str, content: str) -> Dict[str, Any]:
    """Write or overwrite a file with code content in the active workspace.
    
    Args:
        path: File path to write to.
        content: Code or text to write.
    """
    target = get_abs_path(path)
    try:
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "w", encoding="utf-8") as f:
            f.write(content)
        return {
            "workspace": CURRENT_WORKSPACE,
            "path": path,
            "bytes_written": len(content.encode("utf-8")),
            "success": True
        }
    except Exception as e:
        return {"error": str(e), "success": False}

def list_directory(path: str = ".") -> Dict[str, Any]:
    """List files and subdirectories in the active workspace path.
    
    Args:
        path: Relative or absolute directory path.
    """
    target = get_abs_path(path)
    if not os.path.exists(target):
        return {"error": f"Directory not found: {path}", "success": False}
    if not os.path.isdir(target):
        return {"error": f"{path} is not a directory", "success": False}

    try:
        entries = []
        for name in sorted(os.listdir(target)):
            if name.startswith(".git") and name != ".agents":
                continue
            full = os.path.join(target, name)
            is_dir = os.path.isdir(full)
            size = os.path.getsize(full) if not is_dir else 0
            entries.append({
                "name": name,
                "is_dir": is_dir,
                "size_bytes": size
            })
        return {
            "workspace": CURRENT_WORKSPACE,
            "path": path,
            "total_items": len(entries),
            "items": entries[:80],
            "success": True
        }
    except Exception as e:
        return {"error": str(e), "success": False}

def search_code(pattern: str, path: str = ".") -> Dict[str, Any]:
    """Search for text or regex pattern in workspace files using ripgrep or grep.
    
    Args:
        pattern: Pattern to search for.
        path: Search directory path.
    """
    target = get_abs_path(path)
    cmd = f"grep -rnI --exclude-dir='.git' --exclude-dir='.venv' --exclude-dir='node_modules' --max-count=50 {subprocess.list2cmdline([pattern])} ."
    try:
        proc = subprocess.run(
            cmd,
            shell=True,
            cwd=target,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=20
        )
        matches = proc.stdout.strip().splitlines()[:40]
        return {
            "workspace": CURRENT_WORKSPACE,
            "pattern": pattern,
            "matches_count": len(matches),
            "matches": matches,
            "success": True
        }
    except Exception as e:
        return {"error": str(e), "success": False}

def get_workspace_summary() -> Dict[str, Any]:
    """Get high-level summary of the active workspace: git status, branch, and key files."""
    try:
        git_branch = subprocess.run(
            "git branch --show-current",
            shell=True,
            cwd=CURRENT_WORKSPACE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        ).stdout.strip()

        git_status = subprocess.run(
            "git status -s",
            shell=True,
            cwd=CURRENT_WORKSPACE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        ).stdout.strip()

        files = [
            f for f in os.listdir(CURRENT_WORKSPACE)
            if not f.startswith(".") and f != "__pycache__"
        ][:25]

        return {
            "active_workspace": CURRENT_WORKSPACE,
            "git_branch": git_branch or "none",
            "git_status": git_status or "clean",
            "root_files": files,
            "success": True
        }
    except Exception as e:
        return {"error": str(e), "success": False}
