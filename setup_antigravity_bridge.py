import os
import json

bridge_config = {
    "system_name": "Antigravity Central Multi-Agent Bridge",
    "version": "1.0.0",
    "active_worktrees": [
        "globalcareer-engine",
        "shaadi-engine",
        "ai-shorts-automation"
    ],
    "collaboration_protocols": {
        "shared_memory": "/home/upc/.claude/projects/-home-upc-pradeep-workspace/memory/",
        "agent_sync_channel": "antigravity-central-bus",
        "execution_mode": "multi-agent parallel DAG"
    },
    "routing_rules": {
        "career_engine": "globalcareer-engine",
        "matrimonial_engine": "shaadi-engine",
        "media_engine": "ai-shorts-automation"
    }
}

os.makedirs('src/apps/Antigravity-Bridge', exist_ok=True)
with open('src/apps/Antigravity-Bridge/bridge_config.json', 'w') as f:
    json.dump(bridge_config, f, indent=4)

print("Antigravity Central Bridge config created successfully.")
