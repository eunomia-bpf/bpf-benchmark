import json,bisect,sys
from pathlib import Path
R=Path('/workspaces/kprog-raw/agenerr78');cache=json.loads((R/'source-index.json').read_text());h=json.loads((R/'histogram.json').read_text()) if (R/'histogram.json').exists() else {'top':[],'regions_128':[]}
targets=list(dict.fromkeys([int(x) for x in sys.argv[1:]]+list(range(20535,20559))+[v['B'] for v in h['top'][:12]]+[v[k] for v in h['regions_128'] for k in ('first_B','last_B')]))
out=[]
for n in targets:
 sec='.text' if n>=cache['main_length'] else cache['main_section'];idx=n-cache['main_length'] if sec=='.text' else n;rows=cache['sections'][sec];q=bisect.bisect_right([v['B'] for v in rows],idx)-1
 if q<0:out.append({'B':n,'section':sec,'mapping':'no preceding source row'});continue
 r=dict(rows[q]);r.update(B=n,section=sec);out.append(r)
(R/'source-map.json').write_text(json.dumps(out,indent=2)+'\n');print('mapped instructions',len(out))
