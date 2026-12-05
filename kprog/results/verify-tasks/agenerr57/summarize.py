"""Preserve completed candidate-specific instruction and state evidence."""
from pathlib import Path
from collections import Counter
import gzip
import hashlib
import json
import re

ROOT = Path('/workspaces/kprog-raw/agenerr57')
PRIOR = Path('/workspaces/kprog-raw/agenerr56')
data = json.loads((PRIOR / 'measured-cause.json').read_text())
mapping = {x['B']: x for x in json.loads((ROOT / 'source-map.json').read_text())}
rows = []
for item in data['top'][:12]:
    entry = dict(item)
    entry['predecessor_source_mappings'] = [
        dict(edge, source=mapping[edge['B']])
        for edge in item['static_predecessors']
    ]
    normalized = {}
    for slot, counts in item['varying_values'].items():
        values = Counter()
        for value, count in counts.items():
            # This summary changes identifier spelling only in analysis.
            value = re.sub(r'(?<!\w)(id|ref_obj_id|refs)=\d+', r'\1=ID', value)
            values[value] += count
        normalized[slot] = dict(sorted(values.items()))
    entry['identifier_normalized_values'] = normalized
    rows.append(entry)
load = next(x for x in data['top'] if x['B'] == 27310)
nibbles = {
    value: (int(value, 16) >> 20) & 15
    for value in load['varying_values']['inline:fp-112']
}
assert set(nibbles.values()) == {11}
assert data['captured_instruction_visits'] == 676042
assert all(x['visits'] == 692 for x in rows[:7])
source = Path('/var/tmp/kprog-tmp/agenerr57/trace.bpf.c').read_bytes()
evidence = {
    'request': data['request'],
    'source_commit': data['source_commit'],
    'restored_source_commit': '18798a7b39',
    'verify_commit': data['source_commit'],
    'indexed_verdict': 'refused',
    'indexed_verdict_unchanged': True,
    'retained_processed': 16777217,
    'retained_first_refusal_B': 19419,
    'retained_stack_bytes': 272,
    'captured_instruction_visits': data['captured_instruction_visits'],
    'distinct_instructions': data['distinct_instructions'],
    'leading_instructions': rows,
    'P4ba4_fp112_extracted_nibble': nibbles,
    'interpretation': [
        'B21642-B21644 destroy the numeric iterator; B21645-B21648 implement the following zero-byte store.',
        'Recorded predecessor checkpoints distinguish pointer intervals and packed tags at these exits.',
        'Five packed words at B27310 have the same extracted tag nibble 11 at B27312.',
        'These observations identify retained state distinctions, not a proof that one site causes all processing-limit work.',
        'A semantics-preserving reduction requires native register, flag and packed-tag liveness evidence before modifying lowering.',
    ],
    'reconstructed_source_lines': len(source.splitlines()),
    'reconstructed_source_sha256': hashlib.sha256(source).hexdigest(),
    'generations': 0,
    'ordinary_loads': 0,
    'new_diagnostics': 0,
    'bsame': 'not applicable: no new B',
    'named_cohort_before': {'tracee': {'accepted': 2, 'total': 3}},
    'named_cohort_after': {'tracee': {'accepted': 2, 'total': 3}},
}
(ROOT / 'instruction-evidence.json').write_text(json.dumps(evidence, indent=2) + '\n')
for name in ['measured-cause.json', 'histogram.json']:
    (ROOT / (name + '.gz')).write_bytes(gzip.compress((PRIOR / name).read_bytes(), mtime=0))
print('Recorded 12 leading instructions, 27 predecessor mappings, and five identical extracted tag nibbles.')
