# Antigravity Voice Agent (Universal Edition)

A high-agency voice pair-programmer powered by **OpenRouter**, **OmniRoute**, or **local Ollama**.

Speak directly into your microphone to inspect code, run terminal commands, write files, and navigate your projects with natural neural voice audio spoken back to you.

---

## ⚡ Features

* **Multi-Backend AI Routing**:
  * **OpenRouter** (Default): Uses your active `OPENROUTER_API_KEY`. Free models like `minimax/minimax-m3.1-flash:free` (1M context), `cohere/north-mini-code:free`, or any flagship model.
  * **OmniRoute**: Connects to your local OmniRoute instance on port `20128`.
  * **Local Ollama**: 100% offline, zero API keys, using local models like `llama3.2:latest`, `qwen2.5:latest`, or `gemma4:12b`.
* **Zero-Cost Speech Recognition**: Uses Google Web Speech recognition without requiring any cloud project or API key.
* **Natural Human Speech (TTS)**: Microsoft Edge Neural Voices (`en-US-JennyNeural`, `en-US-GuyNeural`, etc.) with crystal-clear pronunciation.
* **Live Workspace Tools**:
  * `execute_command(command)`: Runs bash commands, tests, builds, and git.
  * `read_file(path)`: Inspects code files.
  * `write_file(path, content)`: Creates or updates code.
  * `list_directory(path)`: Explores folders.
  * `search_code(pattern)`: Fast grep search across the codebase.
  * `get_workspace_summary()`: Summarizes git status, active branch, and modified files.
  * `set_workspace(target)`: Switch active workspaces by voice (*"Switch to Claude"*, *"Switch to Shorts"*, etc.).

---

## 🚀 Quick Start

### 1. Run with OpenRouter (Default)

```bash
cd /home/upc/every_thing_claude
./antigravity-voice-agent/run_voice.sh
```
*(Your `OPENROUTER_API_KEY` is automatically loaded from `~/.omniroute/server.env`).*

### 2. Run with Push-to-Talk (Press Enter to speak)

```bash
./antigravity-voice-agent/run_voice.sh --ptt
```

### 3. Run with Local Ollama (100% Offline & Free)

```bash
./antigravity-voice-agent/run_voice.sh --backend ollama --model llama3.2:latest
```

### 4. Run with OmniRoute Gateway

```bash
./antigravity-voice-agent/run_voice.sh --backend omniroute
```

---

## 🗣️ Voice Commands You Can Say

* *"Antigravity, what files are in this project?"*
* *"Give me a summary of our git status and modified files."*
* *"Read `tools.py` and tell me what tools are available."*
* *"Run `git status` in the terminal."*
* *"Switch workspace to ai-shorts-automation."*
* *"Goodbye"* (exits the voice agent session)
