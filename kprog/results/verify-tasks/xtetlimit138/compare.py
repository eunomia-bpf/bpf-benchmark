import json
from pathlib import Path
R=Path('/workspaces/kprog-raw/xtetlimit138')
old=json.loads(Path('/workspaces/kprog-raw/xtetlimit131/diagnostic/histogram.json').read_text())
new=json.loads((R/'diagnostic/histogram.json').read_text())
assert new['source_commit'].startswith('48fdbf2649')
assert old['terminal']['processed']==new['terminal']['processed']==16777217
comparison={}
for width in ('64','256'):
 before={x['P_start']:x for x in old['P_regions'][width]}
 native=[x for x in new['P_regions'][width] if x['P_start']!='unmapped']
 rows=[]
 for x in native[:3]:
  b=before.get(x['P_start'],dict(visits=0,fraction=0))
  rows.append(dict(P_start=x['P_start'],width=int(width),before=b['visits'],after=x['visits'],change=x['visits']-b['visits'],before_percent=100*b['fraction'],after_percent=100*x['fraction'],percentage_point_change=100*(x['fraction']-b['fraction'])))
 comparison[width]=rows
extra=[x for x in new['P_regions']['64'] if x['P_start']=='unmapped'][0]
report=dict(before_commit=old['source_commit'],after_commit=new['source_commit'],processed_per_run=new['terminal']['processed'],regions=comparison,unmapped=extra,terminal=new['terminal'],kernel_read_failures=new['kernel_read_failures'],out_of_range_indices=new['out_of_range_indices'])
(R/'region-comparison.json').write_text(json.dumps(report,indent=2)+'\n')
selected=json.loads((R/'selected-change.json').read_text())
selected['intended_visits_removed']=new['all_B_counts'].get('21575',0)
selected['leading_measured_region']=comparison['64'][0]
selected['unmapped_lane_index_visits']=sum(new['all_B_counts'].get(str(b),0) for b in range(21573,21576))
(R/'selected-change.json').write_text(json.dumps(selected,indent=2)+'\n')
for x in comparison['64']: print(x['P_start'],x['before'],'->',x['after'],'share',round(x['before_percent'],4),'->',round(x['after_percent'],4),'pp',round(x['percentage_point_change'],4))
print('unmapped',extra['visits'],'selected removal',selected['intended_visits_removed'])
