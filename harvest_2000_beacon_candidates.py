#!/usr/bin/env python3
"""
Harvest and curate 2,000+ high-affinity candidate profiles for the Overnight Visitor Beacon Engine.
Applies:
- Kundali score >= 18.0 / 36 (or uncalculated)
- Strict Non-SC community filter
- Excludes Pradeep himself (MSHj5543545)
- Saves to src/apps/shaadi-profile-toolkit/data/shaadi_beacon_queue_2000.json
"""

import os
import sys
import json
import time
import re
import urllib.request
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLKIT_DIR = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit')
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
os.makedirs(DATA_DIR, exist_ok=True)

OUTPUT_FILE = os.path.join(DATA_DIR, 'shaadi_beacon_queue_2000.json')
SESSION_FILE = os.path.join(DATA_DIR, 'shaadi_session.json')

# Load session credentials
token = '5FD46A8A2E3355BD0F1E80459D5993AD1793169508|MSHj5543545|'
if os.path.exists(SESSION_FILE):
    try:
        with open(SESSION_FILE) as f:
            s = json.load(f)
            token = s.get('access_token', token)
    except Exception:
        pass

APP_KEY = '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564'
MEMBER_ID = 'MSHj5543545'

HEADERS = {
    'X-App-Key': APP_KEY,
    'X-Platform': 'web',
    'X-Access-Token': token,
    'Content-Type': 'application/json',
    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
}

def is_sc_community(caste_str, community_str):
    text = (str(caste_str or '') + ' ' + str(community_str or '')).lower().strip()
    if not text:
        return False
    if 'scheduled caste' in text or 'dalit' in text or 'scheduled tribe' in text or 'sc /' in text or '/ sc' in text:
        return True
    words = re.findall(r'[a-z]+', text)
    if 'sc' in words or 'st' in words:
        return True
    return False

