import sys,pathlib,importlib,subprocess,json
R=pathlib.Path('/workspaces/kprog-raw/aframe20');W=pathlib.Path('/var/tmp/kprog-worktrees/kprog-aframe20');sys.path.insert(0,str(W/'kprog/arm64/micro-prog'))
d=importlib.import_module('generate_micro_sim_proofs'); a=importlib.import_module('arm64_abi')
proof=next(pathlib.Path('/var/tmp/kprog-tmp/aframe18').glob('*3JT6pR/cache/.build-*/generated/trusted_arm64.proof.o'));text=subprocess.check_output(['aarch64-linux-gnu-objdump','-dr',str(proof)],stdin=subprocess.DEVNULL,text=True)
insns=d.parse_flat_instructions(text);targets=d.indirect_targets(insns)
source=pathlib.Path(a.__file__).read_text().splitlines();watch=next(i+1 for i,l in enumerate(source) if l.strip().startswith('if type(aliases[31]) is int:'))
events=[];seen=set()
class Complete(Exception):pass
def trace(frame,event,arg):
 if frame.f_code.co_filename!=a.__file__:return None
 if event=='line' and frame.f_code.co_name=='collect_layout' and frame.f_lineno==watch:
  l=frame.f_locals;addr=l['addr'];i=l['incoming']
  if addr in {0x794,0x798,0x7ac,0x7b8,0x900,0x904,0x914,0x93c,0x944,0x94c,0x95c,0x998}:
   key=addr,repr(i.aliases[24]),repr(i.aliases[8]),i.ghost[8],repr(i.aliases[2]),i.ghost[2],repr(i.aliases[22])
   if key not in seen:
    seen.add(key);events.append(dict(addr=hex(addr),asm=l['insn'].raw,context=l['context'],before={str(n):dict(alias=repr(i.aliases[n]),ghost=i.ghost[n],constant=i.constants[n]) for n in [0,1,2,8,22,24,31]},after={str(n):dict(alias=repr(l['aliases'][n]),ghost=l['ghost'][n],constant=l['constants'][n]) for n in [0,1,2,8,22,24,31]},pointers=repr(i.pointers),ghost_memory=repr(i.ghost_memory),out_pointers=repr(l['pointers'])))
  if addr==0x998 and i.aliases[2] is None and i.ghost[2]:raise Complete()
 return trace
try:
 sys.settrace(trace);a.collect_layout(insns,targets,d,set(),{})
except Complete:pass
finally:sys.settrace(None)
(R/'payload-flow.json').write_text(json.dumps(events,indent=2)+'\n')
for e in events:print(e['addr'],e['asm'],'x24',e['before']['24'],'x8',e['before']['8'],'->',e['after']['8'])
