"""
Project #15: CSPM Exception Governance Audit
Dr. Nath Alagbe Work Portfolio  |  www.nathalagbe.com

Purpose
    Tests every suppressed or risk-accepted cloud security posture finding for expiry, duration, approval authority and justification.

How to use
    python cspm_exception_audit.py <folder> [as_of YYYY-MM-DD]
    Inputs: cspm_exceptions.csv, authorized_approvers.csv. Output: cspm_exception_issues.csv.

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
AS_OF = date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else date(2026, 10, 31)
MAX_DAYS = {'Critical': 30, 'High': 90, 'Medium': 180, 'Low': 365}
approvers = {a['approver']: a['max_severity'] for a in csv.DictReader(open(os.path.join(DIR, 'authorized_approvers.csv')))}
rank = {'Low': 1, 'Medium': 2, 'High': 3, 'Critical': 4}
rows = list(csv.DictReader(open(os.path.join(DIR, 'cspm_exceptions.csv'))))
out = []
for r in rows:
    issues = []
    sev = r['severity']
    if not r['expiry_date']: issues.append('X1 No expiry date')
    elif date.fromisoformat(r['expiry_date']) < AS_OF: issues.append('X2 Expired but still suppressed')
    else:
        dur = (date.fromisoformat(r['expiry_date']) - date.fromisoformat(r['approved_date'])).days
        if dur > MAX_DAYS[sev]: issues.append(f'X3 Duration {dur} days exceeds {MAX_DAYS[sev]}-day limit for {sev}')
    if r['approver'] == r['requested_by']: issues.append('X4 Self-approved')
    elif r['approver'] not in approvers: issues.append('X5 Approver not authorized')
    elif rank[sev] > rank[approvers[r['approver']]]: issues.append(f'X6 Approver authority too low for {sev}')
    if not r['justification'].strip(): issues.append('X7 No justification')
    for i in issues: out.append({'finding_id': r['finding_id'], 'severity': sev, 'rule': r['rule'], 'issue': i})
with open(os.path.join(DIR, 'cspm_exception_issues.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['finding_id', 'severity', 'rule', 'issue']); w.writeheader(); w.writerows(out)
c = Counter(o['issue'].split(' ')[0] for o in out)
print(f"Suppressed findings tested: {len(rows)}")
print(f"Findings with governance issues: {len({o['finding_id'] for o in out})}")
for k in sorted(c): print(f"  {k}: {c[k]}")
crit = {o['finding_id'] for o in out if o['severity'] == 'Critical'}
print(f"Critical findings with issues: {len(crit)}")
