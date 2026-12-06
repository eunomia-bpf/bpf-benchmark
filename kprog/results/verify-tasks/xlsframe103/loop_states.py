"""Read saved text once; retain evidence and distinguish printed state domains."""
import collections
import gzip
import json
from pathlib import Path
import re
import sys

R = Path(sys.argv[1])
loops = json.loads((R/'lowered-loops.json').read_text())['loops']
heads = {r['head_B'] for r in loops if r['grouped_visits']}
backedges = {r['head_B']: set(r['backedge_B']) for r in loops}
pat = re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
checkpoint = re.compile(r'^from (\d+) to (\d+): (.*)')
tokens = re.compile(r'(?<!\w)(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
def parse(text):
    matches = list(tokens.finditer(text))
    out = {}
    for n, m in enumerate(matches):
        key = m[1].removesuffix('_w')
        value = text[m.end():matches[n+1].start() if n+1<len(matches) else len(text)].strip()
        value = re.sub(r'\s+refs=[^\s]+', '', value)
        out[key] = value
    return out
def canonical(text):
    return re.sub(r'\bid=\d+,?', '', text).replace('scalar()', 'scalar()')
counts = collections.Counter()
full = collections.Counter()
checkpoints = collections.Counter()
safe = collections.Counter()
values = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
rawvalues = collections.defaultdict(lambda: collections.defaultdict(set))
samples = collections.defaultdict(list)
distinct = collections.defaultdict(set)
references = collections.defaultdict(collections.Counter)
entries = collections.defaultdict(collections.Counter)
by_reference = collections.defaultdict(lambda: collections.defaultdict(list))
previous = None
state = {}
complete = False
total_instructions = 0
instruction_counts = collections.Counter()
direct_safe = collections.Counter()
with gzip.open('/workspaces/kprog-raw/xlsframe102/diagnostic/full-state.log.gz','rt', errors='replace') as f:
    for line in f:
        safe_line = re.match(r'^(\d+): safe\s*$', line)
        if safe_line:
            direct_safe[int(safe_line[1])] += 1
            continue
        m = checkpoint.match(line)
        if m:
            target = int(m[2])
            previous = int(m[1])
            if m[3].strip() == 'safe':
                safe[target] += 1
                state = {}
                complete = False
            else:
                state = parse(m[3])
                complete = True
                checkpoints[target] += 1
            continue
        m = pat.match(line)
        if not m:
            continue
        total_instructions += 1
        n = int(m[1])
        instruction_counts[n] += 1
        op = int(m[2],16)
        if op == 0x85:
            for j in range(6):
                state.pop('R'+str(j),None)
        # Semicolons inside var_off occur after the annotation separator.
        delta = parse(line.split(';',1)[1]) if ';' in line else {}
        state.update(delta)
        if n not in heads:
            previous = n
            continue
        counts[n] += 1
        entries[n]['backedge' if previous in backedges[n] else 'other_predecessor'] += 1
        ref = re.search(r'\brefs=([^\s]+)',line)
        references[n][ref[1] if ref else 'unprinted'] += 1
        previous = n
        if not complete:
            continue
        full[n] += 1
        projection = {k: canonical(v) for k,v in state.items()}
        by_reference[n][ref[1] if ref else 'unprinted'].append(projection)
        frozen = json.dumps(projection, sort_keys=True)
        distinct[n].add(frozen)
        if len(samples[n]) < 5:
            samples[n].append(dict(projected_after_head=projection, printed_head_delta=delta))
        for k,v in projection.items():
            values[n][k][v] += 1
            rawvalues[n][k].add(state[k])
report = dict(captured_instruction_records=total_instructions,
    reconstruction='Full from/to checkpoint followed by printed instruction deltas; snapshot after head instruction. Call-clobbered R0..R5 are removed before applying call deltas.',
    caveats=['The rotating buffer contains a suffix, not full-run state history.',
        'Printed deltas may omit dead-register changes; varying fields are candidates, not a proof of the pruning comparison.',
        'Only scalar id numbers are normalized. Iterator reference identity is not interpreted as a scalar difference.',
        'head_instructions counts processed instructions; safe transitions are counted only when explicitly printed.'],
    heads=[])
for row in loops:
    n = row['head_B']
    if n not in heads:
        continue
    differing = {k: dict(distinct_values=len(v), most_common=v.most_common(8),
        raw_distinct_values=len(rawvalues[n][k])) for k,v in values[n].items() if len(v)>1}
    identity_only = {k:len(rawvalues[n][k]) for k,v in values[n].items()
        if len(v)==1 and len(rawvalues[n][k])>1}
    incoming_values = collections.defaultdict(collections.Counter)
    within_reference_changes = collections.Counter()
    for ref, snapshots in by_reference[n].items():
        for k,v in snapshots[0].items():
            incoming_values[k][v] += 1
        keys = set().union(*(s.keys() for s in snapshots))
        for k in keys:
            if len({s.get(k, '<unprinted>') for s in snapshots}) > 1:
                within_reference_changes[k] += 1
    first_observed_differing = {k:dict(distinct_values=len(v), most_common=v.most_common(5))
        for k,v in incoming_values.items() if len(v)>1}
    report['heads'].append(dict(head_B=n, captured_head_visits=row['head_visits'],
        captured_region_visits=row['grouped_visits'],
        captured_head_instructions=counts[n], checkpoint_based_snapshots=full[n],
        explicit_state_transitions=checkpoints[n], explicit_safe_transitions=safe[n],
        distinct_normalized_snapshots=len(distinct[n]), differing=differing,
        predecessor_counts=dict(entries[n]),
        distinct_printed_reference_sets=len(references[n]),
        reference_set_frequency_histogram=dict(collections.Counter(references[n].values())),
        iterator_next=[dict(B=b, processed_instructions=instruction_counts[b],
            direct_safe=direct_safe[b], branch_safe=safe[b]) for b in row['iterator_next_B']],
        first_observed_reference_differences=first_observed_differing,
        references_with_within_reference_changes=dict(within_reference_changes),
        identity_only=identity_only, samples=samples[n]))
(R/'loop-states.json').write_text(json.dumps(report,indent=2)+'\n')
print('captured instructions',total_instructions,'heads observed',len(counts),'of',len(heads))
for r in report['heads'][:10]:
    print('B'+str(r['head_B']),'captured',r['captured_head_visits'],'captured',r['captured_head_instructions'],
        'snapshots',r['checkpoint_based_snapshots'],'varying',','.join(r['differing']))
