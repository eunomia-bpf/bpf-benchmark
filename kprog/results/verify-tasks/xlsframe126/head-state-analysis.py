"""Separate instruction results and incoming register states from reference sets."""
from pathlib import Path
import collections, gzip, json, re
raw = Path('/workspaces/kprog-raw/xlsframe125/diagnostic/full-state.log.gz')
heads = (329399, 329350, 306350)
results = {n: collections.defaultdict(collections.Counter) for n in heads}
incoming = {n: collections.defaultdict(collections.Counter) for n in heads}
refs = {n: set() for n in heads}
visits = collections.Counter()
pat = re.compile(r'^(\d+): (.*)')
tokens = re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with gzip.open(raw, 'rt', errors='replace') as stream:
    for line in stream:
        m = pat.match(line)
        if not m or int(m[1]) not in results:
            continue
        n = int(m[1]); tail = m[2]
        if tail.startswith('('):
            visits[n] += 1
            state = tail.split(';', 1)[1].strip() if ';' in tail else ''
            dest = results[n]
        else:
            state = tail.strip(); dest = incoming[n]
        refs[n].update(re.findall(r'\brefs=([0-9,]+)', state))
        # refs= is printed for the complete checker state, not the final register.
        state = re.sub(r'\s+refs=[0-9,]+', '', state)
        parts = list(tokens.finditer(state))
        for i, token in enumerate(parts):
            end = parts[i+1].start() if i+1 < len(parts) else len(state)
            dest[token[1]][state[token.end():end].strip()] += 1
report = {}
for n in heads:
    def summary(values):
        return [dict(value=k, count=len(v), observations=sum(v.values()),
                     most_common=v.most_common(3))
                for k,v in sorted(values.items(), key=lambda pair: -len(pair[1]))]
    report[str(n)] = dict(instruction_visits=visits[n],
                         iterator_reference_sets=len(refs[n]),
                         result_forms=summary(results[n]),
                         incoming_forms=summary(incoming[n]))
Path('/workspaces/kprog-raw/xlsframe126/head-state-forms.json').write_text(
    json.dumps(report, indent=2)+'\n')
