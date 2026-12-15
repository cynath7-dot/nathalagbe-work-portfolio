"""
Project #19: SaaS OAuth Integration Oversight
Dr. Nath Alagbe Work Portfolio  |  www.nathalagbe.com

Purpose
    Reviews every OAuth grant to third-party apps for stale tokens, risky scopes, missing ownership and gaps against the vendor inventory.

How to use
    python oauth_grant_review.py <folder>
    Input: oauth_grants.csv (export from your identity provider or SaaS admin console).
    Output: oauth_issues.csv. Edit HIGH_RISK_SCOPES to match your platform's scope names.

Requirements: Python 3.9+ standard library only (no third-party packages).

Disclaimer: Fictional organization and synthetic data for illustration only. Not legal,
audit or regulatory advice. Does not describe any current or former employer or client.

Copyright (c) 2026 Nathaniel A. Alagbe (Dr. Nath Alagbe). All rights reserved. Internal,
non-commercial use and adaptation permitted with this notice intact. Redistribution or
resale requires written permission (nath@nathalagbe.com).
"""

import csv, sys, os
from datetime import date
from collections import Counter

DIR = sys.argv[1] if len(sys.argv) > 1 else '.'
AS_OF = date(2026, 10, 31)
STALE_DAYS = 90
HIGH_RISK_SCOPES = {'mail.read_all', 'mail.send', 'files.read_all', 'files.write_all', 'crm.full', 'directory.read_all', 'offline_access'}
grants = list(csv.DictReader(open(os.path.join(DIR, 'oauth_grants.csv'))))
out = []
for g in grants:
    scopes = set(g['scopes'].split(';'))
    hi = sorted(scopes & HIGH_RISK_SCOPES)
    unused = (AS_OF - date.fromisoformat(g['last_used'])).days
    issues = []
    if unused > STALE_DAYS: issues.append(f'O1 Stale grant ({unused} days unused)')
    if hi and g['publisher_verified'] != 'Y': issues.append('O2 Unverified publisher with high-risk scopes')
    if hi and g['consent_type'] == 'user': issues.append('O3 User-consented high-risk scopes')
    if not g['business_owner']: issues.append('O4 No business owner')
    if 'offline_access' in scopes and unused > STALE_DAYS: issues.append('O5 Long-lived refresh token on unused app')
    if hi and g['in_vendor_inventory'] != 'Y': issues.append('O6 High-risk app not in vendor inventory')
    for i in issues: out.append({'grant_id': g['grant_id'], 'app_name': g['app_name'], 'high_risk_scopes': ';'.join(hi), 'issue': i})
with open(os.path.join(DIR, 'oauth_issues.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['grant_id', 'app_name', 'high_risk_scopes', 'issue']); w.writeheader(); w.writerows(out)
c = Counter(o['issue'].split(' ')[0] for o in out)
print(f"OAuth grants tested: {len(grants)}")
print(f"Grants with at least one issue: {len({o['grant_id'] for o in out})}")
for k in sorted(c): print(f"  {k}: {c[k]}")
