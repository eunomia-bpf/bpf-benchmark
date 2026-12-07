import importlib.util,sys,json,bisect,re
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper193');R=Path('/workspaces/kprog-raw/copyhelper193')
sys.path[:0]=[str(W/'kprog'),str(W/'kprog/x86/micro-prog')]
spec=importlib.util.spec_from_file_location('render_isa',W/'kprog/x86/micro-prog/generate_micro_sim_proofs.py');g=importlib.util.module_from_spec(spec);sys.modules[spec.name]=g;spec.loader.exec_module(g)
D=Path('/workspaces/kprog-raw/copyhelper182/gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp')
insns,functions,end,rodata=g.parse_native_linked_program('trusted_x86',D)
a=json.loads((D/'artifacts.json').read_text())
original=g.x86_residual_copy_indices
checks=[]
import dataclasses
def record(*args,**kwargs):
 result=original(*args,**kwargs)
 copies=args[1]
 data=[]
 for w,index,counter,mask in copies.values():
  if w[0].addr < 0x1300:
   data.append(dict(index=index,counter=counter,mask=mask,window=[dict(P=hex(i.addr),op=i.mnemonic,args=i.operands) for i in w]))
 (R/'leading-copy-facts.json').write_text(json.dumps(data,indent=2)+'\n')
 (R/'residual-proofs.json').write_text(json.dumps({hex(k):v for k,v in result.items()},indent=2)+'\n')
 return result
g.x86_residual_copy_indices=record
endpoint_original=g.x86_copy_endpoint_transport
def endpoint_record(*args,**kwargs):
 result=endpoint_original(*args,**kwargs)

 import dataclasses
 tests=[]
 for pc,operands,target in [(0x1250,('eax','edx'),0x1252),(0x1236,('edx','eax'),0x1238),(0x1222,('edx','eax'),0x1224)]:
  native=[dataclasses.replace(i,operands=operands) if i.addr==pc else i for i in args[0]]
  changed=endpoint_original(native,*args[1:],**kwargs)
  assert target not in changed or 'index_from_remaining' not in changed[target],hex(pc)
  tests.append(dict(case='different native index source',P=hex(pc),target=hex(target),reconstruction=False))
 for pc,fact in result.items():
  if 'index_from_remaining' not in fact:continue
  width=fact.get('width',8)//8
  checked=0
  for remaining in range(4097):
   count=(4096-remaining)&4095
   if not count & width:continue
   index=(count&~(width-1))-width
   expected=fact['endpoint']-((-remaining)&fact.get('residue_mask',0))-remaining
   assert index==expected and 0<=index<=fact['index_bound'],(pc,remaining,index,expected)
   projection=(1 << fact['index_bound'].bit_length())-1
   assert (expected & projection)==index,(pc,remaining,index,projection)
   checked+=1
  tests.append(dict(case='native residual index equality',P=hex(pc),checked=checked))
 (R/'proof-tests.json').write_text(json.dumps(tests,indent=2)+'\n')
 (R/'endpoint-proofs.json').write_text(json.dumps({hex(k):{a:b for a,b in v.items() if a != 'body'} for k,v in result.items()},indent=2)+'\n')
 return result
g.x86_copy_endpoint_transport=endpoint_record
destination_original=g.x86_copy_destination_reloads
def destination_record(*args,**kwargs):
 result=destination_original(*args,**kwargs)
 (R/'destination-proofs.json').write_text(json.dumps({hex(k):v for k,v in result.items()},indent=2)+'\n')
 assert all(result[pc]['initializer']==0x314 for pc in (0x10ca,0x10fb))
 altered=[dataclasses.replace(i,operands=('DWORD PTR [rsp+0x10]','edx')) if i.addr==0x314 else i for i in args[0]]
 rejected=destination_original(altered,*args[1:],**kwargs)
 assert not ({0x10ca,0x10fb}&set(rejected))
 (R/'destination-tests.json').write_text(json.dumps(dict(reloads=['0x10ca','0x10fb'],initializer='0x314',slot=-280,partial_initializer_rejected=True),indent=2)+'\n')
 return result
g.x86_copy_destination_reloads=destination_record
text=g.render_program('trusted_x86',insns,functions,kind='raw',exit_addr=end,rodata16=rodata,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in a['maps']],kernel_functions={})
S=Path('/var/tmp/kprog-tmp/copyhelper193');S.mkdir(parents=True,exist_ok=True);(S/'attribution.bpf.c').write_text(text)

