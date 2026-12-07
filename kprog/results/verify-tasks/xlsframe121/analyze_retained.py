"""Attribute the existing first-load refusal without generation or loading."""
import bisect
import collections
import gzip
import hashlib
import json
import re
from pathlib import Path

OLD = Path('/workspaces/kprog-raw/xlsframe119')
OUT = Path('/workspaces/kprog-raw/xlsframe121')
KEY = 'x86_kvm_corpus_20261201_143829_608812-post-LSEu4v'
obj = OLD / 'gen' / KEY / 'trusted_x86.bpf.o'
log = OLD / 'diagnostic/full-state.log.gz'
with gzip.open(OLD / 'btf-native-map.json.gz', 'rt') as f:
    mapping = json.load(f)
assert hashlib.sha256(obj.read_bytes()).hexdigest() == mapping['B_sha256']
tail = collections.deque(maxlen=28)
with gzip.open(log, 'rt', errors='replace') as f:
    for line in f:
        tail.append(line)
text = ''.join(tail)
message = 'R3 pointer arithmetic with >>= operator prohibited'
assert text.count(message) == 1
before = text.split(message)[0]
instruction = re.findall(r'^(\d+): \([^)]*\) (.*)$', before, re.M)[-1]
b = int(instruction[0])
assert b == 486613 and instruction[1].strip() == 'r3 >>= 8'
processed = int(re.search(r'processed (\d+) insns', text)[1])
visits = json.loads((OLD / 'visit-summary.json').read_text())
assert processed == visits['processed'] == 1057677
rows = mapping['rows']
index = bisect.bisect_right([r['B'] for r in rows], b) - 1
origin = rows[index]
assert origin['B'] == 486612 and origin['source_line_matches']
assert origin['P'] == '0x76b2'
assert '__x86_copy_result >> 8' in origin['text']
state = [l.strip() for l in tail if l.startswith('486612:')]
assert len(state) == 1 and 'map_value(map=event_data_map' in state[0]
evidence = {
    'request': 'post-LSEu4v',
    'candidate': mapping['source_commit'],
    'B_sha256': mapping['B_sha256'],
    'retained_verdict': 'refused',
    'existing_load_count': 1,
    'new_generation_count': 0,
    'new_load_count': 0,
    'log': str(log),
    'first_refusal_B': b,
    'instruction': instruction[1].strip(),
    'message': message,
    'processed': processed,
    'stack_bytes': int(re.search(r'stack depth (\d+)', text)[1]),
    'rounded_chain_bytes': json.loads((OLD / 'frames.log').read_text())['rounded_chain'],
    'source_mapping': origin,
    'mapping_scope': 'Nearest preceding native annotation; the emitted operation decodes a packed copy result.',
    'state_before_refusal': state[0],
    'intended_count_interval': [0, 4095],
    'prior': json.loads((OLD / 'prior-interval-evidence.json').read_text()),
    'visit_summary': visits,
}
(OUT / 'instruction-evidence.json').write_text(json.dumps(evidence, indent=2) + '\n')
(OUT / 'retained-state-tail.log').write_text(text)
print(f'refused B{b}; processed={processed}; nearest P={origin["P"]}; new loads=0')
