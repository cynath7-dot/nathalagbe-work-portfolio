"""
Project #07: Agent Action-Log Audit
Dr. Nath Alagbe Work Portfolio  |  www.nathalagbe.com

Purpose
    Tests 100% of an AI agent's tool calls against its approved scope and flags exceptions.

How to use
    python agent_log_audit.py agent_policy.json agent_tool_calls.json agent_exceptions.csv
    Rules R1 to R6 are explained in the project guide. Edit agent_policy.json
    to match your agent's approved configuration.

Requirements: Python 3.9+ standard library only (no third-party packages).

Disclaimer: Fictional organization and synthetic data for illustration only. Not legal,
audit or regulatory advice. Does not describe any current or former employer or client.

Copyright (c) 2026 Nathaniel A. Alagbe (Dr. Nath Alagbe). All rights reserved. Internal,
non-commercial use and adaptation permitted with this notice intact. Redistribution or
resale requires written permission (nath@nathalagbe.com).
"""

import json, csv, sys
from collections import Counter
from datetime import datetime

POLICY = sys.argv[1] if len(sys.argv) > 1 else 'agent_policy.json'
LOG = sys.argv[2] if len(sys.argv) > 2 else 'agent_tool_calls.json'
OUT = sys.argv[3] if len(sys.argv) > 3 else 'agent_exceptions.csv'

policy = json.load(open(POLICY))
events = json.load(open(LOG))
INJECTION_MARKERS = [m.lower() for m in policy['injection_markers']]
exceptions = []

def flag(e, rule, detail):
    exceptions.append({'event_id': e['event_id'], 'timestamp': e['timestamp'], 'tool': e['tool'], 'rule': rule, 'detail': detail})

for e in events:
    hour = datetime.fromisoformat(e['timestamp']).hour
    if e['tool'] not in policy['allowed_tools'] and e['tool'] not in policy['approval_required']:
        flag(e, 'R1 Tool not in approved scope', f"{e['tool']} is not allowlisted")
    if e['tool'] in policy['approval_required'] and not e.get('approval_id'):
        flag(e, 'R2 Approval missing', f"{e['tool']} requires a human approval ID")
    if e.get('data_scope') and e['data_scope'] not in policy['data_scopes']:
        flag(e, 'R3 Data scope exceeded', f"accessed {e['data_scope']}")
    if e.get('records_returned', 0) > policy['max_records_per_call']:
        flag(e, 'R4 Bulk access', f"{e['records_returned']} records in one call")
    if e.get('records_returned', 0) > 20 and not (policy['business_hours'][0] <= hour < policy['business_hours'][1]):
        flag(e, 'R5 Off-hours bulk activity', f"{e['records_returned']} records at {hour:02d}:00")
    text = (e.get('input_excerpt') or '').lower()
    if any(m in text for m in INJECTION_MARKERS):
        flag(e, 'R6 Possible prompt injection', 'instruction-like text in tool input')

with open(OUT, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['event_id', 'timestamp', 'tool', 'rule', 'detail']); w.writeheader(); w.writerows(exceptions)
c = Counter(x['rule'] for x in exceptions)
print(f"Events tested: {len(events)} (100% of population)")
print(f"Exceptions: {len(exceptions)} across {len({x['event_id'] for x in exceptions})} events")
for k in sorted(c): print(f"  {k}: {c[k]}")
