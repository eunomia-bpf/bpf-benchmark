from pathlib import Path
import collections, gzip, json, re

R = Path('/workspaces/kprog-raw/agenerr115')
boundaries = [22482, 22499, 22580, 22690, 22692, 22693]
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
out = dict(diagnostic_only=True,indexed_verdict_unchanged=True,source_commit='8f44b00e5c9b2c085539647e67681e5f35b824d2',entries=entries)
(R / 'entry-classes.json').write_text(json.dumps(out, indent=2)+'\n')
print(json.dumps([{k:v for k,v in x.items() if k!='varying_fields'} for x in entries]))
