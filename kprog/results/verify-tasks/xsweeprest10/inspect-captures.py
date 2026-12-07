import sys,json,re
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xsweeprest10/kprog')
import verifier_shaping as v
from call_result_registers import retain_call_results
s=Path('/var/tmp/kprog-tmp/xsweeprest7/retained-intermediates/trusted_x86.bpf.packed.mir').read_text();d=next(x for x in s.split('\n---\n') if 'body:             |' in x)
d,_=v.split_word_lifetime_webs(d,selected_slots=[662])
d,_=v.split_word_lifetime_webs(d,selected_slots=[682])
report={}
def profile(frame,event,arg):
 if event=='return' and frame.f_code.co_name=='retain_call_results':
  report['live_out15']=list(frame.f_locals.get('live_out',{}).get(15,[]))
  report['definitions15']=[(i,frame.f_locals['blocks'][15]['lines'][i].strip()) for i,(_,defs) in enumerate(frame.f_locals['effects'][15]) if 0 in defs]
  report['declared845']=845 in frame.f_locals['declared']
  report['plans']=[dict(block=n,index=i,register=r,slot=s) for (n,i),(r,s) in frame.f_locals.get('plans',{}).items() if n in [15,16,531,532]]
  report['join25']={p:frame.f_locals['outgoing'][p] for p in frame.f_locals['parents'][25]}
  report['states']={n:frame.f_locals.get('incoming',{}).get(n) for n in [15,25,26,531]}
  report['references']={n:[(i,l.strip()) for i,l in enumerate(frame.f_locals['blocks'][n]['lines']) if '%stack.' in l and (' = LDD ' in l or l.lstrip().startswith('STD $r0'))] for n in [15,25,26,531]}
sys.setprofile(profile)
_,changes=retain_call_results(d,v.machine_blocks,v.register_effects)
sys.setprofile(None)
Path('/workspaces/kprog-raw/xsweeprest10/capture-analysis.json').write_text(json.dumps(report,indent=2))
print('live_out15',report['live_out15'],'decl845',report['declared845'],'r0defs',report['definitions15']);print('plans',report['plans']);print('states',report['states']);print('join25',report['join25'])
