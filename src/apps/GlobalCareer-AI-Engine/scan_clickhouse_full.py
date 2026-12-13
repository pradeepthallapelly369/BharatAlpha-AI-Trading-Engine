#!/usr/bin/env python3
import imaplib, email, os
from email.header import decode_header
ENV_PATH="GlobalCareer-AI-Engine/.env"; env={}
if os.path.exists(ENV_PATH):
    for line in open(ENV_PATH,encoding="utf-8"):
        line=line.strip()
        if line and not line.startswith("#") and "=" in line:
            k,v=line.split("=",1); env[k.strip()]=v.strip().strip('"').strip("'")
u=env.get("GMAIL_SMTP_USER","depradeep64@gmail.com"); p=env.get("GMAIL_SMTP_PASSWORD","")
mail=imaplib.IMAP4_SSL(env.get("IMAP_HOST","imap.gmail.com")); mail.login(u,p); mail.select("inbox")
status,data=mail.search(None,'FROM "clickhouse.com"')
ids=data[0].split() if data and data[0] else []
print(f"clickhouse hits: {len(ids)} ids={ids[-5:]}")
for eid in reversed(ids):
    res,md=mail.fetch(eid,"(RFC822)")
    if res!="OK": continue
    for part in md:
        if not isinstance(part,tuple): continue
        msg=email.message_from_bytes(part[1])
        subj=msg.get("Subject","")
        try:
            d=decode_header(subj); subj="".join((x.decode(enc or "utf-8",errors="ignore") if isinstance(x,bytes) else x) for x,enc in d)
        except Exception: pass
        print("="*70); print("ID",eid.decode()); print("From:",msg.get("From")); print("Date:",msg.get("Date")); print("Subject:",subj)
        body=""
        if msg.is_multipart():
            for w in msg.walk():
                if w.get_content_type()=="text/plain":
                    pl=w.get_payload(decode=True)
                    if pl: body+=pl.decode(errors="ignore")
        else:
            pl=msg.get_payload(decode=True)
            if pl: body=pl.decode(errors="ignore")
        print(body[:6000] if body.strip() else "(no text body)")
mail.logout()
