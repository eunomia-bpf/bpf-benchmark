"""Compare one diagnostic with the retained xframe161 instruction evidence."""
import json
from pathlib import Path
R = Path('/workspaces/kprog-raw/xframe165')
OLD = Path('/workspaces/kprog-raw/xframe161')
def read(path):
    return json.loads(path.read_text())
a, b = read(OLD/'instruction-evidence.json'), read(R/'instruction-evidence.json')
la, lb = read(OLD/'loop-head-evidence.json'), read(R/'loop-head-evidence.json')
mapping = read(R/'branch-mapping.json')
old_line, new_line = mapping['old']['line'], mapping['candidate']['line']
def group(report, line):
    return next(g for g in report['source_groups'] if g['line'] == line)
def loop(report):
    return report['loops'][0]
ca, cb = group(a, old_line), group(b, new_line)
heads = [loop(la), loop(lb)]
incoming = read(R/'incoming-state-evidence.json')
targets = [t for t in incoming['targets'] if t['B'] == mapping['candidate']['B']]
forms = sorted([dict(location=v['location'], forms=v['shape_variants'])
                for t in targets for v in t['variables']], key=lambda x: -x['forms'])
report = dict(request='post-0s9h2j',
    before_commit=a['generating_commit'], after_commit=b['generating_commit'],
    indexed_verdict='refused', diagnostic_only=True,
    processed_before=a['terminal']['processed'], processed_after=b['terminal']['processed'],
    terminal=b['terminal'],
    enclosing_loop=dict(before_B=heads[0]['head_B'],after_B=heads[1]['head_B'],before_header=heads[0]['header_visits'],after_header=heads[1]['header_visits'],
                   before_body=heads[0]['body_visits'],after_body=heads[1]['body_visits']),
    branch=dict(old_line=old_line,new_line=new_line,old_B=mapping['old']['B'],new_B=mapping['candidate']['B'],
                before_attributed_visits=ca['visits'],after_attributed_visits=cb['visits'],
                before_instructions=ca['top_B'],after_instructions=cb['top_B']),
    reconstructed_observations=sum(t['observations'] for t in targets),
    identity_independent_forms=forms,
    next_step='Map the highest-form live location at the P0x1577 branch to its native value; prove full overwrites before any read before changing lowering. Preserve live values and the 512-byte rounded chain. Generate only named refused requests, compare B, claim, and load changed B once.')
(R/'summary.json').write_text(json.dumps(report, indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k not in ('branch','identity_independent_forms')}))
print('branch visits',ca['visits'],'->',cb['visits'],'forms',forms[:8])
