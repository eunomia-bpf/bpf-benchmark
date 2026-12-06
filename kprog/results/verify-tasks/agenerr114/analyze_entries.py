from pathlib import Path
import collections, gzip, json, re

R = Path('/workspaces/kprog-raw/agenerr114')
boundaries = [22477, 22575, 22581, 22685, 22688, 22715, 37105]
states = {n: [] for n in boundaries}
incremental = collections.Counter()
tokens = re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with gzip.open(R / 'diagnostic/full-state.log.gz', 'rt', errors='replace') as stream:
    for line in stream:
        match = re.match(r'^(?:from \d+ to )?(\d+): (.*)', line)
        if not match or int(match[1]) not in states or match[2].lstrip().startswith('('):
            continue
        n = int(match[1])
        if 'fp-' not in match[2]:
            if tokens.search(match[2]):
                incremental[n] += 1
            continue
        line = re.sub(r'(ref_id|ref_obj_id|id|refs)=\d+', r'\1=#', line.strip())
        fields = list(tokens.finditer(line))
        if fields:
            states[n].append({m[1]: line[m.end():fields[i+1].start() if i+1<len(fields) else len(line)].strip()
                              for i,m in enumerate(fields)})
entries = []
for n, rows in states.items():
    classes = {tuple(sorted(row.items())) for row in rows}
    values = collections.defaultdict(set)
    for row in rows:
        for field, value in row.items():
            values[field].add(value)
    entries.append(dict(B=n, captured_full_records=len(rows), captured_full_classes=len(classes) if rows else None,
                        incremental_records=incremental[n],
                        varying_fields={k: dict(classes=len(v), samples=sorted(v)[:8])
                                        for k,v in values.items() if len(v)>1}))
out = dict(diagnostic_only=True, indexed_verdict_unchanged=True, entries=entries,
           after_normalization_B=24085, after_normalization_P='0x346c',
           earlier_capture_B=20287, earlier_capture_P='0x3478', earlier_capture_classes=58,
           entry_locations_differ=True, after_normalization_classes=None,
           after_normalization_instruction_visits=34,
           class_count_limitation='The retained rotating segment has no complete state snapshot at the normalized entry.')
(R / 'entry-classes.json').write_text(json.dumps(out, indent=2)+'\n')
print(json.dumps([{k:v for k,v in x.items() if k!='varying_fields'} for x in entries]))
