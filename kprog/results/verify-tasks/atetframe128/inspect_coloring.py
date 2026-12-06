import sys,json,inspect,importlib.util
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-atetframe128');sys.path.insert(0,str(W/'kprog'));import verifier_shaping as v
out=Path('/workspaces/kprog-raw/atetframe128');snapshots=[]
def capture(d):
 snapshots.append({k:d[k] for k in ['slots','sizes','neighbors','pack_halves']})
s=inspect.getsource(v.reuse_frame_storage).replace('    colors={}','    capture(locals())\n    colors={}')
g=dict(v.__dict__,capture=capture);exec(s,g);v.reuse_frame_storage=g['reuse_frame_storage']
text=Path(sys.argv[1]).read_text();separated,rows=v.split_physical_spill_components(text);mapped,summary=v.externalize_scalar_spill_components(separated,rows)
out.joinpath('components.json').write_text(json.dumps(rows,indent=2)+'\n');out.joinpath('frame-summary.json').write_text(json.dumps(summary,indent=2)+'\n');out.joinpath('coloring-graphs.json').write_text(json.dumps(snapshots)+'\n')
Path('/var/tmp/kprog-tmp/atetframe128/inspection.ordered.mir').write_text(mapped)
for a in snapshots:print('graph',len(a['slots']),'sizes',sum(a['sizes'].values()),'pack',a['pack_halves'])
print('summary', {k:len(x) if isinstance(x,list) else x for k,x in summary.items()})
