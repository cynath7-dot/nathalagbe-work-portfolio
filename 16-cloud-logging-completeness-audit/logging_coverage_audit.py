"""
Project #16: Cloud Logging Completeness Audit
Dr. Nath Alagbe Work Portfolio  |  www.nathalagbe.com

Purpose
    Tests whether audit logging covers every account and every region with activity, with adequate retention, integrity validation and timely delivery.

How to use
    python logging_coverage_audit.py <folder>
    Inputs: cloud_accounts.csv, trail_config.csv, region_activity.csv.
    Outputs: logging_coverage_matrix.csv and logging_issues.csv.

Requirements: Python 3.9+ standard library only (no third-party packages).

Disclaimer: Fictional organization and synthetic data for illustration only. Not legal,
audit or regulatory advice. Does not describe any current or former employer or client.

Copyright (c) 2026 Nathaniel A. Alagbe (Dr. Nath Alagbe). All rights reserved. Internal,
non-commercial use and adaptation permitted with this notice intact. Redistribution or
resale requires written permission (nath@nathalagbe.com).
"""

import csv, sys, os
from datetime import datetime

DIR = sys.argv[1] if len(sys.argv) > 1 else '.'
AS_OF = datetime(2026, 10, 31, 12, 0)
RETENTION_POLICY_DAYS = 365
STALE_HOURS = 24
load = lambda n: list(csv.DictReader(open(os.path.join(DIR, n))))
accounts = load('cloud_accounts.csv'); cfg = {c['account_id']: c for c in load('trail_config.csv')}
activity = load('region_activity.csv'); regions = sorted({a['region'] for a in activity})
issues, matrix = [], []
for a in accounts:
    c = cfg.get(a['account_id'])
    row = {'account_id': a['account_id'], 'environment': a['environment']}
    if c is None:
        issues.append((a['account_id'], '-', 'L1 Account not covered by organization trail')); covered = set()
    else:
        covered = set(regions) if c['multi_region'] == 'Y' else set(c['regions'].split(';'))
        if int(c['retention_days']) < RETENTION_POLICY_DAYS: issues.append((a['account_id'], '-', f"L2 Retention {c['retention_days']} days below {RETENTION_POLICY_DAYS}"))
        if c['log_file_validation'] != 'Y': issues.append((a['account_id'], '-', 'L3 Log integrity validation off'))
    for act in [x for x in activity if x['account_id'] == a['account_id']]:
        reg = act['region']; used = int(act['api_calls_30d']) > 0
        status = 'Covered' if reg in covered else ('NOT COVERED' if used else 'Unused')
        if reg in covered and used and act['last_log_delivery']:
            age = (AS_OF - datetime.fromisoformat(act['last_log_delivery'])).total_seconds() / 3600
            if age > STALE_HOURS: status = 'STALE'; issues.append((a['account_id'], reg, f'L5 Log delivery stale ({age:.0f} hours)'))
        if status == 'NOT COVERED': issues.append((a['account_id'], reg, f"L4 Activity in uncovered region ({act['api_calls_30d']} calls)"))
        row[reg] = status
    matrix.append(row)
with open(os.path.join(DIR, 'logging_coverage_matrix.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['account_id', 'environment'] + regions); w.writeheader(); w.writerows(matrix)
with open(os.path.join(DIR, 'logging_issues.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['account_id', 'region', 'issue']); w.writerows(issues)
from collections import Counter
c = Counter(i[2].split(' ')[0] for i in issues)
print(f"Accounts tested: {len(accounts)}; account-region pairs: {len(activity)}")
for k in sorted(c): print(f"  {k}: {c[k]}")
