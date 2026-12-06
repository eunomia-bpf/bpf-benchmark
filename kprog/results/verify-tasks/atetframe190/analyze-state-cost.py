"""Analyze the existing exact-object capture without another generation or load."""
from pathlib import Path
import collections, gzip, hashlib, json, re

R = Path('/workspaces/kprog-raw/atetframe190')
prior = Path('/workspaces/kprog-raw/atetframe189')
# Reuse the retained object's BTF reader, without rerunning the earlier histogram.
exec((prior / 'analyze.py').read_text().split('pat=re.compile')[0])
R = Path('/workspaces/kprog-raw/atetframe190')
instruction = re.compile(r'^(\d+): \(')
precise = re.compile(r'^mark_precise: frame(\d+): regs=(.*?) stack=(.*?) before (\d+):')
edge = re.compile(r'^from (\d+) to (\d+): (.*)')
field = re.compile(r'(R\d+|fp-\d+)=(.*?)(?= (?:R\d+|fp-\d+)=|$)')
lines = collections.Counter()
visits = collections.Counter()
back = collections.Counter()
needs = collections.Counter()
edges = collections.Counter()
fields = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
samples = collections.defaultdict(list)
terminal = collections.deque(maxlen=8)
with gzip.open(prior/'diagnostic/full-state.log.gz', 'rt', errors='replace') as f:
    for line in f:
        terminal.append(line.rstrip('\x00\n'))
        m = instruction.match(line)
        if m:
            lines['instruction'] += 1
            visits[int(m[1])] += 1
            continue
        if line.startswith('mark_precise:'):
            lines['precision_log'] += 1
            m = precise.match(line)
            if m:
                n = int(m[4]); back[n] += 1
                needs[(n, m[2], m[3])] += 1
            continue
        m = edge.match(line)
        if m:
            lines['edge'] += 1
            src, dst, state = int(m[1]), int(m[2]), m[3].rstrip()
            edges[(src,dst)] += 1
            if dst in (169724,159126,159434) or 159126 <= dst <= 159438:
                for name,value in field.findall(state): fields[dst][name][value] += 1
                if len(samples[dst]) < 3: samples[dst].append(state)
        elif re.match(r'^\d+: R', line): lines['checkpoint_delta'] += 1
        else: lines['other'] += 1

def site(n, count):
    s = source(n)
    if s and s['line'] == 4832: s['native_pc'] = '0x598'
    if s and s['line'] == 4820: s['native_pc'] = '0x594'
    return dict(B=n, records=count, source=s)

report = dict(request=key, source_commit='8d967d155b55839fbe226cba08e6d3f8aca956ee',
              diagnostic_only=True, indexed_verdict_unchanged=True,
              object_sha256=hashlib.sha256(B.read_bytes()).hexdigest(),
              scope='Captured rotating tail; checkpoint deltas are not complete abstract states.',
              line_counts=dict(lines), instruction_records=sum(visits.values()),
              distinct_instructions=len(visits), precision_instruction_records=sum(back.values()),
              leading_visits=[site(n,c) for n,c in visits.most_common(20)],
              leading_precision_sites=[site(n,c) for n,c in back.most_common(20)],
              leading_precision_needs=[dict(B=n,registers=r,stack=s,records=c)
                  for (n,r,s),c in needs.most_common(20)],
              leading_edges=[dict(source=s,target=d,records=c) for (s,d),c in edges.most_common(20)],
              restore_edges=[], terminal_lines=list(terminal))
for dst, fs in sorted(fields.items()):
    report['restore_edges'].append(dict(B=dst, samples=samples[dst],fields=[
        dict(field=k,observed_values=len(v),leading=[dict(value=x,records=c) for x,c in v.most_common(8)])
        for k,v in sorted(fs.items(),key=lambda kv:(-len(kv[1]),kv[0]))]))
(R/'state-cost.json').write_text(json.dumps(report,indent=2)+'\n')
print('instruction records',sum(visits.values()),'precision instruction records',sum(back.values()))
print('precision leaders',[(n,c) for n,c in back.most_common(5)])
print('restore edge groups',len(fields))
