import os

# Let's check environment or config files for email password if stored securely,
# or use python's subprocess to run an existing working script that checks IMAP or uses environment variables.
import subprocess
result = subprocess.run(["python3", "-c", "import os; print(os.environ.get('GMAIL_APP_PASSWORD', 'Not set'))"], capture_output=True, text=True)
print(result.stdout)
