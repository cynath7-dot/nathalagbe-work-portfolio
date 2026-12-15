"""
Project #12: Full-Population Access Review Testing
Dr. Nath Alagbe Work Portfolio  |  www.nathalagbe.com

Purpose
    Tests every entitlement in a finance application against the HR roster and a segregation-of-duties ruleset, instead of a sample.

How to use
    python access_review_test.py <folder> [as_of YYYY-MM-DD]
    Inputs: entitlements.csv, hr_roster.csv, sod_rules.csv. Output: access_exceptions.csv.

Requirements: Python 3.9+ standard library only (no third-party packages).

Disclaimer: Fictional organization and synthetic data for illustration only. Not legal,
audit or regulatory advice. Does not describe any current or former employer or client.

Copyright (c) 2026 Nathaniel A. Alagbe (Dr. Nath Alagbe). All rights reserved. Internal,
non-commercial use and adaptation permitted with this notice intact. Redistribution or
resale requires written permission (nath@nathalagbe.com).
"""

import csv, sys, os
from datetime import date

DIR = sys.argv[1] if len(sys.argv) > 1 else '.'
AS_OF = date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else date(2026, 10, 31)
DORMANT_DAYS = 90
load = lambda n: list(csv.DictReader(open(os.path.join(DIR, n))))
ent = load('entitlements.csv'); hr = {h['user_id']: h for h in load('hr_roster.csv')}; sod = load('sod_rules.csv')

by_user = {}
for e in ent: by_user.setdefault(e['user_id'], []).append(e)
exc = []
def add(uid, rule, detail): exc.append({'user_id': uid, 'rule': rule, 'detail': detail})
for uid, rows in by_user.items():
    roles = {r['role'] for r in rows}
    h = hr.get(uid)
    if h is None:
        if rows[0]['account_type'] == 'generic': add(uid, 'E4 Generic or shared account', ', '.join(sorted(roles)))
        else: add(uid, 'E5 No HR match', 'account not found on HR roster')
    elif h['status'] == 'Terminated':
        add(uid, 'E1 Terminated user with active access', f"terminated {h['termination_date']}; roles: {', '.join(sorted(roles))}")
    for rule in sod:
        if rule['role_a'] in roles and rule['role_b'] in roles:
            add(uid, 'E2 Segregation of duties conflict', f"{rule['rule_id']}: {rule['role_a']} + {rule['role_b']}")
    for r in rows:
        if r['privileged'] == 'Y' and not r['approval_ticket']:
            add(uid, 'E3 Privileged role without approval', r['role'])
        last = date.fromisoformat(r['last_login'])
        if (AS_OF - last).days > DORMANT_DAYS and (h is None or h['status'] == 'Active'):
            add(uid, 'E6 Dormant access', f"{r['role']} unused for {(AS_OF - last).days} days")
with open(os.path.join(DIR, 'access_exceptions.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['user_id', 'rule', 'detail']); w.writeheader(); w.writerows(exc)
from collections import Counter
c = Counter(x['rule'] for x in exc)
print(f"Entitlements tested: {len(ent)} for {len(by_user)} accounts (100% of population)")
for k in sorted(c): print(f"  {k}: {c[k]}")
