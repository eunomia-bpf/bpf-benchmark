import sys,pickle,json,time
from pathlib import Path
root=Path('/var/tmp/kprog-worktrees/kprog-copyhelper68');sys.path.insert(0,str(root/'kprog/x86'));import trusted_specializer as t
sys.path.insert(0,str(root/'kprog'));import verifier_shaping as v
g=t.gen;body,states=pickle.loads(Path('/workspaces/kprog-raw/copyhelper66/snapshots.pkl').read_bytes())
_,functions,_,_=g.parse_native_linked_program('trusted_x86',Path('/workspaces/kprog-raw/copyhelper62/gen-x86/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp'))
start=time.time();returns={};queries=[]
def trace(frame,event,arg):
 if event=='return' and frame.f_code.co_name in {'callback_disjoint','helper_disjoint','nonstack'}:
  name=frame.f_code.co_name;returns[name+':'+str(bool(arg))]=returns.get(name+':'+str(bool(arg)),0)+1
  if not arg and name=='callback_disjoint':queries.append({'pc':hex(frame.f_locals['pc']),'slot':frame.f_locals['slot'],'line':frame.f_lineno,'origin':str(frame.f_locals.get('destinations')),'writes':str(frame.f_locals.get('writes')),'kind':str(frame.f_locals.get('kind')),'roots':str(frame.f_locals.get('roots'))})
 return trace
sys.settrace(trace)
bounds=v.x86_stack_reload_bounds(body,states,isa=g,subfunctions=functions)
sys.settrace(None)
out=dict(bounds={hex(k):n for k,n in bounds.items()},target=bounds.get(0x4762),seconds=round(time.time()-start,2),returns=returns,callback_failures=queries)
Path('/workspaces/kprog-raw/copyhelper68/probe.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items() if k!='callback_failures'}));print(json.dumps([{k:v for k,v in x.items() if k!='writes'} for x in queries if x['pc']=='0x1089']))
