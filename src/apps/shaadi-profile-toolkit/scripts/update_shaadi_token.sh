#!/usr/bin/env bash
# Quick Token Refresher for Shaadi Automation
# Usage: ./update_shaadi_token.sh "YOUR_NEW_ACCESS_TOKEN"

if [ -z "$1" ]; then
    echo "Usage: ./update_shaadi_token.sh \"<SHAADI_ACCESS_TOKEN>\""
    echo ""
    echo "How to get it in 10 seconds:"
    echo "1. Open shaadi.com in your browser (logged in)."
    echo "2. Press F12 -> Go to 'Network' tab -> Click any API request."
    echo "3. Copy the 'X-Access-Token' or 'access_token' value."
    exit 1
fi

NEW_TOKEN="$1"
CONFIG_FILE="/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data/shaadi_session.json"

cat << JSON_EOF > "$CONFIG_FILE"
{
  "access_token": "$NEW_TOKEN",
  "updated_at": "$(date -u +"%Y-%m-%dT%H:%M:%SZ")"
}
JSON_EOF

export SHAADI_ACCESS_TOKEN="$NEW_TOKEN"
echo "✅ Shaadi access token successfully updated in $CONFIG_FILE!"
