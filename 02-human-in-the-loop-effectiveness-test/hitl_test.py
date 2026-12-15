"""
Project #02: Human-in-the-Loop Effectiveness Test
Dr. Nath Alagbe Work Portfolio  |  www.nathalagbe.com

Purpose
    Measures whether human reviewers of AI-drafted claim summaries actually review them.

How to use
    python hitl_test.py review_log.csv hitl_results.csv
    Outputs one row per reviewer with median review time, override rate,
    rubber-stamp rate and seeded-error catch rate, and flags ineffective oversight.

Requirements: Python 3.9+ standard library only (no third-party packages).

Disclaimer: Fictional organization and synthetic data for illustration only. Not legal,
audit or regulatory advice. Does not describe any current or former employer or client.

Copyright (c) 2026 Nathaniel A. Alagbe (Dr. Nath Alagbe). All rights reserved. Internal,
non-commercial use and adaptation permitted with this notice intact. Redistribution or
resale requires written permission (nath@nathalagbe.com).
"""

import csv, statistics, sys, os
from collections import defaultdict

LOG = sys.argv[1] if len(sys.argv) > 1 else 'review_log.csv'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'hitl_results.csv'
WORDS_PER_SECOND = 4.0     # ~240 words per minute skim speed; assumption, adjust to your context
MIN_SECONDS = 10           # floor for very short outputs

def rubber_stamp(row):
    """Approved without edits faster than a person could skim the output."""
    need = max(MIN_SECONDS, int(row['output_words']) / WORDS_PER_SECOND * 0.5)
    return row['decision'] == 'approved' and int(row['edit_chars']) == 0 and float(row['seconds_to_decision']) < need

rows = list(csv.DictReader(open(LOG)))
by = defaultdict(list)
for r in rows: by[r['reviewer_id']].append(r)

out = []
for rid in sorted(by):
    rs = by[rid]
    secs = [float(r['seconds_to_decision']) for r in rs]
    seeded = [r for r in rs if r['seeded_error'] == '1']
    caught = [r for r in seeded if r['decision'] in ('edited', 'rejected')]
    out.append({
        'reviewer_id': rid, 'reviews': len(rs),
        'median_seconds': round(statistics.median(secs), 1),
        'approve_rate': round(sum(r['decision'] == 'approved' for r in rs) / len(rs), 3),
        'override_rate': round(sum(r['decision'] in ('edited', 'rejected') for r in rs) / len(rs), 3),
        'rubber_stamp_rate': round(sum(rubber_stamp(r) for r in rs) / len(rs), 3),
        'seeded_errors': len(seeded), 'seeded_caught': len(caught),
        'catch_rate': round(len(caught) / len(seeded), 3) if seeded else '',
        'flag': ''})
for o in out:
    if o['rubber_stamp_rate'] >= 0.30 or (o['catch_rate'] != '' and o['catch_rate'] < 0.60):
        o['flag'] = 'Oversight not effective'
with open(OUT, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)

total_seeded = sum(o['seeded_errors'] for o in out); total_caught = sum(o['seeded_caught'] for o in out)
print(f"Reviews: {len(rows)} | reviewers: {len(out)}")
print(f"Overall rubber-stamp rate: {sum(rubber_stamp(r) for r in rows)/len(rows):.1%}")
print(f"Seeded errors caught: {total_caught}/{total_seeded} ({total_caught/total_seeded:.1%})")
print("Reviewers flagged:", ', '.join(o['reviewer_id'] for o in out if o['flag']) or 'none')
