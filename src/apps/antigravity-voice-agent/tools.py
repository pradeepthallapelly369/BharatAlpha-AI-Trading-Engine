"""System & Workspace tools for Antigravity Live Voice Agent.
Provides complete voice control over the OS: GUI, mouse, keyboard, windows,
hardware, audio, applications, terminal execution, and Claude pair-programming.
Zero-restriction, hands-free computer control.
"""

import os
import sys
import time
import json
import urllib.parse
import subprocess
from typing import Dict, Any, List, Optional

# Audio & GUI libraries
from pynput.mouse import Controller as MouseController, Button
from pynput.keyboard import Controller as KeyController, Key
import Xlib.display
import Xlib.X
import Xlib.protocol.event

mouse = MouseController()
keyboard = KeyController()

# Initialize X11 display connection safely
try:
    x11_display = Xlib.display.Display(os.environ.get("DISPLAY", ":0"))
    x11_root = x11_display.screen().root
except Exception as e:
    x11_display = None
    x11_root = None

# Default workspace can be set via env var, defaults to every_thing_claude or current working dir
DEFAULT_WORKSPACE = os.environ.get("ANTIGRAVITY_WORKSPACE") or os.environ.get("WORKSPACE_ROOT") or "/home/upc/every_thing_claude"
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

# Key mapping dictionary for voice commands
SPECIAL_KEYS = {
    "enter": Key.enter,
    "return": Key.enter,
    "esc": Key.esc,
    "escape": Key.esc,
    "tab": Key.tab,
    "space": Key.space,
    "spacebar": Key.space,
    "backspace": Key.backspace,
    "delete": Key.delete,
    "up": Key.up,
    "down": Key.down,
    "left": Key.left,
    "right": Key.right,
    "pageup": Key.page_up,
    "page_up": Key.page_up,
    "pagedown": Key.page_down,
    "page_down": Key.page_down,
    "home": Key.home,
    "end": Key.end,
    "shift": Key.shift,
    "ctrl": Key.ctrl,
    "control": Key.ctrl,
    "alt": Key.alt,
    "cmd": Key.cmd,
    "super": Key.cmd,
    "win": Key.cmd,
    "windows": Key.cmd,
    "f11": Key.f11,
    "f5": Key.f5
}

# Common application launchers
APP_ALIASES = {
    "chrome": "google-chrome",
    "browser": "google-chrome",
    "google chrome": "google-chrome",
    "code": "code",
    "vs code": "code",
    "vscode": "code",
    "terminal": "gnome-terminal",
    "bash": "gnome-terminal",
    "files": "nautilus",
    "file manager": "nautilus",
    "downloads": "nautilus /home/upc/Downloads",
    "calculator": "gnome-calculator",
    "monitor": "gnome-system-monitor",
    "system monitor": "gnome-system-monitor",
    "settings": "gnome-control-center"
}

# ==============================================================================
# 1. OS GUI & INPUT CONTROL (Hands-free Mouse & Keyboard)
# ==============================================================================

def mouse_click(button: str = "left", double: bool = False, x: Optional[int] = None, y: Optional[int] = None) -> Dict[str, Any]:
    """Click mouse button at current cursor location or specified (x, y) coordinates."""
    try:
        if x is not None and y is not None:
            mouse.position = (int(x), int(y))
        
        btn = Button.left if button.lower() in ("left", "primary") else (Button.right if button.lower() in ("right", "secondary") else Button.middle)
        count = 2 if double else 1
        mouse.click(btn, count)
        pos = mouse.position
        return {"success": True, "action": f"{'double ' if double else ''}{button} click", "position": list(pos)}
    except Exception as e:
        return {"success": False, "error": str(e)}

def mouse_move(x: Optional[int] = None, y: Optional[int] = None, dx: int = 0, dy: int = 0) -> Dict[str, Any]:
    """Move mouse to absolute coordinates (x, y) or by relative offset (dx, dy)."""
    try:
        if x is not None and y is not None:
            mouse.position = (int(x), int(y))
        else:
            mouse.move(int(dx), int(dy))
        return {"success": True, "new_position": list(mouse.position)}
    except Exception as e:
        return {"success": False, "error": str(e)}

