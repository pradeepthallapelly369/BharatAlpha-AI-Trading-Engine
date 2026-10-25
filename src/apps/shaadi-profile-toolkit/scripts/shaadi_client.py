#!/usr/bin/env python3
"""
Shaadi.com Profile Client & Automation Utility
Provides programmatic fetching, auditing, and updating of profile details.
"""

import os
import sys
import json
import urllib.request
import urllib.parse
import argparse

DEFAULT_MEMBER_ID = os.getenv("SHAADI_MEMBER_ID", "MSHj5543545")
DEFAULT_ACCESS_TOKEN = os.getenv("SHAADI_ACCESS_TOKEN", "B05321922CB69E43B512759339BC70571792940750|MSHj5543545|")
DEFAULT_APP_KEY = os.getenv("SHAADI_APP_KEY", "69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564")


class ShaadiClient:
    def __init__(self, member_id=DEFAULT_MEMBER_ID, access_token=DEFAULT_ACCESS_TOKEN, app_key=DEFAULT_APP_KEY):
        self.member_id = member_id
        self.access_token = access_token
        self.app_key = app_key

    def _headers(self):
        return {
            "X-App-Key": self.app_key,
            "X-Platform": "web",
            "X-Access-Token": self.access_token,
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"
        }

    def fetch_profile(self, fieldsets=None):
        if fieldsets is None:
            fieldsets = ["trait", "family", "location", "profession", "interests_and_more", "origin", "basic", "doctrine", "education", "appearance", "astro"]
        options = urllib.parse.quote(json.dumps({"profile": {"fieldset": fieldsets}}))
        url = f"https://user-api.shaadi.com/user/v1/profiles/{self.member_id}?options={options}"
        req = urllib.request.Request(url, headers=self._headers())
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read().decode())

    def update_profile(self, data_dict):
        url = f"https://user-api.shaadi.com/user/v1/profiles/{self.member_id}"
        body = json.dumps({"data": data_dict}).encode("utf-8")
        req = urllib.request.Request(url, data=body, headers=self._headers(), method="PUT")
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read().decode())

    def update_astro(self, astro_details):
        url = f"https://ww4.shaadi.com/api/astro/{self.member_id}"
        body = json.dumps({"data": {"details": astro_details}}).encode("utf-8")
        req = urllib.request.Request(url, data=body, headers=self._headers(), method="PUT")
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read().decode())

    def audit(self):
        print(f"Auditing profile for {self.member_id}...")
        res = self.fetch_profile()
        p = res.get("data", [{}])[0]
        
        checks = []
        # Check city
        city = p.get("location", {}).get("city", "")
        if city.lower() == "other":
            checks.append(("WARNING", "City is set to 'Other' - hurts near-me searches."))
        else:
            checks.append(("PASS", f"City is set to '{city}'."))

        # Check family
        fam_about = p.get("family", {}).get("about", "")
        if not fam_about or fam_about == "null":
            checks.append(("FAIL", "Family About section is empty."))
        else:
            checks.append(("PASS", "Family About section is populated."))

        # Check bio
        bio = p.get("trait", {}).get("about_me", "")
        if len(bio) < 200:
            checks.append(("WARNING", "About Me is too short."))
        else:
            checks.append(("PASS", f"About Me is healthy ({len(bio)} chars)."))

        # Check hobbies
        hobbies = p.get("interests_and_more", {}).get("hobbies", [])
        if not hobbies:
            checks.append(("WARNING", "No hobbies selected."))
        else:
            checks.append(("PASS", f"Hobbies populated: {len(hobbies)} selected."))

        print("\n=== AUDIT REPORT ===")
        for status, msg in checks:
            print(f"[{status}] {msg}")


def main():
    parser = argparse.ArgumentParser(description="Shaadi Profile Management Client")
    subparsers = parser.add_subparsers(dest="command")
    subparsers.add_parser("audit", help="Run diagnostic audit on current profile")
    subparsers.add_parser("fetch", help="Fetch and print live profile JSON")

    args = parser.parse_args()
    client = ShaadiClient()

    if args.command == "audit":
        client.audit()
    elif args.command == "fetch":
        data = client.fetch_profile()
        print(json.dumps(data, indent=2))
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
