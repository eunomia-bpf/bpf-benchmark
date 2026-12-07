import concurrent.futures as cf,json,subprocess
from pathlib import Path
R=Path('/workspaces/kprog-raw/vfhist3');a=json.loads((R/'inventory.json').read_text());(R/'contexts-retained').mkdir(exist_ok=True)
def one(x):
 obs=x['indexed_acceptances'] or ([x['latest_indexed']] if x['latest_indexed'] else [])
 if not obs:return x['key'],{'status':'no-index-row'}
 o=max(obs,key=lambda q:q['time']);ctx=R/'contexts-retained'/f"{x['key']}.json";ctx.write_text(o['context'])
 p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','lookup',o['object'],str(ctx)],stdin=subprocess.DEVNULL,text=True,capture_output=True)
 try:v=json.loads(p.stdout);v.pop('context',None)
 except ValueError:v={'stdout':p.stdout[:500]}
 return x['key'],dict(exit=p.returncode,result=v,stderr=p.stderr[:500],object=o['object'],context=str(ctx))
with cf.ThreadPoolExecutor(6) as pool:out=dict(pool.map(one,a))
(R/'retained-lookups.json').write_text(json.dumps(out,indent=2));print('lookups',len(out),'exits',{n:sum(x.get('exit')==n for x in out.values()) for n in [0,1,2]})