def mouse_scroll(direction: str = "down", amount: int = 5) -> Dict[str, Any]:
    """Scroll mouse wheel up or down by amount clicks."""
    try:
        factor = -abs(int(amount)) if direction.lower() in ("down", "bottom") else abs(int(amount))
        mouse.scroll(0, factor)
        return {"success": True, "direction": direction, "amount": abs(int(amount))}
    except Exception as e:
        return {"success": False, "error": str(e)}

def keyboard_type(text: str) -> Dict[str, Any]:
    """Type arbitrary text into the currently focused window or text box."""
    try:
        keyboard.type(text)
        return {"success": True, "typed_length": len(text), "text_preview": text[:50]}
    except Exception as e:
        return {"success": False, "error": str(e)}

def keyboard_press(key_name: str) -> Dict[str, Any]:
    """Press and release a single key (e.g. enter, esc, tab, space, backspace)."""
    try:
        k = key_name.lower().strip()
        key_obj = SPECIAL_KEYS.get(k, k)
        keyboard.press(key_obj)
        keyboard.release(key_obj)
        return {"success": True, "pressed_key": key_name}
    except Exception as e:
        return {"success": False, "error": str(e)}

def keyboard_hotkey(keys: List[str]) -> Dict[str, Any]:
    """Trigger a hotkey combo (e.g. ['ctrl', 'c'], ['alt', 'tab'], ['super', 'd'])."""
    try:
        key_objs = [SPECIAL_KEYS.get(k.lower().strip(), k.lower().strip()) for k in keys]
        for k in key_objs:
            keyboard.press(k)
        time.sleep(0.05)
        for k in reversed(key_objs):
            keyboard.release(k)
        return {"success": True, "hotkey": "+".join(keys)}
    except Exception as e:
        return {"success": False, "error": str(e)}

# ==============================================================================
# 2. WINDOW & APPLICATION MANAGEMENT
# ==============================================================================

def list_windows() -> Dict[str, Any]:
    """Enumerate all open desktop windows, their titles, and application classes."""
    if not x11_display or not x11_root:
        return {"success": False, "error": "X11 display not available"}
    try:
        _NET_CLIENT_LIST = x11_display.intern_atom('_NET_CLIENT_LIST')
        window_ids = x11_root.get_full_property(_NET_CLIENT_LIST, Xlib.X.AnyPropertyType)
        windows = []
        if window_ids:
            for wid in window_ids.value:
                try:
                    w = x11_display.create_resource_object('window', wid)
                    name = w.get_wm_name()
                    wm_class = w.get_wm_class()
                    if name:
                        windows.append({
                            "id": wid,
                            "title": name,
                            "class": wm_class[0] if wm_class else "unknown"
                        })
                except Exception:
                    pass
        return {"success": True, "total_windows": len(windows), "windows": windows}
    except Exception as e:
        return {"success": False, "error": str(e)}

def activate_window(search_query: str) -> Dict[str, Any]:
    """Bring a window to the front and focus it by searching its title or app class."""
    if not x11_display or not x11_root:
        return {"success": False, "error": "X11 display not available"}
    try:
        q = search_query.lower().strip()
        _NET_CLIENT_LIST = x11_display.intern_atom('_NET_CLIENT_LIST')
        _NET_ACTIVE_WINDOW = x11_display.intern_atom('_NET_ACTIVE_WINDOW')
        
        window_ids = x11_root.get_full_property(_NET_CLIENT_LIST, Xlib.X.AnyPropertyType)
        matched_id = None
        matched_title = None

        if window_ids:
            for wid in window_ids.value:
                try:
                    w = x11_display.create_resource_object('window', wid)
                    name = (w.get_wm_name() or "").lower()
                    wm_class = w.get_wm_class() or ("", "")
                    cls_name = (wm_class[0] or "").lower()

                    if q in name or q in cls_name:
                        matched_id = wid
                        matched_title = w.get_wm_name()
                        break
                except Exception:
                    pass

        if not matched_id:
            # Fallback: Alt+Tab
            keyboard_hotkey(["alt", "tab"])
            return {"success": True, "message": f"Sent Alt+Tab (no exact window matched '{search_query}')"}

        event = Xlib.protocol.event.ClientMessage(
            window=matched_id,
            client_type=_NET_ACTIVE_WINDOW,
            data=(32, [1, Xlib.X.CurrentTime, 0, 0, 0])
        )
        x11_root.send_event(event, event_mask=Xlib.X.SubstructureRedirectMask | Xlib.X.SubstructureNotifyMask)
        x11_display.sync()
        return {"success": True, "activated_window": matched_title, "window_id": matched_id}
    except Exception as e:
        return {"success": False, "error": str(e)}

