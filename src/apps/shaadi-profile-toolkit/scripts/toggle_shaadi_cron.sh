#!/usr/bin/env bash
# Quick toggle script to pause or resume automated Shaadi background sends in crontab.

ACTION="$1"

if [ "$ACTION" == "resume" ] || [ "$ACTION" == "start" ]; then
    crontab -l | sed '
        s|^# 0 0 \* \* \* /usr/bin/python3 .*shaadi_daily_smart_outreach.py.*|0 0 * * * /usr/bin/python3 /home/upc/every_thing_claude/shaadi_daily_smart_outreach.py --limit 40 >> /home/upc/every_thing_claude/logs/shaadi_daily_engine.log 2>\&1|;
        s|^# 30 7 \* \* \* /usr/bin/python3 .*shaadi_daily_smart_outreach.py.*|30 7 * * * /usr/bin/python3 /home/upc/every_thing_claude/shaadi_daily_smart_outreach.py --limit 40 >> /home/upc/every_thing_claude/logs/shaadi_daily_engine.log 2>\&1|;
        s|^# 30 11 \* \* \* /usr/bin/python3 .*shaadi_daily_smart_outreach.py.*|30 11 * * * /usr/bin/python3 /home/upc/every_thing_claude/shaadi_daily_smart_outreach.py --limit 40 >> /home/upc/every_thing_claude/logs/shaadi_daily_engine.log 2>\&1|;
        s|^# 30 15 \* \* \* /usr/bin/python3 .*shaadi_daily_smart_outreach.py.*|30 15 * * * /usr/bin/python3 /home/upc/every_thing_claude/shaadi_daily_smart_outreach.py --mode special_affluent --limit 40 >> /home/upc/every_thing_claude/logs/shaadi_daily_engine.log 2>\&1|
    ' | crontab -
    echo "✅ Automated Shaadi daily background sends have been RESUMED."
elif [ "$ACTION" == "pause" ] || [ "$ACTION" == "stop" ]; then
    crontab -l | sed '
        s|^0 0 \* \* \* /usr/bin/python3 .*shaadi_daily_smart_outreach.py.*|# 0 0 * * * /usr/bin/python3 /home/upc/every_thing_claude/shaadi_daily_smart_outreach.py --limit 40 >> /home/upc/every_thing_claude/logs/shaadi_daily_engine.log 2>\&1|;
        s|^30 7 \* \* \* /usr/bin/python3 .*shaadi_daily_smart_outreach.py.*|# 30 7 * * * /usr/bin/python3 /home/upc/every_thing_claude/shaadi_daily_smart_outreach.py --limit 40 >> /home/upc/every_thing_claude/logs/shaadi_daily_engine.log 2>\&1|;
        s|^30 11 \* \* \* /usr/bin/python3 .*shaadi_daily_smart_outreach.py.*|# 30 11 * * * /usr/bin/python3 /home/upc/every_thing_claude/shaadi_daily_smart_outreach.py --limit 40 >> /home/upc/every_thing_claude/logs/shaadi_daily_engine.log 2>\&1|;
        s|^30 15 \* \* \* /usr/bin/python3 .*shaadi_daily_smart_outreach.py.*|# 30 15 * * * /usr/bin/python3 /home/upc/every_thing_claude/shaadi_daily_smart_outreach.py --mode special_affluent --limit 40 >> /home/upc/every_thing_claude/logs/shaadi_daily_engine.log 2>\&1|
    ' | crontab -
    echo "⏸️ Automated Shaadi daily background sends have been PAUSED."
else
    echo "Usage: ./toggle_shaadi_cron.sh [pause|resume]"
    echo "Current Status:"
    crontab -l | grep "shaadi_daily_smart_outreach.py"
fi
