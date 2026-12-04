import sys,json,subprocess
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-aframe35');sys.path[:0]=[str(W/'kprog/arm64/micro-prog'),str(W/'kprog')];import generate_micro_sim_proofs as d
R=Path('/workspaces/kprog-raw/aframe36');result={}
for req in ['post-Rs1pDZ','post-TNNfTY']:
 p=next(Path('/workspaces/kprog-raw/aframe32/gen-live-local32').glob('*'+req+'/trusted_arm64.proof.o'))
 ins=d.parse_flat_instructions(subprocess.check_output(['llvm-objdump-18','-dr',str(p)],text=True,stdin=subprocess.DEVNULL));reads=set();acc={};states={};d.collect_layout(ins,d.calls.indirect_targets(ins),d,reads,acc,states);rows=[]
 for i in ins:
  if i.mnemonic not in {'str','stur','stp'} or not i.operands[0].startswith('w'):continue
  a=acc.get(i.addr,{});reg=i.operands[0];n=int(reg[1:]) if reg!='wzr' else None
  sources=[s.maxima[n] if n is not None else 0 for (ctx,pc),s in states.items() if pc==i.addr]
  rows.append(dict(pc=hex(i.addr),asm=i.raw,maxima=sources,writes=sorted(a.get('writes',()),key=str)))
 result[req]=rows
(R/'scalar32-maxima.json').write_text(json.dumps(result,indent=2)+'\n')
for req,rows in result.items():
 print(req,len(rows),'low-word store sites')
 for r in rows:print(r)
