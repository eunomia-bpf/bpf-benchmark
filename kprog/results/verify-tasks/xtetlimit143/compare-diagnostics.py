import hashlib, json
from pathlib import Path
R = Path('/workspaces/kprog-raw/xtetlimit143')
old = json.loads(Path('/workspaces/kprog-raw/xtetlimit141/diagnostic/histogram.json').read_text())
new = json.loads((R/'diagnostic/histogram.json').read_text())
oldheads = json.loads(Path('/workspaces/kprog-raw/xtetlimit141/after-head-states.json').read_text())
newheads = json.loads((R/'after-head-states.json').read_text())
bindings = json.loads((R/'binding-analysis.json').read_text())
native = json.loads((R/'native-head-liveness.json').read_text())
before = {x['P_start']:x['visits'] for x in old['P_regions']['64']}
after = {x['P_start']:x['visits'] for x in new['P_regions']['64']}
regions = [dict(P_start=p,before=before.get(p,0),after=after.get(p,0)) for p in ['0x1d00','0x20c0','0x2100']]
beforeheads = {x['P']:x for x in oldheads['heads']}
heads=[]
for row in newheads['heads']:
    p=row['P']; previous=beforeheads[p]
    heads.append(dict(P=p,before_B=previous['B'],after_B=row['B'],
        before_visits=previous['full_counter_visits'],after_visits=row['full_counter_visits'],
        before_signatures=previous['observed_distinct_incoming_signatures'],
        after_signatures=row['observed_distinct_incoming_signatures'],
        after_snapshots=row['explicit_incoming_snapshots']))
mapping=json.loads((R/'native-btf-map.json').read_text())
rows=[x for x in mapping['B_to_P'] if x['file'].endswith('trusted_x86.bpf.c')]
out=dict(before_commit=old['source_commit'],after_commit=new['source_commit'],
    terminal=new['terminal'],regions=regions,heads=heads,
    exact_source_map=dict(total_generated_C_records=len(rows),exact_line_matches=sum(x.get('exact_line_text_match',False) for x in rows),
        policy='Only matching source-line/text records receive a P origin; unmatched records remain unmapped.'),
    native_liveness=native,bindings=bindings,
    decision='Inspect each differing live binding and its source origin before selecting a semantics-preserving lowering change. Native stack words are not proved dead by the retained conservative source analysis.')
(R/'measured-cause.json').write_text(json.dumps(out,indent=2)+'\n')
print('processed',out['terminal']['processed'],'last_B',out['terminal']['last_logged_B'])
print('regions',regions)
print('heads',heads)
