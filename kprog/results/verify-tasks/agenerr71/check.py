from pathlib import Path
from types import SimpleNamespace as S
import sys, importlib.util, json
W=Path('/var/tmp/kprog-worktrees/kprog-agenerr71'); R=Path('/workspaces/kprog-raw/agenerr71')
sys.path.insert(0,str(W/'kprog'))
import verifier_shaping as v
p=W/'kprog/arm64/micro-prog/generate_micro_sim_proofs.py'
sys.path.insert(0,str(p.parent))
spec=importlib.util.spec_from_file_location('arm64_gen_check',p);isa=importlib.util.module_from_spec(spec);sys.modules[spec.name]=isa;spec.loader.exec_module(isa)
def inst(pc,op,*args):return S(addr=pc,mnemonic=op,operands=args,asm='',reloc_symbol=None)
a=[inst(0x3c80,'cbz','w13','0x3cf0'),inst(0x3c84,'mov','x16','xzr'),inst(0x3c88,'sub','w15','w13','#1'),inst(0x3c8c,'cmp','x15','x16'),inst(0x3c90,'b.eq','0x3ce8'),inst(0x3c94,'add','x17','x16','#1'),inst(0x3c98,'ldrb','w18','[x14, x16]'),inst(0x3c9c,'tst','w18','#255'),inst(0x3ca0,'strb','w18','[x19, x16]'),inst(0x3ca4,'mov','x16','x17'),inst(0x3ca8,'b.ne','0x3c8c'),inst(0x3cac,'nop')]
for maximum in [0,1,63,4094]:
 maxima=[None]*31;maxima[13]=maximum+1;lines=[];fused=set()
 assert v.append_bounded_copy(lines,3,fused,isa=isa,insns=a,incoming={0x3c8c,0x3ce8,0x3cf0},headlen_incoming={0x3c8c:{0x3ca8}},all_addrs={i.addr for i in a},source_states={((),0x3c88):S(maxima=maxima)})
 text='\n'.join(lines)
 assert f'bpf_for(__a64_copy_iter, 0, {maximum})' in text
 assert 'if ((__u32)__a64_copy_iter >= __a64_copy_bound) break;' in text
 assert 'asm volatile("%0 |= 0" : "+r"(__a64_copy_bound));' in text
 assert 'goto '+isa.label(0x3cac) in text and 'goto '+isa.label(0x3ce8) in text
(R/'emitted-loop.txt').write_text(text+'\n')
def native(bound,zero):
 dst=bytearray([0xa5])*(bound+1);count=0;nxt=0x9876;byte=0x55
 while True:
  flags=('sub',bound,count)
  if count==bound:return count,nxt,byte,flags,0x3ce8,bytes(dst)
  nxt=count+1;byte=0 if count==zero else count%255+1
  flags=('tst',byte,255);dst[count]=byte;count=nxt
  if not byte:return count,nxt,byte,flags,0x3cac,bytes(dst)
def shaped(bound,zero,maximum):
 dst=bytearray([0xa5])*(bound+1);count=0;nxt=0x9876;byte=0x55
 for it in range(maximum):
  if it>=bound:break
  count=it;flags=('sub',bound,count);nxt=count+1;byte=0 if count==zero else count%255+1
  flags=('tst',byte,255);dst[count]=byte;count=nxt
  if not byte:return count,nxt,byte,flags,0x3cac,bytes(dst)
 count=bound;flags=('sub',bound,bound)
 return count,nxt,byte,flags,0x3ce8,bytes(dst)
cases=0
for maximum in [0,1,3,7,15,31,63]:
 for bound in range(maximum+1):
  for zero in [-1,*range(bound)]:
   assert native(bound,zero)==shaped(bound,zero,maximum);cases+=1
for maximum in [255,4094]:
 for bound in [0,1,maximum-1,maximum]:
  for zero in [-1,0,1,max(0,bound-1)]:
   assert native(bound,zero)==shaped(bound,zero,maximum);cases+=1
result=dict(status='passed',emitter_maxima=4,native_exit_and_register_cases=cases,checked=['copied bytes','counter','next register','last byte','flags','exit PC'])
(R/'check.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
