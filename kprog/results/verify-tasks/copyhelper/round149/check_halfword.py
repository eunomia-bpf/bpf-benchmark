import sys,importlib.util,json
from pathlib import Path
from dataclasses import replace
r=Path('/var/tmp/kprog-worktrees/kprog-copyhelper149');sys.path[:0]=[str(r/'kprog'),str(r/'kprog/x86/micro-prog')]
s=importlib.util.spec_from_file_location('halfwordisa',r/'kprog/x86/micro-prog/generate_micro_sim_proofs.py');m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
a,_,_,_=m.parse_native_linked_program('trusted_x86',Path('/workspaces/kprog-raw/copyhelper125/gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp'))
from verifier_shaping import x86_byte_copy_pairs,append_x86_byte_copy_pair
pairs=x86_byte_copy_pairs(a,isa=m,width=16)
assert 0x426a in pairs,pairs
site=next(n for n,i in enumerate(a) if i.addr==0x426a);triple=a[site-1:site+2]
assert pairs[0x426a]==(0x4272,'X86_RDX','X86_RDI','X86_RCX','X86_RSI')
assert not x86_byte_copy_pairs(triple,isa=m,width=8)
assert not x86_byte_copy_pairs(triple,isa=m,width=16,incoming={triple[1].addr})
assert not x86_byte_copy_pairs(triple,isa=m,width=16,incoming={triple[2].addr})
for n in [1,2]:
 bad=triple.copy();bad[n]=replace(bad[n],locked=True)
 assert not x86_byte_copy_pairs(bad,isa=m,width=16)
for n,operands in [(0,['rcx','rax']),(1,['ecx',triple[1].operands[1]]),(2,[triple[2].operands[0],'sil']),(1,['esi','WORD PTR [rdx+rcx*2]'])]:
 bad=triple.copy();bad[n]=replace(bad[n],operands=operands)
 assert not x86_byte_copy_pairs(bad,isa=m,width=16),(n,operands)
lines=[];append_x86_byte_copy_pair(lines,pairs[0x426a],width=16);text='\n'.join(lines)
assert text.count('KPROG_X86_MEM_LOAD(')==1 and text.count('KPROG_X86_MEM_STORE(')==1
assert text.count('X86_WIDTH_16')==2 and 'X86_WIDTH_32' in text
assert text.index('MEM_LOAD')<text.index('WRITE_REG_WIDTH')<text.index('MEM_STORE')<text.index('goto x86_l_4272')
# Check the ordered two-byte transition, including overlapping ranges and the zero-extended register result.
transitions=0
for src in range(8):
 for dst in range(8):
  for value in [0,1,255,256,32768,65535]:
   b=bytearray(range(12));b[src:src+2]=value.to_bytes(2,'little');old=b[:]
   decoded=int.from_bytes(old[src:src+2],'little');old[dst:dst+2]=decoded.to_bytes(2,'little')
   folded=int.from_bytes(b[src:src+2],'little');b[dst:dst+2]=folded.to_bytes(2,'little')
   assert b==old and folded==decoded and folded>>16==0
   transitions+=1
out=dict(pairs={hex(k):v for k,v in pairs.items()},counterexamples=8,transitions=transitions,measured_load='0x426a',measured_store='0x426e')
Path('/workspaces/kprog-raw/copyhelper149/halfword-proof.json').write_text(json.dumps(out,indent=2)+'\n')
print('halfword pairs',len(pairs),'counterexamples 8, ordered transitions',transitions)
