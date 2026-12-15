"""
Project #24: Synthetic Identity Detection Rules
Dr. Nath Alagbe Work Portfolio  |  www.nathalagbe.com

Purpose
    Scores loan applications against nine synthetic-identity rules, recommends an action and analyzes precision, recall and false positives across thresholds.

How to use
    python synthetic_id_scoring.py <folder>
    Inputs: applications.csv, synthetic_id_rules.json.
    Outputs: scored_applications.csv and threshold_analysis.csv.
    All data is synthetic; no real identities or SSNs are used.

Requirements: Python 3.9+ standard library only (no third-party packages).

Disclaimer: Fictional organization and synthetic data for illustration only. Not legal,
audit or regulatory advice. Does not describe any current or former employer or client.

Copyright (c) 2026 Nathaniel A. Alagbe (Dr. Nath Alagbe). All rights reserved. Internal,
non-commercial use and adaptation permitted with this notice intact. Redistribution or
resale requires written permission (nath@nathalagbe.com).
"""

import csv, json, sys, os
from collections import Counter

DIR = sys.argv[1] if len(sys.argv) > 1 else '.'
rules = json.load(open(os.path.join(DIR, 'synthetic_id_rules.json')))
apps = list(csv.DictReader(open(os.path.join(DIR, 'applications.csv'))))

def fire(rule, a):
    f = rule['field']; v = a[f]
    if rule['op'] == 'lt': ok = float(v) < rule['value']
    elif rule['op'] == 'gte': ok = float(v) >= rule['value']
    elif rule['op'] == 'eq': ok = v == rule['value']
    else: ok = False
    if ok and 'and' in rule:
        return fire(rule['and'], a)
    return ok

scored = []
for a in apps:
    hits = [r['id'] for r in rules['rules'] if fire(r, a)]
    score = sum(r['points'] for r in rules['rules'] if r['id'] in hits)
    action = 'Decline pending verification' if score >= rules['decline_at'] else 'Refer for step-up verification' if score >= rules['refer_at'] else 'Approve path'
    scored.append({**{k: a[k] for k in ('application_id', 'applicant_age', 'label')}, 'score': score, 'rules_hit': ';'.join(hits), 'action': action})
with open(os.path.join(DIR, 'scored_applications.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(scored[0].keys())); w.writeheader(); w.writerows(scored)

def metrics(th):
    tp = sum(1 for s in scored if s['score'] >= th and s['label'] == 'synthetic')
    fp = sum(1 for s in scored if s['score'] >= th and s['label'] == 'genuine')
    fn = sum(1 for s in scored if s['score'] < th and s['label'] == 'synthetic')
    young_fp = sum(1 for s in scored if s['score'] >= th and s['label'] == 'genuine' and int(s['applicant_age']) < 25)
    return tp, fp, fn, young_fp
rows = []
for th in range(30, 95, 10):
    tp, fp, fn, yfp = metrics(th)
    rows.append({'threshold': th, 'flagged': tp + fp, 'true_positives': tp, 'false_positives': fp, 'missed': fn,
                 'precision': round(tp / (tp + fp), 3) if tp + fp else 0, 'recall': round(tp / (tp + fn), 3) if tp + fn else 0, 'false_positives_under_25': yfp})
with open(os.path.join(DIR, 'threshold_analysis.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
tp, fp, fn, yfp = metrics(rules['refer_at'])
print(f"Applications scored: {len(apps)}; synthetic in data: {sum(1 for a in apps if a['label']=='synthetic')}")
print(f"At refer threshold {rules['refer_at']}: caught {tp}, missed {fn}, false positives {fp} (of which {yfp} applicants under 25)")
print(f"Precision {tp/(tp+fp):.1%}, recall {tp/(tp+fn):.1%}")
