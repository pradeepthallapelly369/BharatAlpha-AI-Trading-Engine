# Outlook App Password Generation Guide

To send live emails and receive CC copies directly from your Outlook account (`pradeep.thallapelly369@outlook.com`) via automated scripts, Microsoft requires an **App Password** (especially if Two-Step Verification / MFA is enabled on your Microsoft account).

Follow these steps to generate your App Password:

### Step 1: Access Security Settings
1. Go to your Microsoft account security dashboard: [https://mysignins.microsoft.com/security-info](https://mysignins.microsoft.com/security-info) or [https://account.microsoft.com/security](https://account.microsoft.com/security).
2. Log in with `pradeep.thallapelly369@outlook.com`.

### Step 2: Create an App Password
1. Under **Security info**, click **Add sign-in method** (or look for **Advanced security options** / **App passwords**).
2. *Note:* If you do not see "App passwords", it means Two-Step Verification is currently turned **off**. You will need to turn **Two-Step Verification ON** first, which will then reveal the **App passwords** section.
3. Click **Create a new app password**.
4. Copy the generated 16-character password (e.g., `abcd efgh ijkl mnop`).

---

### Step 3: Run Live Dispatch
Once you have your App Password, you can set it in your environment and run the live dispatcher:

```bash
export OUTLOOK_SMTP_PASSWORD="your-16-character-app-password"
python3 GlobalCareer-AI-Engine/dispatch_live_smtp.py
```

This will securely connect to `smtp-mail.outlook.com:587`, dispatch all 100 personalized emails to your targets, and instantly land a CC copy in your Outlook inbox for every single message.
