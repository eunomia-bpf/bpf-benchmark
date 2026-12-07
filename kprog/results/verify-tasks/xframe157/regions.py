"""Summarize exact operation-text regions and preserve each B identity."""
import json
from pathlib import Path
R=Path('/workspaces/kprog-raw/xframe157')
j=json.loads((R/'instruction-evidence.json').read_text())
prior=json.loads(Path('/workspaces/kprog-raw/xframe154/P-region-evidence.json').read_text())
old={x['region']:x['visits'] for x in prior['regions']}
regions={}
for g in j['source_groups']:
 t=g['text']
 k=('No source line' if not t or not g['line'] else
    'Native POP restoration' if 'EXEC_POP' in t else
    'Native map-lookup calls' if 'BPF_CALL_bpf_map_lookup_elem' in t else
    'Native frame retirement' if 'STACK_VALUES_CALL_FRAME' in t else
    'Other P lowering')
 q=regions.setdefault(k,dict(region=k,visits=0,source_groups=0,top_B=[]))
 q['visits']+=g['visits'];q['source_groups']+=1;q['top_B']+=g['top_B']
for q in regions.values():
 q['top_B']=sorted(q['top_B'],key=lambda b:-b['visits'])[:12]
 q['share_percent']=100*q['visits']/j['total_counter_visits']
 q['previous_visits']=old[q['region']]
 q['visit_change']=q['visits']-old[q['region']]
 q['share_change_points']=q['share_percent']-100*old[q['region']]/prior['total_visits']
report=dict(generating_commit=j['generating_commit'],B_sha256=j['B_sha256'],total_visits=j['total_counter_visits'],terminal=j['terminal'],regions=sorted(regions.values(),key=lambda x:-x['visits']),previous_source='/workspaces/kprog-raw/xframe154/P-region-evidence.json',source=str(R/'instruction-evidence.json'))
(R/'P-region-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
for q in report['regions']:print(q['region'],q['visits'],round(q['share_percent'],3),round(q['share_change_points'],3))
