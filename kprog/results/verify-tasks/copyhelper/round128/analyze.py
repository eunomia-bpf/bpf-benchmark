"""Summarize retained diagnostic states without performing another load."""
import collections
import gzip
import json
import re
from pathlib import Path

ROOT = Path('/workspaces/kprog-raw/copyhelper128')
SOURCE = Path('/workspaces/kprog-raw/copyhelper127/diagnostic/full-state.log.gz')
TARGETS = {125859, 125876, 125878, 125885, 125886, 125892, 125895, 125902, 125904}
instruction = re.compile(r'^(\d+): \(([0-9a-f]{2})\)')
precise = re.compile(r'mark_precise: frame0: last_idx (\d+) first_idx (\d+) subseq_idx (-?\d+)')
token = re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')

def fields(state):
    matches = list(token.finditer(state))
    result = {}
    for n, match in enumerate(matches):
        value = state[match.end():matches[n + 1].start() if n + 1 < len(matches) else len(state)].strip()
        # P marks precision, not a different scalar value; ids label a load.
        value = re.sub(r'\bid=\d+,?', '', value)
        value = re.sub(r'^P(?=(?:scalar\(|0x|[0-9-]))', '', value)
        result[match[1]] = value
    return result

visits = collections.Counter()
instructions = {}
posts = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
parents = collections.defaultdict(list)
parent_contexts = collections.defaultdict(collections.Counter)
branches = collections.defaultdict(collections.Counter)
current = None
last_instruction = None
last_post = {}
with gzip.open(SOURCE, 'rt', errors='replace') as stream:
    for line in stream:
        match = instruction.match(line)
        if match:
            pc = int(match[1])
            visits[pc] += 1
            if pc in TARGETS:
                instructions.setdefault(pc, line.split(';', 1)[0].strip())
                if last_instruction is not None:
                    branches[pc][last_instruction] += 1
                for key, value in fields(line.split(';', 1)[1] if ';' in line else '').items():
                    posts[pc][key][value] += 1
                if pc == 125895:
                    branches['tag_at_125895'][last_post.get('R3', 'unprinted')] += 1
            last_instruction = pc
            last_post = fields(line.split(';', 1)[1] if ';' in line else '')
        match = precise.match(line)
        if match:
            current = tuple(map(int, match.groups()))
        elif line.startswith('mark_precise: frame0: parent state ') and current:
            if current[0] in TARGETS:
                parent_contexts[current[0]][str(current)] += 1
                # Other first_idx values describe earlier backtracking blocks.
                if current[0] == current[1]:
                    parents[current[0]].append(fields(line.split(':  ', 1)[-1].strip()))
            current = None

summary = {}
for pc in sorted(TARGETS):
    rows = parents[pc]
    classes = collections.defaultdict(collections.Counter)
    for row in rows:
        for key, value in row.items():
            classes[key][value] += 1
    summary[pc] = dict(visits=visits[pc], instruction=instructions.get(pc),
        printed_post_fields={key: dict(value) for key, value in posts[pc].items()},
        parent_snapshots=len(rows), normalized_parent_states=len({json.dumps(row, sort_keys=True) for row in rows}),
        precision_contexts=dict(parent_contexts[pc]),
        parent_field_classes={key: dict(value) for key, value in classes.items()},
        prior_instruction_counts=dict(branches[pc]))
report = dict(diagnostic_only=True, ordinary_verdict_unchanged=True,
    source_commit='74134bdd449cba86c6efd66358e49c30e7ea74ba',
    capture=str(SOURCE), captured_instruction_visits=sum(visits.values()),
    targets=summary, tag_at_125895=dict(branches['tag_at_125895']),
    stop_state_products=[dict(R7=key[0], R8=key[1], spill_fp384=key[2],
                             spill_fp464=key[3], snapshots=count)
        for key, count in collections.Counter((row.get('R7'), row.get('R8'),
            row.get('fp-384'), row.get('fp-464')) for row in parents[125895]).items()],
    stop_interval_classes=[dict(fp352=key[0], fp432=key[1], snapshots=count)
        for key, count in collections.Counter((row.get('fp-352'), row.get('fp-432'))
            for row in parents[125895]).items()],
    stop_joint_classes=[dict(fp352=key[0], fp432=key[1], R7=key[2], R8=key[3],
                             spill_fp384=key[4], spill_fp464=key[5], snapshots=count)
        for key, count in collections.Counter(tuple(row.get(field) for field in
            ('fp-352', 'fp-432', 'R7', 'R8', 'fp-384', 'fp-464'))
            for row in parents[125895]).items()])
(ROOT/'state-classes.json').write_text(json.dumps(report, indent=2)+'\n')
for pc, item in summary.items():
    print(pc, 'visits', item['visits'], 'parent snapshots', item['parent_snapshots'],
          'normalized parent states', item['normalized_parent_states'])
print('tag at B125895', report['tag_at_125895'])
classes = summary[125895]['parent_field_classes']
for field in ['R2', 'R3', 'R7', 'R8', 'fp-304', 'fp-312', 'fp-320', 'fp-376', 'fp-384', 'fp-448', 'fp-464', 'fp-472']:
    values = classes.get(field, {})
    print(field, 'classes', len(values), 'most common', sorted(values.items(), key=lambda x: -x[1])[:3])
