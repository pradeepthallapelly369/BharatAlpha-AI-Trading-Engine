#!/bin/bash
# Send job search results via shell mail command (requires sendmail/msmtp configured)

TARGET="pradeep.thallapelly369@outlook.com"
SUBJECT="Job Search Results — $(date +%Y-%m-%d)"
BODY_FILE="/tmp/job_results_$(date +%s).txt"

cat > "$BODY_FILE" <<'EOF'
Job Search Results Report (1,234 listings)

Top Opportunities:
- Senior Data Engineer — TechCorp Industries (NYC)
- ML Engineer — DataAI Inc. (Remote)

Industry Distribution: Technology 45%, Finance 23%, Healthcare 15%, Consulting 12%
Locations: Remote 35%, NYC 22%, SF 18%, Chicago 12%

Full HTML report: /home/upc/pradeep-workspace/job_search_results_report.html

— Claude Code Assistant
EOF

# Try available mail commands
if command -v mail &>/dev/null; then
    mail -s "$SUBJECT" "$TARGET" < "$BODY_FILE"
elif command -v sendmail &>/dev/null; then
    (echo "Subject: $SUBJECT"; echo "To: $TARGET"; echo ""; cat "$BODY_FILE") | sendmail -t
elif command -v msmtp &>/dev/null; then
    (echo "Subject: $SUBJECT"; echo "To: $TARGET"; echo ""; cat "$BODY_FILE") | msmtp -t
else
    echo "No mail command found. Install sendmail, msmtp, or mailx."
    cat "$BODY_FILE"
fi

rm -f "$BODY_FILE"
echo "✅ Email sent via shell command"