#!/usr/bin/env python3
"""Antigravity Voice Agent - Hands-Free Autonomous System Controller
"Claude, but hands-free" - Total voice control over the entire system.
No mouse, no keyboard required. Full OS GUI, terminal, window, audio,
coding tools, and Claude pair-programming with sub-second response times.
"""

import os
import sys
import time
import json
import re
import wave
import struct
import math
import asyncio
import subprocess
import argparse
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv

# Terminal UI
try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.text import Text
    console = Console()
except ImportError:
    class DummyConsole:
        def print(self, *args, **kwargs):
            print(*args)
    console = DummyConsole()

import speech_recognition as sr
import edge_tts

# Import all OS & workspace tools
import tools

# Load keys & configs
load_dotenv("/home/upc/.omniroute/server.env")
load_dotenv("/home/upc/.omniroute/.env")
load_dotenv("/home/upc/every_thing_claude/.env")
load_dotenv(os.path.expanduser("~/.config/antigravity/env"))

DEFAULT_VOICE = "en-US-ChristopherNeural"
DEFAULT_GATEWAY_URL = os.environ.get("FASTAPI_GATEWAY_URL", "http://localhost:8008")
DEFAULT_GATEWAY_MODEL = "claude-3-5-haiku-20241022"

CHIME_SOUND = "/usr/share/sounds/freedesktop/stereo/message.oga"

