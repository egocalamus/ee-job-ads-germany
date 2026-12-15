"""
collect_jobs.py  -  run this ONCE on your own computer to download the job ads.

Source: the public job search of the Bundesagentur für Arbeit (https://www.arbeitsagentur.de/jobsuche/).
The website itself uses this interface. It is documented by the bundesAPI project:
https://github.com/bundesAPI/jobsuche-api  (the client id "jobboerse-jobsuche" is public).

What it does:
  1. Searches job ads for electrical / electronics / embedded keywords (all of Germany).
  2. Downloads the full text of each ad (for the skills analysis).
  3. Saves the raw answers to data/raw_search.jsonl and data/raw_details.jsonl

How to run (in the FINAL_TASK_6 folder):
    python collect_jobs.py
It takes about 15-30 minutes. It waits a little between requests so the server is not overloaded.
"""
import base64
import json
import os
import time

import requests

BASE = 'https://rest.arbeitsagentur.de/jobboerse/jobsuche-service'
HEADERS = {'X-API-Key': 'jobboerse-jobsuche', 'User-Agent': 'Mozilla/5.0 (ReDI student project)'}

# the interface changed over time, so I try the newest version first
SEARCH_URLS = [f'{BASE}/pc/v6/jobs', f'{BASE}/pc/v4/app/jobs', f'{BASE}/pc/v4/jobs']
DETAIL_URLS = [f'{BASE}/pc/v4/jobdetails/{{}}', f'{BASE}/pc/v3/jobdetails/{{}}']

KEYWORDS = [
    'Elektroingenieur', 'Ingenieur Elektrotechnik', 'Elektrotechnik', 'Electrical Engineer',
    'Elektronikentwickler', 'Elektronik', 'Hardwareentwickler', 'Hardware Engineer', 'Electronics Engineer',
    'Embedded', 'Embedded Software', 'Embedded Systems', 'Firmware',
    'Leistungselektronik', 'Hochfrequenztechnik', 'FPGA', 'Schaltungsentwicklung',
    'Automatisierungstechnik', 'Regelungstechnik', 'Messtechnik', 'Energietechnik',
    'Werkstudent Elektrotechnik', 'Werkstudent Embedded', 'Werkstudent Hardware', 'Werkstudent Elektronik',
]
MAX_PAGES = 10        # 10 pages x 100 ads per keyword
PAUSE = 0.3           # seconds between requests

os.makedirs('data', exist_ok=True)


def find_search_url():
    for url in SEARCH_URLS:
        r = requests.get(url, headers=HEADERS, params={'was': 'Elektroingenieur', 'size': 5, 'page': 1}, timeout=30)
        print(f'test {url} -> {r.status_code}')
        if r.status_code == 200:
            with open('data/raw_example.json', 'w', encoding='utf-8') as f:
                json.dump(r.json(), f, ensure_ascii=False, indent=2)
            return url
    return None


def ad_list(answer):
    # the list of ads has a different name in different versions
    for key in ['ergebnisliste', 'stellenangebote', 'jobs', 'ergebnisse', 'results']:
        if isinstance(answer.get(key), list):
            return answer[key]
    return []


def ref_number(ad):
    return ad.get('refnr') or ad.get('referenznummer') or ad.get('hashId')


search_url = find_search_url()
if search_url is None:
    raise SystemExit('No search address works. Please send the lines above to Claude.')
print('using', search_url, '\n')

# ---------- 1) search
refs = {}
with open('data/raw_search.jsonl', 'w', encoding='utf-8') as out:
    for keyword in KEYWORDS:
        for page in range(1, MAX_PAGES + 1):
            params = {'was': keyword, 'page': page, 'size': 100, 'angebotsart': 1}
            try:
                r = requests.get(search_url, headers=HEADERS, params=params, timeout=30)
                r.raise_for_status()
            except requests.RequestException as e:
                print('  error:', e)
                break
            ads = ad_list(r.json())
            for ad in ads:
                ad['_search_keyword'] = keyword
                out.write(json.dumps(ad, ensure_ascii=False) + '\n')
                if ref_number(ad):
                    refs[ref_number(ad)] = True
            print(f'{keyword:35s} page {page}: {len(ads)} ads')
            if len(ads) < 100:
                break
            time.sleep(PAUSE)

print(f'\n{len(refs)} different ads found\n')

# ---------- 2) details (full text)
ok = 0
with open('data/raw_details.jsonl', 'w', encoding='utf-8') as out:
    for i, refnr in enumerate(refs, 1):
        encoded = base64.b64encode(refnr.encode()).decode()
        for url in DETAIL_URLS:
            try:
                r = requests.get(url.format(encoded), headers=HEADERS, timeout=30)
            except requests.RequestException:
                continue
            if r.status_code == 200:
                d = r.json()
                d['_refnr'] = refnr
                out.write(json.dumps(d, ensure_ascii=False) + '\n')
                ok += 1
                break
        if i % 100 == 0:
            print(f'details: {i} / {len(refs)}  (ok: {ok})')
            out.flush()
        time.sleep(PAUSE)

print(f'\ndone! {ok} of {len(refs)} details downloaded.')
print('files in data/: raw_search.jsonl, raw_details.jsonl, raw_example.json')
