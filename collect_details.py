"""
collect_details.py  -  step 2: download the full text only for ENGINEERING ads.

collect_jobs.py found about 9,300 ads, but many are for electricians or technicians.
For my question I only need engineer / developer / working student ads (about 3,500).
This script downloads their full text, Hamburg first. Ads that are already in
data/raw_details.jsonl are skipped, so you can stop (Ctrl+C) and start again any time.

Run in the FINAL_TASK_6 folder:
    python collect_details.py
"""
import base64
import json
import time

import requests

BASE = 'https://rest.arbeitsagentur.de/jobboerse/jobsuche-service'
HEADERS = {'X-API-Key': 'jobboerse-jobsuche', 'User-Agent': 'Mozilla/5.0 (ReDI student project)'}
PAUSE = 0.2

ENGINEER_WORDS = ['Ingenieur', 'ntwickler', 'Embedded', 'Informatiker', 'Physiker', 'Konstrukteur']
STUDENT_WORDS = ['werkstudent', 'working student', 'praktik', 'abschlussarbeit', 'thesis']

# ---------- which ads do we need?
ads = {}
for line in open('data/raw_search.jsonl', encoding='utf-8'):
    ad = json.loads(line)
    job = ad.get('hauptberuf') or ''
    title = (ad.get('stellenangebotsTitel') or '').lower()
    if any(w in job for w in ENGINEER_WORDS) or any(w in title for w in STUDENT_WORDS):
        places = ad.get('stellenlokationen') or [{}]
        city = (places[0].get('adresse') or {}).get('ort') or ''
        ads[ad['referenznummer']] = 'Hamburg' in city

done = set()
try:
    for line in open('data/raw_details.jsonl', encoding='utf-8'):
        done.add(json.loads(line).get('_refnr'))
except FileNotFoundError:
    pass

todo = [ref for ref in sorted(ads, key=lambda r: not ads[r]) if ref not in done]   # Hamburg first
print(f'{len(ads)} engineering ads, {len(ads) - len(todo)} already downloaded, {len(todo)} to go')

# ---------- download
ok, errors = 0, 0
with open('data/raw_details.jsonl', 'a', encoding='utf-8') as out:
    for i, refnr in enumerate(todo, 1):
        encoded = base64.b64encode(refnr.encode()).decode()
        try:
            r = requests.get(f'{BASE}/pc/v4/jobdetails/{encoded}', headers=HEADERS, timeout=30)
            if r.status_code == 200:
                d = r.json()
                d['_refnr'] = refnr
                out.write(json.dumps(d, ensure_ascii=False) + '\n')
                ok += 1
            elif r.status_code == 429:          # too many requests -> wait
                print('server says "too many requests", waiting 60 s ...')
                time.sleep(60)
            else:
                errors += 1
        except requests.RequestException:
            errors += 1
        if i % 100 == 0:
            out.flush()
            print(f'{i} / {len(todo)}   ok: {ok}   errors: {errors}')
        time.sleep(PAUSE)

print(f'\ndone! {ok} new details downloaded ({errors} errors).')