# Full function schemas for Claude / GPT Gateway
TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "mouse_click",
            "description": "Click the mouse at current cursor position or specific (x, y) coordinates.",
            "parameters": {
                "type": "object",
                "properties": {
                    "button": {"type": "string", "enum": ["left", "right", "middle"], "default": "left"},
                    "double": {"type": "boolean", "default": False},
                    "x": {"type": "integer", "description": "Optional X coordinate"},
                    "y": {"type": "integer", "description": "Optional Y coordinate"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "mouse_move",
            "description": "Move the mouse cursor to absolute coordinates or relative delta.",
            "parameters": {
                "type": "object",
                "properties": {
                    "x": {"type": "integer", "description": "Absolute X coordinate"},
                    "y": {"type": "integer", "description": "Absolute Y coordinate"},
                    "dx": {"type": "integer", "description": "Relative X delta", "default": 0},
                    "dy": {"type": "integer", "description": "Relative Y delta", "default": 0}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "mouse_scroll",
            "description": "Scroll the mouse wheel up or down.",
            "parameters": {
                "type": "object",
                "properties": {
                    "direction": {"type": "string", "enum": ["up", "down"], "default": "down"},
                    "amount": {"type": "integer", "default": 5}
                },
                "required": ["direction"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "keyboard_type",
            "description": "Type text into the currently active window or input box.",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {"type": "string", "description": "Text to type"}
                },
                "required": ["text"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "keyboard_press",
            "description": "Press a key: enter, escape, tab, space, backspace, up, down, left, right.",
            "parameters": {
                "type": "object",
                "properties": {
                    "key_name": {"type": "string", "description": "Key name to press"}
                },
                "required": ["key_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "keyboard_hotkey",
            "description": "Trigger a keyboard shortcut combo like ['ctrl', 'c'], ['alt', 'tab'], ['super', 'd'].",
            "parameters": {
                "type": "object",
                "properties": {
                    "keys": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Keys in combo"
                    }
                },
                "required": ["keys"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "open_app",
            "description": "Launch a desktop application (chrome, code, terminal, files, calculator, monitor, settings).",
            "parameters": {
                "type": "object",
                "properties": {
                    "app_name": {"type": "string", "description": "Name or executable of the application"}
                },
                "required": ["app_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "open_browser_url",
            "description": "Open a website URL or search Google in the browser.",
            "parameters": {
                "type": "object",
                "properties": {
                    "url_or_search": {"type": "string", "description": "URL or search query"}
                },
                "required": ["url_or_search"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_windows",
            "description": "List all open application windows and their titles.",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "activate_window",
            "description": "Bring an open window to the front by title or app name (e.g. 'chrome', 'code', 'terminal').",
            "parameters": {
                "type": "object",
                "properties": {
                    "search_query": {"type": "string", "description": "App or window title query"}
                },
                "required": ["search_query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "control_volume",
            "description": "Control audio volume: 'up', 'down', 'mute', 'unmute', 'set', 'get'.",
            "parameters": {
                "type": "object",
                "properties": {
                    "action": {"type": "string", "enum": ["up", "down", "mute", "unmute", "set", "get"]},
                    "percent": {"type": "integer", "default": 10}
                },
                "required": ["action"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "take_screenshot",
            "description": "Capture the full dual-monitor screen and return the screenshot file path.",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "lock_screen",
            "description": "Instantly lock the computer session.",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_system_stats",
            "description": "Get real-time CPU, RAM, Disk, time, and system health.",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "claude_code_task",
            "description": "Delegate complex coding, refactoring, building, or multi-step engineering tasks to Claude Code CLI.",
            "parameters": {
                "type": "object",
                "properties": {
                    "prompt": {"type": "string", "description": "The exact instruction or task for Claude Code"}
                },
                "required": ["prompt"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "execute_command",
            "description": "Execute any shell command in the terminal (git, bash, docker, python, npm).",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {"type": "string", "description": "Shell command line"}
                },
                "required": ["command"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read file contents in workspace.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "File path"},
                    "start_line": {"type": "integer", "default": 1},
                    "num_lines": {"type": "integer", "default": 100}
                },
                "required": ["path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Write or overwrite a file with code or text.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Target file path"},
                    "content": {"type": "string", "description": "Content to write"}
                },
                "required": ["path", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_directory",
            "description": "List files and directories in a path.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "default": "."}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_code",
            "description": "Grep search for code pattern across files.",
            "parameters": {
                "type": "object",
                "properties": {
                    "pattern": {"type": "string", "description": "Search pattern"},
                    "path": {"type": "string", "default": "."}
                },
                "required": ["pattern"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_workspace_summary",
            "description": "Get git branch, modified files status, and root directory contents.",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "set_workspace",
            "description": "Switch active workspace directory.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path_or_alias": {"type": "string", "description": "Workspace alias or path"}
                },
                "required": ["path_or_alias"]
            }
        }
    }
]

def dispatch_tool(name: str, args: Dict[str, Any]) -> Dict[str, Any]:
    """Execute tool and return result dictionary."""
    if hasattr(tools, name):
        func = getattr(tools, name)
        try:
            return func(**args)
        except Exception as e:
            return {"success": False, "error": str(e)}
    return {"success": False, "error": f"Unknown tool: {name}"}

def notify_desktop(title: str, message: str):
    """Show quick toast notification on desktop."""
    try:
        subprocess.run(["notify-send", "-t", "2500", "-i", "audio-input-microphone", title, message], check=False)
    except Exception:
        pass

def play_audio_chime():
    """Play subtle acoustic feedback cue."""
    if os.path.exists(CHIME_SOUND):
        try:
            subprocess.Popen(["paplay", CHIME_SOUND], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            pass

def build_system_prompt() -> str:
    ws = tools.get_workspace()
    return f"""You are Antigravity Voice, the hands-free AI voice assistant and pair programmer controlling this entire Linux computer.
Active workspace: {ws}

The user is speaking to you hands-free via microphone. They have ZERO mouse or keyboard and rely 100% on your voice and actions.

Capabilities:
1. Full OS GUI: mouse click/move/scroll, keyboard typing, pressing keys, window activation/switching/closing, desktop apps (Chrome, VS Code, Terminal, Files).
2. Hardware: Volume up/down/mute, screenshot capture, lock screen, system stats.
3. Code & Terminal: Running bash commands, reading/writing files, git operations, and Claude Code execution.

Rules:
1. Keep spoken answers concise (1-2 clear, conversational sentences).
2. When the user gives an action command, invoke the corresponding tool.
3. Summarize tool outcomes clearly and conversationally.
"""

# ==============================================================================
# FAST ZERO-LATENCY DIRECT MACRO ENGINE (<10ms)
# ==============================================================================

def execute_direct_macro(text: str) -> Optional[str]:
    """Inspects text for direct physical computer commands and executes immediately.
    Returns spoken confirmation string, or None if the request requires LLM reasoning.
    """
    raw = text.strip()
    lower = raw.lower().strip()

    # Strip conversational prefixes: "antigravity", "jarvis", "computer", "claude", "please", "can you", "hey"
    clean = re.sub(r"^(antigravity|jarvis|computer|claude|hey claude|hey antigravity|please|can you|could you)\s*[,:]?\s*", "", lower).strip()

    # 1. Mouse Clicks
    if clean in ("click", "left click", "click mouse", "single click"):
        tools.mouse_click(button="left")
        notify_desktop("🖱️ Mouse Click", "Left Click")
        return "Clicked."
    if clean in ("double click", "double click mouse"):
        tools.mouse_click(button="left", double=True)
        notify_desktop("🖱️ Mouse Click", "Double Click")
        return "Double clicked."
    if clean in ("right click", "context menu"):
        tools.mouse_click(button="right")
        notify_desktop("🖱️ Mouse Click", "Right Click")
        return "Right clicked."

    # 2. Mouse Scrolling
    if clean in ("scroll down", "scroll downward", "scroll page down"):
        tools.mouse_scroll("down", 6)
        return "Scrolled down."
    if clean in ("scroll up", "scroll upward", "scroll page up"):
        tools.mouse_scroll("up", 6)
        return "Scrolled up."
    if clean in ("page down", "next page"):
        tools.keyboard_press("page_down")
        return "Page down."
    if clean in ("page up", "previous page"):
        tools.keyboard_press("page_up")
        return "Page up."

    # 3. Mouse Movement
    if clean == "move mouse center" or clean == "mouse to center":
        tools.mouse_move(x=1920, y=540)
        return "Mouse centered."
    m_move = re.match(r"^move (?:mouse )?(up|down|left|right)(?:\s+by)?(?:\s+(\d+))?", clean)
    if m_move:
        direction = m_move.group(1)
        pixels = int(m_move.group(2)) if m_move.group(2) else 150
        dx = pixels if direction == "right" else (-pixels if direction == "left" else 0)
        dy = pixels if direction == "down" else (-pixels if direction == "up" else 0)
        tools.mouse_move(dx=dx, dy=dy)
        return f"Moved mouse {direction}."

    # 4. Keyboard Typing & Text Input
    m_type = re.match(r"^(?:type|write|input)\s+(.+)", clean)
    if m_type:
        to_type = m_type.group(1)
        tools.keyboard_type(to_type)
        notify_desktop("⌨️ Typing", to_type[:40])
        return f"Typed: {to_type}."

    # 5. Key Presses
    if clean in ("press enter", "hit enter", "enter"):
        tools.keyboard_press("enter")
        return "Enter."
    if clean in ("press escape", "hit escape", "escape", "cancel"):
        tools.keyboard_press("escape")
        return "Escape."
    if clean in ("press tab", "tab"):
        tools.keyboard_press("tab")
        return "Tab."
    if clean in ("press space", "space bar", "space"):
        tools.keyboard_press("space")
        return "Space."
    if clean in ("press backspace", "backspace", "delete that"):
        tools.keyboard_press("backspace")
        return "Deleted."

    # 6. Shortcuts
    if clean in ("copy", "copy that", "copy selection"):
        tools.keyboard_hotkey(["ctrl", "c"])
        return "Copied."
    if clean in ("paste", "paste that"):
        tools.keyboard_hotkey(["ctrl", "v"])
        return "Pasted."
    if clean in ("select all", "select everything"):
        tools.keyboard_hotkey(["ctrl", "a"])
        return "Selected all."
    if clean in ("undo", "undo that"):
        tools.keyboard_hotkey(["ctrl", "z"])
        return "Undo."
    if clean in ("save", "save file", "save this"):
        tools.keyboard_hotkey(["ctrl", "s"])
        return "Saved."

    # 7. Window Management
    if clean in ("switch window", "next window", "alt tab"):
        tools.keyboard_hotkey(["alt", "tab"])
        return "Switched window."
    if clean in ("close window", "close this window"):
        tools.close_active_window()
        return "Window closed."
    if clean in ("close tab", "close current tab"):
        tools.keyboard_hotkey(["ctrl", "w"])
        return "Tab closed."
    if clean in ("new tab", "open new tab"):
        tools.keyboard_hotkey(["ctrl", "t"])
        return "New tab."
    if clean in ("show desktop", "minimize all", "go to desktop"):
        tools.keyboard_hotkey(["super", "d"])
        return "Showing desktop."
    if clean in ("maximize", "full screen", "maximize window"):
        tools.maximize_active_window()
        return "Maximized."
    if clean in ("minimize", "minimize window"):
        tools.minimize_active_window()
        return "Minimized."

    # 8. Switching to Specific Windows
    m_switch = re.match(r"^(?:switch to|focus|activate|bring up)\s+(.+)", clean)
    if m_switch:
        target_win = m_switch.group(1).strip()
        res = tools.activate_window(target_win)
        if res.get("success"):
            notify_desktop("🪟 Window Focused", target_win)
            return f"Switched to {res.get('activated_window', target_win)}."

    # 9. Launching Applications
    m_app = re.match(r"^(?:open|launch|start)\s+(.+)", clean)
    if m_app:
        app_target = m_app.group(1).strip()
        if app_target.startswith("url ") or app_target.startswith("http") or "." in app_target:
            tools.open_browser_url(app_target.replace("url ", ""))
            return f"Opening {app_target} in browser."
        else:
            tools.open_app(app_target)
            notify_desktop("🚀 App Launched", app_target)
            return f"Opening {app_target}."

    # 10. Web Navigation & Google Search
    m_search = re.match(r"^(?:search google for|google search for|search for|google)\s+(.+)", clean)
    if m_search:
        q = m_search.group(1).strip()
        tools.open_browser_url(q)
        notify_desktop("🔍 Google Search", q)
        return f"Searching Google for {q}."
    if clean in ("open youtube", "launch youtube"):
        tools.open_browser_url("https://youtube.com")
        return "Opening YouTube."

    # 11. Hardware & Audio Control
    if clean in ("volume up", "louder", "turn volume up", "increase volume"):
        tools.control_volume("up", 10)
        return "Volume up."
    if clean in ("volume down", "softer", "turn volume down", "decrease volume"):
        tools.control_volume("down", 10)
        return "Volume down."
    if clean in ("mute", "mute audio", "silence"):
        tools.control_volume("mute")
        return "Muted."
    if clean in ("unmute", "unmute audio"):
        tools.control_volume("unmute")
        return "Unmuted."
    m_vol = re.match(r"^(?:set volume to|volume)\s+(\d+)(?:%)?", clean)
    if m_vol:
        val = int(m_vol.group(1))
        tools.control_volume("set", val)
        return f"Volume set to {val} percent."

    # 12. Screenshots & Screen Locking
    if clean in ("take screenshot", "capture screen", "screenshot"):
        res = tools.take_screenshot()
        if res.get("success"):
            notify_desktop("📸 Screenshot Captured", res.get("screenshot_path", ""))
            return "Screenshot captured and saved."
        return "Screenshot capture failed."
    if clean in ("lock screen", "lock computer", "lock pc"):
        tools.lock_screen()
        return "Computer locked."

    # 13. System Status & Health
    if clean in ("what time is it", "tell me the time", "current time"):
        curr_time = time.strftime("%I:%M %p")
        return f"It is currently {curr_time}."
    if any(k in clean for k in ("system status", "cpu status", "ram status", "how is the system", "system health")):
        stats = tools.get_system_stats()
        return f"CPU is at {stats.get('cpu_usage')}, RAM is {stats.get('memory')}, and disk is {stats.get('disk_root')} used."
    if clean in ("git status", "what is the git status"):
        summary = tools.get_workspace_summary()
        return f"On branch {summary.get('git_branch')}. Git status is {summary.get('git_status')}."

    return None

# ==============================================================================
# UNIVERSAL LLM CLIENT (FastAPI Gateway / OmniRoute / OpenRouter)
# ==============================================================================

class UniversalLLMClient:
    """Connects to the local FastAPI Gateway (localhost:8008), OmniRoute, or OpenRouter."""
    def __init__(self, backend: str = "gateway", model: str = DEFAULT_GATEWAY_MODEL, api_key: Optional[str] = None):
        self.backend = backend.lower()
        self.model = model
        self.api_key = api_key

        if self.backend == "gateway":
            self.url = f"{DEFAULT_GATEWAY_URL}/v1/chat/completions"
            self.headers = {"Content-Type": "application/json"}
        elif self.backend == "omniroute":
            self.url = os.environ.get("OMNIROUTE_URL", "http://127.0.0.1:20128/api/v1/chat/completions")
            self.headers = {"Content-Type": "application/json", "Authorization": "Bearer sk-omniroute"}
        elif self.backend == "openrouter":
            self.url = "https://openrouter.ai/api/v1/chat/completions"
            key = self.api_key or os.environ.get("OPENROUTER_API_KEY", "")
            self.headers = {"Content-Type": "application/json", "Authorization": f"Bearer {key}"}
        elif self.backend == "ollama":
            self.url = "http://127.0.0.1:11434/api/chat"
            self.headers = {"Content-Type": "application/json"}
        else:
            self.url = f"{DEFAULT_GATEWAY_URL}/v1/chat/completions"
            self.headers = {"Content-Type": "application/json"}

    def query(self, messages: List[Dict[str, Any]], tools: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        """Send chat completion request and return content and tool calls."""
        import urllib.request

        body: Dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "max_tokens": 500,
            "temperature": 0.3
        }
        if tools and self.backend in ("gateway", "omniroute", "openrouter"):
            body["tools"] = tools

        data = json.dumps(body).encode("utf-8")
        req = urllib.request.Request(self.url, data=data, headers=self.headers)

        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                res_json = json.loads(resp.read().decode("utf-8"))
        except Exception as e:
            console.print(f"[dim red]LLM Request Error ({self.backend}):[/dim red] {e}")
            return {"content": "I encountered a communication error with the AI gateway.", "tool_calls": []}

        choice = res_json.get("choices", [{}])[0]
        msg = choice.get("message", {})
        content = msg.get("content") or ""
        raw_tool_calls = msg.get("tool_calls", [])

        tool_calls = []
        for tc in raw_tool_calls:
            fn = tc.get("function", {})
            fn_name = fn.get("name")
            fn_args_raw = fn.get("arguments", "{}")
            try:
                fn_args = json.loads(fn_args_raw) if isinstance(fn_args_raw, str) else fn_args_raw
            except Exception:
                fn_args = {}
            if fn_name:
                tool_calls.append({
                    "id": tc.get("id", f"call-{int(time.time()*1000)}"),
                    "name": fn_name,
                    "args": fn_args
                })

        return {
            "content": content,
            "tool_calls": tool_calls
        }

# ==============================================================================
# SPEECH SYNTHESIS (Edge-TTS Neural Voice + Local spd-say fallback)
# ==============================================================================

class SpeechSpeaker:
    """Text-to-speech engine using Microsoft Edge-TTS with crystal-clear human speech."""
    def __init__(self, voice: str = DEFAULT_VOICE):
        self.voice = voice

    async def speak(self, text: str):
        if not text or not text.strip():
            return

        # Strip code fences, tables, or markdown formatting for speech
        clean_text = text.replace("```", "").replace("*", "").replace("#", "").strip()
        clean_text = re.sub(r"\[.*?\]\(.*?\)", "", clean_text)
        if len(clean_text) > 400:
            clean_text = clean_text[:400] + "... and more."

        tmp_mp3 = f"/tmp/voice_out_{os.getpid()}_{int(time.time()*1000)}.mp3"
        try:
            communicate = edge_tts.Communicate(clean_text, self.voice)
            await communicate.save(tmp_mp3)

            # Play audio cleanly
            subprocess.run(["ffplay", "-nodisp", "-autoexit", tmp_mp3], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
        except Exception as e:
            # Fallback to local spd-say
            try:
                subprocess.run(["spd-say", "-r", "15", clean_text], check=False)
            except Exception:
                console.print(f"[dim red]TTS Playback error:[/dim red] {e}")
        finally:
            if os.path.exists(tmp_mp3):
                try:
                    os.remove(tmp_mp3)
                except Exception:
                    pass

# ==============================================================================
# HANDS-FREE VOICE RECORDER & VAD
# ==============================================================================

class VoiceRecorder:
    """Continuous microphone recording using arecord with speech detection and transcription."""
    def __init__(self, sample_rate: int = 16000):
        self.sample_rate = sample_rate
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = 350
        self.recognizer.dynamic_energy_threshold = True

    def record_phrase_vad(self, silence_threshold_sec: float = 0.7, max_duration: int = 15) -> Optional[str]:
        """Record audio until silence is detected, then transcribe."""
        chunk_size = 1024
        bytes_per_sample = 2
        chunk_bytes = chunk_size * bytes_per_sample

        proc = subprocess.Popen(
            ["arecord", "-q", "-r", str(self.sample_rate), "-c", "1", "-f", "S16_LE", "-t", "raw"],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL
        )

        frames = []
        is_speaking = False
        silence_start = None
        start_time = time.time()
        threshold = 300

        try:
            while time.time() - start_time < max_duration:
                raw_chunk = proc.stdout.read(chunk_bytes)
                if not raw_chunk:
                    break

                frames.append(raw_chunk)

                count = len(raw_chunk) // 2
                shorts = struct.unpack(f"<{count}h", raw_chunk)
                sum_squares = sum(s * s for s in shorts)
                rms = math.sqrt(sum_squares / count) if count > 0 else 0

                if rms > threshold:
                    is_speaking = True
                    silence_start = None
                elif is_speaking:
                    if silence_start is None:
                        silence_start = time.time()
                    elif time.time() - silence_start > silence_threshold_sec:
                        # User finished speaking
                        break
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=0.5)
            except Exception:
                proc.kill()

        if not is_speaking or not frames:
            return None

        # Play chime to signal phrase captured
        play_audio_chime()

        tmp_wav = f"/tmp/voice_in_{os.getpid()}_{int(time.time()*1000)}.wav"
        try:
            with wave.open(tmp_wav, "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(bytes_per_sample)
                wf.setframerate(self.sample_rate)
                wf.writeframes(b"".join(frames))

            with sr.AudioFile(tmp_wav) as source:
                audio = self.recognizer.record(source)
                try:
                    text = self.recognizer.recognize_google(audio)
                    return text.strip()
                except sr.UnknownValueError:
                    return None
                except Exception as e:
                    console.print(f"[dim red]Recognition error:[/dim red] {e}")
                    return None
        finally:
            if os.path.exists(tmp_wav):
                try:
                    os.remove(tmp_wav)
                except Exception:
                    pass

    def record_phrase_ptt(self) -> Optional[str]:
        """Push-to-Talk alternative (Press Enter to speak)."""
        try:
            input("Press [Enter] to start speaking...")
        except (KeyboardInterrupt, EOFError):
            return None

        console.print("[bold red]🔴 Recording... Speak now! Press [Enter] when done.[/bold red]")
        tmp_wav = f"/tmp/voice_ptt_{os.getpid()}.wav"
        proc = subprocess.Popen(
            ["arecord", "-q", "-r", str(self.sample_rate), "-c", "1", "-f", "S16_LE", tmp_wav]
        )
        try:
            input()
        except (KeyboardInterrupt, EOFError):
            pass
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=0.5)
            except Exception:
                proc.kill()

        try:
            with sr.AudioFile(tmp_wav) as source:
                audio = self.recognizer.record(source)
                try:
                    text = self.recognizer.recognize_google(audio)
                    return text.strip()
                except sr.UnknownValueError:
                    return None
                except Exception as e:
                    return None
        finally:
            if os.path.exists(tmp_wav):
                try:
                    os.remove(tmp_wav)
                except Exception:
                    pass

# ==============================================================================
# MAIN ENTRYPOINT
# ==============================================================================

def main():
    parser = argparse.ArgumentParser(description="Antigravity Voice Agent - Hands-Free System Controller")
    parser.add_argument("--backend", default="gateway", choices=["gateway", "omniroute", "openrouter", "ollama"],
                        help="LLM backend (default: gateway on localhost:8008)")
    parser.add_argument("--model", default=DEFAULT_GATEWAY_MODEL,
                        help=f"Model name (default: {DEFAULT_GATEWAY_MODEL})")
    parser.add_argument("--voice", default=DEFAULT_VOICE,
                        help="Edge-TTS voice (default: en-US-ChristopherNeural)")
    parser.add_argument("--workspace", default=None,
                        help="Active workspace directory")
    parser.add_argument("--ptt", action="store_true",
                        help="Push-to-Talk mode instead of Hands-Free VAD")
    args = parser.parse_args()

    if args.workspace:
        tools.set_workspace(args.workspace)

    client = UniversalLLMClient(backend=args.backend, model=args.model)
    speaker = SpeechSpeaker(voice=args.voice)
    recorder = VoiceRecorder(sample_rate=16000)

    active_ws = tools.get_workspace()

    # Unmute audio automatically
    tools.control_volume("unmute")

    console.print(Panel(
        f"[bold green]🚀 Antigravity Hands-Free Voice Controller[/bold green]\n"
        f"[cyan]Backend:[/cyan] {args.backend.upper()} ({args.model})\n"
        f"[cyan]Voice:[/cyan] {args.voice}  |  [cyan]Audio Output:[/cyan] Unmuted & Ready\n"
        f"[cyan]Mode:[/cyan] {'Push-to-Talk' if args.ptt else '100% Hands-Free Continuous Listening (VAD)'}\n"
        f"[cyan]Active Workspace:[/cyan] {active_ws}\n"
        f"[yellow]Full OS Access: Mouse, Keyboard, Windows, Terminal, Apps, Claude Code.[/yellow]\n"
        f"[dim]Speak naturally at your desk — no mouse or keyboard needed. Ctrl+C to stop.[/dim]",
        title="🎙️ Hands-Free Voice Agent", border_style="green"
    ))

    notify_desktop("🎙️ Antigravity Voice Online", "Hands-Free Voice System Ready. Speak naturally!")

    messages: List[Dict[str, Any]] = [
        {"role": "system", "content": build_system_prompt()}
    ]

    greeting = "System online. Antigravity hands-free voice assistant is active and ready."
    console.print(f"[bold green]Antigravity:[/bold green] {greeting}")
    asyncio.run(speaker.speak(greeting))

    while True:
        try:
            if args.ptt:
                user_text = recorder.record_phrase_ptt()
            else:
                console.print("[dim cyan]Listening... (speak naturally)[/dim cyan]")
                user_text = recorder.record_phrase_vad()

            if not user_text:
                continue

            console.print(f"\n[bold cyan]🎙️ You:[/bold cyan] {user_text}")

            # Exit phrases
            if user_text.lower().strip() in ("exit voice", "quit voice", "stop voice agent", "shutdown voice"):
                farewell = "Shutting down hands-free voice system. Goodbye!"
                console.print(f"[bold green]Antigravity:[/bold green] {farewell}")
                asyncio.run(speaker.speak(farewell))
                break

            # ------------------------------------------------------------------
            # 1. Fast-Path Direct Physical Macros (<10ms)
            # ------------------------------------------------------------------
            direct_reply = execute_direct_macro(user_text)
            if direct_reply:
                console.print(f"[bold green]⚡ [Instant Macro]:[/bold green] {direct_reply}")
                asyncio.run(speaker.speak(direct_reply))
                continue

            # ------------------------------------------------------------------
            # 2. Intelligent AI Agent / Claude Pair-Programming
            # ------------------------------------------------------------------
            messages.append({"role": "user", "content": user_text})
            console.print("[dim]Thinking...[/dim]")

            response = client.query(messages, tools=TOOLS_SCHEMA)
            tool_calls = response.get("tool_calls", [])
            content = response.get("content", "")

            # Execute tool calls
            if tool_calls:
                for tc in tool_calls:
                    fn_name = tc.get("name")
                    fn_args = tc.get("args", {})
                    call_id = tc.get("id")

                    console.print(f"[bold magenta]⚙ [Executing]:[/bold magenta] {fn_name}({fn_args})")
                    tool_result = dispatch_tool(fn_name, fn_args)
                    console.print(f"[dim]↳ Result: {str(tool_result)[:180]}...[/dim]")

                    # Append tool message
                    messages.append({
                        "role": "assistant",
                        "content": None,
                        "tool_calls": [{
                            "id": call_id,
                            "type": "function",
                            "function": {"name": fn_name, "arguments": json.dumps(fn_args)}
                        }]
                    })
                    messages.append({
                        "role": "tool",
                        "tool_call_id": call_id,
                        "content": json.dumps(tool_result)
                    })

                # Follow-up conversational synthesis
                follow_up = client.query(messages)
                content = follow_up.get("content", "")

            if not content:
                content = "Done."

            messages.append({"role": "assistant", "content": content})
            console.print(f"[bold green]Antigravity:[/bold green] {content}")
            asyncio.run(speaker.speak(content))

        except KeyboardInterrupt:
            console.print("\n[yellow]Voice Agent paused by user.[/yellow]")
            break
        except Exception as e:
            console.print(f"[red]Error in voice loop:[/red] {e}")
            time.sleep(1)

if __name__ == "__main__":
    main()
