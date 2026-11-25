# 🎙️ Antigravity Hands-Free Voice Controller ("Claude, but hands-free 🤯")

A complete, zero-friction, hands-free voice operating system for Ubuntu Linux.
Access and control your entire computer using voice alone — **no mouse, no keyboard, and zero restrictions**.

Powered by **FastAPI Claude Gateway (`http://localhost:8008`)**, **Claude Code CLI**, **Microsoft Neural Edge-TTS**, and **Direct Physical OS Macro Dispatching**.

---

## ⚡ What Makes This Ultra-Fast

1. **Dual-Path Speed Architecture**:
   * **Direct Physical Macros (<10ms latency)**: Common OS actions (`click`, `scroll down`, `volume up`, `open chrome`, `type hello`, `press enter`, `switch window`, `take screenshot`) execute in milliseconds locally without waiting for any LLM API roundtrip.
   * **Intelligent AI Pair-Programmer (Claude Gateway)**: Complex requests, system reasoning, file reading/writing, terminal commands, and coding instructions route instantly to Claude 3.5 Haiku / Sonnet via your local gateway on `localhost:8008` with full function calling.
2. **100% Hands-Free Continuous VAD**:
   * Microphone continuously monitors ambient audio and auto-calibrates.
   * Detects speech onset, captures your command, and stops recording the millisecond you stop speaking.
   * No buttons, no clicking, no push-to-talk required.
3. **Natural Human Neural Voice (TTS)**:
   * Crystal-clear spoken responses using Microsoft Neural Edge-TTS (`en-US-ChristopherNeural` / `en-US-JennyNeural`).
   * Local `spd-say` fallback for zero-delay speech.
4. **Visual & Auditory Feedback**:
   * High-tech acoustic chime when your speech is captured.
   * Desktop toast notifications (`notify-send`) appear on your monitors for every command.

---

## 🚀 Quick Launch

### 1. From Terminal
```bash
cd /home/upc/every_thing_claude
./antigravity-voice-agent/run_voice.sh
```

### 2. From Desktop (1-Click)
Double-click the **Antigravity Hands-Free Voice Agent** desktop icon on your desktop, or run:
```bash
./antigravity-voice-agent/launch_desktop.sh
```

### 3. Push-to-Talk Mode (Optional)
If you are in a noisy room and prefer manual trigger:
```bash
./antigravity-voice-agent/run_voice.sh --ptt
```

---

## 🗣️ Voice Commands Cheatsheet

### 🖱️ Mouse Control
* *"Click"* / *"Left click"*
* *"Double click"*
* *"Right click"*
* *"Scroll down"* / *"Scroll up"*
* *"Page down"* / *"Page up"*
* *"Move mouse center"*
* *"Move mouse right by 200"* / *"Move mouse up"*

### ⌨️ Typing & Keyboard
* *"Type Hello World"* (types directly into the active text box/terminal)
* *"Press Enter"* / *"Hit Enter"*
* *"Press Escape"*
* *"Press Tab"*
* *"Press Space"*
* *"Press Backspace"* / *"Delete that"*
* *"Copy"* / *"Paste"* / *"Select all"* / *"Undo"* / *"Save"*

### 🪟 Windows & Applications
* *"Open Chrome"* / *"Open browser"*
* *"Open VS Code"* / *"Open code"*
* *"Open terminal"*
* *"Open files"* / *"Open downloads"*
* *"Open calculator"* / *"Open system monitor"*
* *"Switch window"* (Alt+Tab)
* *"Switch to Chrome"* / *"Switch to Code"* / *"Switch to Terminal"*
* *"Close window"* / *"Close tab"* / *"New tab"*
* *"Show desktop"* / *"Minimize"* / *"Maximize"*

### 🌐 Web & Search
* *"Search Google for quantum computing"*
* *"Open YouTube"*
* *"Open url localhost:8085"*

### 🔊 Audio & Hardware
* *"Volume up"* / *"Volume down"*
* *"Mute"* / *"Unmute"*
* *"Set volume to 75 percent"*
* *"Take screenshot"* (captures full dual-monitor screen)
* *"Lock screen"* / *"Lock computer"*

### 💻 System & Status
* *"What time is it?"*
* *"System status"* (reports CPU, RAM, Disk, time)
* *"What is our git status?"*

### 🤖 Claude Pair-Programming ("What should we build?")
* *"Claude, what should we build?"*
* *"Claude, create a simple express server in this directory"*
* *"Read `tools.py` and tell me what tools are available"*
* *"Run git status and tell me modified files"*
* *"Run pytest in the terminal"*
* *"Why did the test fail and how do we fix it?"*

---

## 🛠️ Architecture Overview

```
                   🎙️ User Voice (Hands-Free)
                                │
                      [arecord + VAD]
                                │
                    [Google Speech-to-Text]
                                │
                   Recognized Transcript Text
                                │
                ┌───────────────┴───────────────┐
                ▼                               ▼
       [Direct OS Macros]             [Universal LLM Gateway]
      - Latency: <10ms               - Endpoint: localhost:8008
      - Mouse/Keyboard (pynput)      - Models: Claude 3.5 Haiku/Sonnet
      - Window/Apps (Xlib, xdg)      - 25+ Automated Function Schemas
      - Hardware (pactl, ffmpeg)     - Autonomous Tool Dispatch
                │                               │
                └───────────────┬───────────────┘
                                ▼
                       Spoken Audio Output
               [Edge-TTS Neural Voice + paplay]
                                +
                     Desktop Toast Notifier
                         [notify-send]
```
