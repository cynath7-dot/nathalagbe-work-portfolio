"""
Project #08: AI Inventory Completeness Analytic
Dr. Nath Alagbe Work Portfolio  |  www.nathalagbe.com

Purpose
    Compares the registered AI inventory with expense, SSO and network data to find unregistered AI tools and stale inventory entries.

How to use
    python inventory_completeness.py <folder>
    The folder must contain ai_inventory.csv, expense_lines.csv, sso_apps.csv,
    network_domains.csv and ai_vendor_domains.csv. Writes inventory_exceptions.csv.

Requirements: Python 3.9+ standard library only (no third-party packages).

Disclaimer: Fictional organization and synthetic data for illustration only. Not legal,
audit or regulatory advice. Does not describe any current or former employer or client.

Copyright (c) 2026 Nathaniel A. Alagbe (Dr. Nath Alagbe). All rights reserved. Internal,
non-commercial use and adaptation permitted with this notice intact. Redistribution or
resale requires written permission (nath@nathalagbe.com).
"""

import csv, sys, os
from collections import defaultdict

DIR = sys.argv[1] if len(sys.argv) > 1 else '.'
def load(name): return list(csv.DictReader(open(os.path.join(DIR, name))))
inventory = load('ai_inventory.csv'); expenses = load('expense_lines.csv')
sso = load('sso_apps.csv'); network = load('network_domains.csv'); vendor_map = load('ai_vendor_domains.csv')

domain_of_vendor = {v['vendor_name'].lower(): v['domain'] for v in vendor_map}
registered = {i['domain'] for i in inventory}
seen = defaultdict(lambda: {'expense_usd': 0.0, 'sso_users': 0, 'network_users': 0, 'sources': set()})
for e in expenses:
    dom = domain_of_vendor.get(e['vendor_name'].lower())
    if dom: seen[dom]['expense_usd'] += float(e['amount_usd']); seen[dom]['sources'].add('expense')
for s in sso:
    seen[s['domain']]['sso_users'] += int(s['users']); seen[s['domain']]['sources'].add('sso')
ai_domains = {v['domain'] for v in vendor_map}
for n in network:
    if n['domain'] in ai_domains:
        seen[n['domain']]['network_users'] += int(n['unique_users']); seen[n['domain']]['sources'].add('network')

rows = []
for dom, v in sorted(seen.items()):
    if dom not in ai_domains: continue
    status = 'Registered' if dom in registered else 'UNREGISTERED'
    rows.append({'domain': dom, 'status': status, 'sources': '+'.join(sorted(v['sources'])), 'evidence_count': len(v['sources']),
                 'expense_usd': round(v['expense_usd'], 2), 'sso_users': v['sso_users'], 'network_users': v['network_users']})
for i in inventory:
    if i['domain'] not in seen:
        rows.append({'domain': i['domain'], 'status': 'Registered, no usage found', 'sources': '', 'evidence_count': 0, 'expense_usd': 0, 'sso_users': 0, 'network_users': 0})
with open(os.path.join(DIR, 'inventory_exceptions.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
un = [r for r in rows if r['status'] == 'UNREGISTERED']
print(f"AI tools registered: {len(inventory)}")
print(f"AI tools observed in usage data: {sum(1 for r in rows if r['evidence_count'] > 0)}")
print(f"Unregistered tools found: {len(un)} (users reached on network: {sum(r['network_users'] for r in un)}; spend ${sum(r['expense_usd'] for r in un):,.0f})")
print(f"Registered tools with no usage found: {sum(1 for r in rows if r['status'] == 'Registered, no usage found')}")