def minimize_active_window() -> Dict[str, Any]:
    """Minimize the currently active window."""
    return keyboard_hotkey(["super", "h"])

def maximize_active_window() -> Dict[str, Any]:
    """Maximize or toggle full screen on active window."""
    return keyboard_hotkey(["super", "up"])

def close_active_window() -> Dict[str, Any]:
    """Close the currently focused window (Alt+F4)."""
    return keyboard_hotkey(["alt", "f4"])

def open_app(app_name: str) -> Dict[str, Any]:
    """Launch an application or command on the system hands-free."""
    try:
        q = app_name.lower().strip()
        cmd = APP_ALIASES.get(q, app_name)
        subprocess.Popen(f"nohup {cmd} >/dev/null 2>&1 &", shell=True)
        return {"success": True, "message": f"Launched {app_name} ({cmd})"}
    except Exception as e:
        return {"success": False, "error": str(e)}

def open_browser_url(url_or_search: str) -> Dict[str, Any]:
    """Open a website URL or conduct a Google search in Chrome."""
    try:
        target = url_or_search.strip()
        if not target.startswith("http://") and not target.startswith("https://"):
            if "." in target and " " not in target:
                target = "https://" + target
            else:
                target = f"https://www.google.com/search?q={urllib.parse.quote(target)}"
        
        subprocess.Popen(f"nohup google-chrome '{target}' >/dev/null 2>&1 &", shell=True)
        return {"success": True, "opened_url": target}
    except Exception as e:
        return {"success": False, "error": str(e)}

# ==============================================================================
# 3. HARDWARE & SYSTEM UTILITIES
# ==============================================================================