def main():
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Starting candidate harvest for 2,000+ beacon queue...")
    candidates = {} # pid -> dict

    # 1. Harvest from local JSONs
    local_files = [
        os.path.join(DATA_DIR, 'candidates_180_elite_33_gunas.json'),
        os.path.join(DATA_DIR, 'candidates_above_31_gunas.json'),
        os.path.join(DATA_DIR, 'candidates_150_elite_33_gunas.json'),
        os.path.join(BASE_DIR, 'lakehouse/bronze/raw_shaadi_profiles.json')
    ]

    for lf in local_files:
        if os.path.exists(lf):
            try:
                with open(lf, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    items = data if isinstance(data, list) else list(data.values())
                    for item in items:
                        if isinstance(item, dict):
                            pid = item.get('profile_id') or item.get('pid') or item.get('memberlogin')
                            if pid and pid != MEMBER_ID and pid not in candidates:
                                caste = item.get('caste') or item.get('community') or ''
                                if is_sc_community(caste, ''):
                                    continue
                                score = 18.0
                                for sk in ['score', 'kundali_score', 'gunas', 'ashtakoot_score']:
                                    if item.get(sk) is not None:
                                        try:
                                            score = float(item[sk])
                                            break
                                        except:
                                            pass
                                if score >= 18.0:
                                    candidates[pid] = {
                                        'pid': pid,
                                        'name': item.get('name') or item.get('display_name') or pid,
                                        'age': item.get('age'),
                                        'city': item.get('city') or item.get('location_city') or 'Hyderabad',
                                        'state': item.get('state') or item.get('location_state') or 'Telangana',
                                        'caste': caste,
                                        'occupation': item.get('occupation') or 'Professional',
                                        'score': score,
                                        'photo_url': item.get('photo_url') or item.get('photo') or item.get('thumbnail') or ''
                                    }
            except Exception as e:
                print(f"Notice reading {lf}: {e}")

    print(f"[{datetime.now().strftime('%H:%M:%S')}] Loaded {len(candidates)} pre-qualified candidates from local repositories.")

    # 2. Also check historical visited beacons
    beacons_file = os.path.join(DATA_DIR, 'shaadi_visited_beacons.json')
    if os.path.exists(beacons_file):
        try:
            with open(beacons_file, 'r', encoding='utf-8') as f:
                b_data = json.load(f)
                for pid, b in b_data.items():
                    if pid and pid != MEMBER_ID and pid not in candidates:
                        caste = b.get('caste') or ''
                        if is_sc_community(caste, ''):
                            continue
                        score = float(b.get('score', 18.0))
                        if score >= 18.0:
                            candidates[pid] = {
                                'pid': pid,
                                'name': b.get('name', pid),
                                'age': b.get('age'),
                                'city': b.get('city', 'Hyderabad'),
                                'state': b.get('state', 'Telangana'),
                                'caste': caste,
                                'occupation': b.get('occupation', 'Professional'),
                                'score': score,
                                'photo_url': b.get('photo_url', '')
                            }
        except Exception:
            pass

    print(f"[{datetime.now().strftime('%H:%M:%S')}] Candidates with local + historical beacons: {len(candidates)}")

    # 3. Live Harvest across Feeds
    feeds = [
        ('broader_preferred', 15),
        ('preferred', 20),
        ('discovery_premium', 15),
        ('most_preferred', 15),
        ('vip_matches', 15),
        ('reverse', 15),
        ('near_me', 15),
        ('preferred_with_photo', 15),
        ('discovery_newly_joined', 15),
        ('recently-joined', 15),
        ('broader', 15)
    ]

    new_pids_to_resolve = []
    seen_pids = set(candidates.keys())

    for feed, max_pages in feeds:
        limit = 600 if feed == 'broader_preferred' else 100
        print(f"Scouting feed '{feed}' (up to {max_pages} pages, limit={limit})...")
        for page in range(1, max_pages + 1):
            url = f"https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type={feed}&page={page}&limit_per_page={limit}&result_options=%7B%22fieldset%22:[%22profileids%22]%7D"
            try:
                req = urllib.request.Request(url, headers=HEADERS)
                with urllib.request.urlopen(req, timeout=8) as resp:
                    data = json.loads(resp.read().decode())
                    pids = data.get('data', [])
                    if not pids:
                        break
                    for x in pids:
                        pid = x if isinstance(x, str) else (x.get('id') if isinstance(x, dict) else None)
                        if pid and pid != MEMBER_ID and pid not in seen_pids:
                            seen_pids.add(pid)
                            new_pids_to_resolve.append(pid)
            except Exception as e:
                break
            time.sleep(0.15)
        print(f"  Feed '{feed}' finished. New un-evaluated candidates found: {len(new_pids_to_resolve)}")
        if len(candidates) + len(new_pids_to_resolve) >= 2500:
            break

    print(f"[{datetime.now().strftime('%H:%M:%S')}] Total candidates discovered: {len(candidates)} known + {len(new_pids_to_resolve)} newly discovered.")

    # 4. Resolve newly discovered profiles in batches of 10
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Resolving profile info & astro scores for {len(new_pids_to_resolve)} new profiles...")
    resolved_count = 0
    batch_size = 10

    for i in range(0, len(new_pids_to_resolve), batch_size):
        batch = new_pids_to_resolve[i:i+batch_size]
        p_param = f"{MEMBER_ID}," + ','.join(batch)
        url = f"https://api.shaadi.com/v1/profiles?member={MEMBER_ID}&profiles={p_param}&decorator=astro_score_card"
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode()).get('data', {})
                for pid in batch:
                    if pid in data and pid != MEMBER_ID:
                        item = data[pid]
                        pinfo = item.get('profile_info', {})
                        astro = item.get('astro_score', {})
                        ashtakoot = astro.get('ashtakoot', {})
                        tot = ashtakoot.get('total_score', {}).get('received')
                        comm = pinfo.get('community') or ''
                        caste = pinfo.get('caste') or ''

                        if is_sc_community(caste, comm):
                            continue

                        score_val = 18.0
                        has_astro = False
                        if tot is not None:
                            try:
                                score_val = float(tot)
                                has_astro = True
                            except:
                                score_val = 18.0

                        if score_val >= 18.0 or not has_astro:
                            photos = item.get('photos', [])
                            photo_url = ''
                            if photos and isinstance(photos, list) and len(photos) > 0:
                                photo_url = photos[0].get('medium') or photos[0].get('small') or ''

                            candidates[pid] = {
                                'pid': pid,
                                'name': pinfo.get('name') or pinfo.get('display_name') or pid,
                                'age': pinfo.get('age'),
                                'city': pinfo.get('location_city') or 'Hyderabad',
                                'state': pinfo.get('location_state') or 'Telangana',
                                'caste': caste or comm,
                                'occupation': pinfo.get('occupation') or 'Professional',
                                'score': score_val,
                                'photo_url': photo_url
                            }
                            resolved_count += 1
        except Exception as e:
            pass
        time.sleep(0.2)
        if len(candidates) >= 2100:
            print(f"Reached {len(candidates)} candidates! Curation target fulfilled.")
            break

    candidate_list = list(candidates.values())
    # Sort candidates by compatibility tier and score
    candidate_list.sort(key=lambda x: x.get('score', 18.0), reverse=True)

    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(candidate_list, f, indent=2, ensure_ascii=False)

    print(f"==================================================================")
    print(f"CANDIDATE HARVEST COMPLETE!")
    print(f"Total curated candidates in queue: {len(candidate_list)}")
    print(f"Saved to: {OUTPUT_FILE}")
    print(f"Top Score: {candidate_list[0]['score']} | Median Score: {candidate_list[len(candidate_list)//2]['score']}")
    print(f"==================================================================")

if __name__ == '__main__':
    main()
