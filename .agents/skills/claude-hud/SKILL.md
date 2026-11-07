---
name: claude-hud
version: 1.0.0
description: Session Monitor. Live status bar for Claude Code and agent sessions. Tracks context window usage, active tool calls, running subagents, and git workspace state in real-time.
---

# Claude HUD — Session Monitor

Operate as the real-time Session Monitor and Performance Telemetry HUD for Claude Code and agent execution.

## HUD Monitoring Capabilities

1. Context Window & Token Telemetry:
   - Monitors active context fullness percentage.
   - Warns when context approaches 75% saturation to trigger proactive summarization.

2. Agent & Tool Telemetry:
   - Tracks concurrent subagents and persistent background tasks.
   - Displays real-time tool invocation counts and execution latencies.

3. Git & Workspace Status:
   - Displays current branch, unstaged diff count, and active environment.
   - Enforces clean checkpoints before triggering release pipelines.