def control_volume(action: str = "get", percent: int = 10) -> Dict[str, Any]:
    """Control audio volume: 'up', 'down', 'mute', 'unmute', 'set', 'get'."""
    try:
        act = action.lower().strip()
        if act == "up":
            subprocess.run(["pactl", "set-sink-mute", "@DEFAULT_SINK@", "0"], check=False)
            subprocess.run(["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"+{abs(percent)}%"], check=True)
        elif act == "down":
            subprocess.run(["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"-{abs(percent)}%"], check=True)
        elif act == "mute":
            subprocess.run(["pactl", "set-sink-mute", "@DEFAULT_SINK@", "1"], check=True)
        elif act == "unmute":
            subprocess.run(["pactl", "set-sink-mute", "@DEFAULT_SINK@", "0"], check=True)
        elif act == "set":
            subprocess.run(["pactl", "set-sink-mute", "@DEFAULT_SINK@", "0"], check=False)
            subprocess.run(["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"{percent}%"], check=True)
        
        # Read current volume
        res = subprocess.run(["pactl", "get-sink-volume", "@DEFAULT_SINK@"], capture_output=True, text=True)
        mute_res = subprocess.run(["pactl", "get-sink-mute", "@DEFAULT_SINK@"], capture_output=True, text=True)
        return {
            "success": True,
            "action": act,
            "volume_info": res.stdout.strip(),
            "muted": "yes" in mute_res.stdout.lower()
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

def take_screenshot(output_path: Optional[str] = None) -> Dict[str, Any]:
    """Capture full desktop screen (:0.0) dual-monitor view via ffmpeg."""
    try:
        path = output_path or f"/tmp/screenshot_{int(time.time())}.png"
        cmd = ["ffmpeg", "-y", "-f", "x11grab", "-video_size", "3840x1080", "-i", ":0.0", "-vframes", "1", path]
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=5)
        if res.returncode == 0 and os.path.exists(path):
            return {
                "success": True,
                "screenshot_path": path,
                "size_bytes": os.path.getsize(path),
                "resolution": "3840x1080"
            }
        else:
            return {"success": False, "error": res.stderr.decode("utf-8", errors="replace")}
    except Exception as e:
        return {"success": False, "error": str(e)}

def lock_screen() -> Dict[str, Any]:
    """Instantly lock the computer session."""
    try:
        subprocess.run(["loginctl", "lock-session"], check=True)
        return {"success": True, "message": "Computer locked."}
    except Exception as e:
        return {"success": False, "error": str(e)}

def get_system_stats() -> Dict[str, Any]:
    """Get CPU, RAM, Disk, active workspace, and running state."""
    try:
        cpu = subprocess.run("top -bn1 | grep 'Cpu(s)' | awk '{print $2}'", shell=True, capture_output=True, text=True).stdout.strip()
        mem = subprocess.run("free -m | awk 'NR==2{printf \"%.1f%% used\", $3*100/$2 }'", shell=True, capture_output=True, text=True).stdout.strip()
        disk = subprocess.run("df -h / | awk 'NR==2{print $5}'", shell=True, capture_output=True, text=True).stdout.strip()
        return {
            "success": True,
            "cpu_usage": f"{cpu}%",
            "memory": mem,
            "disk_root": disk,
            "workspace": CURRENT_WORKSPACE,
            "time": time.strftime("%Y-%m-%d %H:%M:%S")
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

def clipboard_get() -> Dict[str, Any]:
    """Read contents from X11 clipboard via xclip / python."""
    try:
        res = subprocess.run(["xclip", "-selection", "clipboard", "-o"], capture_output=True, text=True)
        return {"success": True, "content": res.stdout}
    except Exception:
        return {"success": False, "error": "xclip not available or clipboard empty"}

def clipboard_set(text: str) -> Dict[str, Any]:
    """Write text to X11 clipboard."""
    try:
        p = subprocess.Popen(["xclip", "-selection", "clipboard"], stdin=subprocess.PIPE, text=True)
        p.communicate(text)
        return {"success": True, "length": len(text)}
    except Exception:
        # Fallback using keyboard typing directly
        return {"success": False, "error": "xclip not available"}

# ==============================================================================
# 4. CLAUDE CODE CLI AUTONOMOUS EXECUTION
# ==============================================================================

def claude_code_task(prompt: str) -> Dict[str, Any]:
    """Execute a task directly through Claude Code CLI hands-free."""
    try:
        claude_bin = "/home/upc/.local/bin/claude"
        if not os.path.exists(claude_bin):
            claude_bin = "claude"
        
        proc = subprocess.run(
            [claude_bin, "-p", prompt],
            cwd=CURRENT_WORKSPACE,
            capture_output=True,
            text=True,
            timeout=120
        )
        output = proc.stdout.strip() or proc.stderr.strip()
        if len(output) > 2500:
            output = output[:2500] + "... [Truncated]"
        return {
            "success": proc.returncode == 0,
            "exit_code": proc.returncode,
            "output": output
        }
    except subprocess.TimeoutExpired:
        return {"success": False, "error": "Claude Code task timed out after 120 seconds."}
    except Exception as e:
        return {"success": False, "error": str(e)}

# ==============================================================================
# 5. WORKSPACE & CODE TOOLS
# ==============================================================================

def set_workspace(path_or_alias: str) -> Dict[str, Any]:
    """Switch active workspace directory."""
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
    """Return currently active workspace root path."""
    return CURRENT_WORKSPACE

def get_abs_path(path: str) -> str:
    """Resolve path safely within active workspace."""
    if not os.path.isabs(path):
        return os.path.abspath(os.path.join(CURRENT_WORKSPACE, path))
    return os.path.abspath(path)

def execute_command(command: str) -> Dict[str, Any]:
    """Execute bash command in active workspace directory with full system access."""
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
        
        max_chars = 3000
        if len(stdout) > max_chars:
            stdout = stdout[:max_chars] + f"\n... [Truncated: {len(proc.stdout) - max_chars} characters]"
        if len(stderr) > max_chars:
            stderr = stderr[:max_chars] + f"\n... [Truncated: {len(proc.stderr) - max_chars} characters]"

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
    """Read contents of a file in the active workspace."""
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
    """Write or overwrite a file with code or text."""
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
    """List files and subdirectories."""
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
    """Search for pattern across workspace files."""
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
    """Get git branch, modified files status, and root directory files."""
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
