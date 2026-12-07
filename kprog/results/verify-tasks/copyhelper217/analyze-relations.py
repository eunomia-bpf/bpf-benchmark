import sys,json
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-copyhelper217');sys.path[:0]=[str(w/'kprog'),str(w/'kprog/x86/micro-prog')]
import generate_micro_sim_proofs as g
r=Path('/workspaces/kprog-raw/copyhelper217')
ins,sub,end,ro=g.parse_native_linked_program('trusted_x86',Path('/workspaces/kprog-raw/copyhelper216/gen-v2/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp'))
original=g.x86_bounded_pair_reloads
class Done(Exception):pass
def capture(*args,**kwargs):
 facts=original(*args,**kwargs)
 (r/'bounded-pair-facts.json').write_text(json.dumps(facts,indent=2,default=str)+'\n')
 print('bounded pair targets', [hex(k) for k in facts])
 return facts
g.x86_bounded_pair_reloads=capture
original_intervals=g.x86_native_copy_source_intervals
def capture_intervals(*args,**kwargs):
 import linecache
 traces=[]
 def trace(frame,event,arg):
  if frame.f_code.co_name=='x86_native_copy_source_intervals' and event=='line':
   line=linecache.getline(frame.f_code.co_filename,frame.f_lineno)
   if 'good = False' in line:
    traces.append(dict(line=frame.f_lineno,code=line.strip(),locals={k:str(v)[:700] for k,v in frame.f_locals.items() if k in {'head','pc','root','parent','remaining','regs','good','cases','region'}}))
  return trace
 sys.settrace(trace)
 try:facts=original_intervals(*args,**kwargs)
 finally:sys.settrace(None)
 (r/'proof-trace.json').write_text(json.dumps(traces,indent=2)+'\n')
 (r/'source-interval-facts.json').write_text(json.dumps(facts,indent=2)+'\n')
 print('source intervals',facts)
 raise Done()
g.x86_native_copy_source_intervals=capture_intervals
try:g.render_program('trusted_x86',ins,sub,kind='raw',exit_addr=end,rodata16=ro,program_section='kprobe/trusted')
except Done:pass
