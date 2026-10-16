---
name: youtube-agent
description: Direct YouTube Agent Skill connecting Claude / Antigravity with your YouTube channel. Automates daily analytics monitoring, scheduled queue inspection, challenge tracker sync, and competitor virality trend analysis. Trigger with /youtube-agent or when asking to monitor YouTube metrics or analyze viral shorts.
---

# 📺 YouTube Agent & Channel Analytics Skill

Connects Claude / Antigravity with your connected YouTube channel (**Tiny Explorers TV**, ID: `UCXHyL8NMGvStIrhxvXyWfFw`) to automate daily performance auditing, virality research, and publishing queue management.

---

## ⚡ Quick Execution Commands

### 1. Daily Channel & Shorts Audit
Inspect live subscribers, total views, published vs. scheduled Shorts, and automatically sync `challenge_state.json`:
```bash
python3 -m ai_shorts_factory.main youtube-monitor
```

### 2. Niche Virality & Hook Analyzer
Analyze the highest-performing Shorts in your niche to extract viral title hooks, engagement ratios, and keyword tags:
```bash
python3 -m ai_shorts_factory.main youtube-virality --niche kids_animals --count 5
```
Or for animated stories:
```bash
python3 -m ai_shorts_factory.main youtube-virality --niche kids_stories --count 5
```

### 3. Generate & Schedule 15-Video Daily Wave
```bash
python3 -m ai_shorts_factory.batch_runner --count 15 --niche daily_15_pack
```

---

## 🛠️ Python API Usage

You can also invoke the `YouTubeAgent` programmatically:
```python
from ai_shorts_factory.engine.youtube_monitor import YouTubeAgent

agent = YouTubeAgent()

# 1. Fetch channel stats
channel = agent.get_channel_overview()
print(f"Subscribers: {channel['subscribers']:,} | Views: {channel['views']:,}")

# 2. Inspect tracked shorts status & live views
shorts = agent.get_tracked_shorts_status()
for s in shorts:
    print(f"{s['title'][:40]} -> Views: {s['views']} | Privacy: {s['privacy']}")

# 3. Synchronize challenge metrics automatically
agent.sync_challenge_tracker()

# 4. Scrape competitor virality
viral_shorts = agent.analyze_virality(niche="kids_dinos", max_results=5)
```

---

## 📋 Guidelines for the Agent
1. When asked to "monitor YouTube" or "check daily stats", run `python3 -m ai_shorts_factory.main youtube-monitor` to retrieve fresh live metrics.
2. Present a clean markdown table showing:
   - Live Subscriber Count
   - Total Channel Views
   - Scheduled vs. Public Shorts
   - Top-performing Shorts by views & likes
3. If new views or subscribers are detected, celebrate the milestone and update `challenge_state.json`!
