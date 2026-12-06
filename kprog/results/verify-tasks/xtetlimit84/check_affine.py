import sys,json,inspect,random
from pathlib import Path
from dataclasses import replace
w=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit84');sys.path[:0]=[str(w/'kprog'),str(w/'kprog/x86/micro-prog')]
import generate_micro_sim_proofs as g
from trusted_service import normalize
p=Path('/workspaces/kprog-raw/xtetlimit81/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX');I,f,end,ro=g.parse_native_linked_program('trusted_x86',p)
orig=g.affine_cursor_loop; captured={}
def wrap(insns,states,**kw):
 fact=orig(insns,states,**kw);captured.update(fact=fact,states=states);return fact
g.affine_cursor_loop=wrap
row=Path('/workspaces/kprog-raw/xtetlimit80/requests.tsv').read_text().splitlines()[0].split('\t');m=normalize(json.loads(Path(row[5]).read_text()))
s=g.render_program('trusted_x86',I,f,kind='raw',exit_addr=end,rodata16=ro,program_section=m['section'],trusted_map_bindings=[dict(native_symbol=a['name'],value_offset=a.get('value_offset')) for a in m['maps']])
print('fact',captured['fact'],'emitted',s.count('__x86_cursor_base'),flush=True)
Path('/workspaces/kprog-raw/xtetlimit84/affine-recognition.json').write_text(json.dumps(captured['fact'],indent=2)+'\n')
assert captured['fact'] is not None
cases=[]
# An otherwise opaque direct call entering the loop must defeat dominance.
outside = next(i for i in I if i.addr < 0x218d and i.mnemonic == 'call')
altered = [replace(i,reloc_symbol=None,reloc_target=None,operands=('21a0 <entry>',)) if i.addr==outside.addr else i for i in I]
assert orig(altered,captured['states'],isa=g) is None
cases.append({'mutation':'direct call into loop','recognized':False})
for pc,changes in [(0x218d,dict(operands=('r12d','0xb'))),(0x237e,dict(operands=('ebx','0x3c'))),(0x21f1,dict(operands=('r15d','[r10+0x10]'))),(0x238a,dict(mnemonic='inc')),(0x2224,dict(reloc_symbol='unknown'))]:
 altered=[replace(i,**changes) if i.addr==pc else i for i in I]
 assert orig(altered,captured['states'],isa=g) is None
 cases.append({'mutation':hex(pc),'recognized':False})
rng=random.Random(84);n=0
for base in [0,999,1000,1001,1023,1024,0xffffffff,0xfffffff0]+[rng.randrange(1<<32) for _ in range(256)]:
 for count_mode in range(3):
  full=base;delta=0
  for j in range(10):
   rebuilt=(base+delta)&0xffffffff;assert rebuilt==full
   for extra in (12,24):
    assert (((full+extra)&0xffffffff)>1000)==(((rebuilt+extra)&0xffffffff)>1000)
   assert (full&1023)==(rebuilt&1023)
   if count_mode==0: continue
   count=7 if count_mode==1 else rng.randrange(1<<32)
   full=(full+12+4*(count&7))&0xffffffff;delta=(delta+12+4*(count&7))&511
   assert delta<=400 and ((base+delta)&0xffffffff)==full
   n+=1
result={'recognition':captured['fact'],'mutations':cases,'modular_steps':n}
Path('/workspaces/kprog-raw/xtetlimit84/affine-tests.json').write_text(json.dumps(result,indent=2)+'\n');print('checks',len(cases),'modular steps',n)
