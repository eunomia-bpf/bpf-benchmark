import json
from pathlib import Path
R=Path('/workspaces/kprog-raw/xtetlimit136/diagnostic')
reports={str(t):json.loads((Path('/workspaces/kprog-raw')/f'xtetlimit{t}'/'diagnostic'/'histogram.json').read_text()) for t in (131,134,136)}
by_task={t:{r['P_start']:r['visits'] for r in h['P_regions']['64']} for t,h in reports.items()}
keys=set().union(*(set(r) for r in by_task.values()))
rows=[dict(P_start=k,visits={t:r.get(k,0) for t,r in by_task.items()},delta_131_to_134=by_task['134'].get(k,0)-by_task['131'].get(k,0),delta_134_to_136=by_task['136'].get(k,0)-by_task['134'].get(k,0)) for k in keys]
rows.sort(key=lambda r:-r['visits']['136'])
new=reports['136']; leading=next(r for r in rows if r['P_start']!='unmapped');start=int(leading['P_start'],16)
sites=[s for s in new['sites'] if s['P']!='unmapped' and start<=int(s['P'],16)<start+64]
result=dict(request='post-13aOPX',region_width=64,processed_by_task={t:h['terminal']['processed'] for t,h in reports.items()},instruction_slots=55205,covered_B_indices=55205,coverage='All executable B slots covered by probe counter array; absent indices have zero visits.',regions=rows,leading_mapped_region=leading,leading_sites=sites,terminal=new['terminal'],kernel_read_failures=new['kernel_read_failures'],out_of_range_indices=new['out_of_range_indices'])
(R/'comparison.json').write_text(json.dumps(result,indent=2)+'\n')
with (R/'comparison.tsv').open('w') as f:
 f.write('P_start\tvisits131\tvisits134\tvisits136\tdelta131_134\tdelta134_136\n')
 for r in rows:f.write('\t'.join(map(str,[r['P_start'],*(r['visits'][str(t)] for t in (131,134,136)),r['delta_131_to_134'],r['delta_134_to_136']]))+'\n')
print(json.dumps({k:v for k,v in result.items() if k not in ('regions','leading_sites')}))
for s in sites[:8]:print(json.dumps({k:s[k] for k in ('P','visits','native','top_B')}))
