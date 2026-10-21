# Antigravity Live Voice Agent

A dedicated, real-time two-way voice coding assistant powered by **Gemini 3.8 Live** (`gemini-3.8-live`).

Talk to Antigravity directly through your microphone and hear responses spoken back through your speakers with **low-latency streaming**, **live transcription**, and **interruption support**.

---

## ⚡ Features

* **Full-Duplex Audio**: Direct 16kHz microphone stream input and 24kHz audio speaker output.
* **Instant Interruption**: If Antigravity is speaking and you start talking, playback stops immediately so you can steer the conversation seamlessly.
* **Live Workspace Tools**:
  * `execute_command(command)`: Runs shell commands, test suites, builds, or scripts.
  * `read_file(path, start_line, num_lines)`: Reads source code files.
  * `write_file(path, content)`: Creates or modifies code files directly.
  * `list_directory(path)`: Explores folders and files.
  * `search_code(pattern)`: Fast grep search across the project.
  * `get_workspace_summary()`: Summarizes git status, active branch, and modified files.
* **Live Transcriptions**: Terminal shows live text of both what you said and Antigravity's spoken response.
* **Zero C-Compilation Hassles**: Uses standard native Linux ALSA/PulseAudio audio utilities (`arecord` and `aplay`) out-of-the-box.

---

## 🚀 Quick Start

### 1. Launch

In your terminal, run:

```bash
./voice_agent/run_voice.sh
```

Or pass your API key directly:

```bash
./voice_agent/run_voice.sh --api-key "AIzaSy..."
```

*(You can get a free Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey). If not provided, the script will prompt you once and save it to `.env` for future runs).*

---

## 🎧 Best Practices

> [!TIP]
> **Use Headphones**: To prevent microphone feedback (where the mic picks up the voice from your laptop speakers and triggers self-interruption), wearing headphones or earphones is strongly recommended.

---

## 🗣️ Voice Commands to Try

* **Inspect & Explore:**
  * *"Antigravity, what files are in this directory?"*
  * *"Give me a summary of our git status and modified files."*
  * *"Read the top of `calendar.csv` and tell me what's inside."*
* **Execute & Test:**
  * *"Run `python3 -m pytest` and tell me if everything passes."*
  * *"Run `git status`."*
  * *"Run our daily script in `free_tier_lab`."*
* **Code & Debug:**
  * *"Search the codebase for `upload_pending_batches`."*
  * *"Check `voice_agent/tools.py` and explain what tools we have."*
  * *"Create a new test file in `tests/test_demo.py` with a simple passing test."*

---

## 🎙️ Customizing Voices

Gemini Live offers several prebuilt voice personas:
- **Aoede** (default, clear and natural)
- **Puck** (energetic, friendly)
- **Charon** (deep, authoritative)
- **Fenrir** (warm, relaxed)
- **Kore** (calm, precise)

To switch voices:

```bash
./voice_agent/run_voice.sh --voice Puck
```
