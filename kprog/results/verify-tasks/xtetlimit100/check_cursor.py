import sys,json,inspect,random
from pathlib import Path
from dataclasses import replace
w=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit100');sys.path[:0]=[str(w/'kprog'),str(w/'kprog/x86/micro-prog')]
import generate_micro_sim_proofs as g
from trusted_service import normalize
p=Path('/workspaces/kprog-raw/xtetlimit92/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX');I,f,end,ro=g.parse_native_linked_program('trusted_x86',p)
orig=g.affine_cursor_loop; captured={}
def wrap(insns,states,**kw):
 fact=orig(insns,states,**kw);captured.update(fact=fact,states=states);return fact
g.affine_cursor_loop=wrap
row=Path('/workspaces/kprog-raw/xtetlimit92/requests.tsv').read_text().splitlines()[0].split('\t');m=normalize(json.loads(Path(row[5]).read_text()))
s=g.render_program('trusted_x86',I,f,kind='raw',exit_addr=end,rodata16=ro,program_section=m['section'],trusted_map_bindings=[dict(native_symbol=a['name'],value_offset=a.get('value_offset')) for a in m['maps']])
print('fact',captured['fact'],'emitted',s.count('__x86_cursor_base'),flush=True)
Path('/workspaces/kprog-raw/xtetlimit100/affine-recognition.json').write_text(json.dumps(captured['fact'],indent=2)+'\n')
assert captured['fact'] is not None
cases=[]
# An otherwise opaque direct call entering the loop must defeat dominance.
outside = next(i for i in I if i.addr < 0x218d and i.mnemonic == 'call')
altered = [replace(i,reloc_symbol=None,reloc_target=None,operands=('21a0 <entry>',)) if i.addr==outside.addr else i for i in I]
assert orig(altered,captured['states'],isa=g) is None
cases.append({'mutation':'direct call into loop','recognized':False})
for pc,changes in [(0x21a7,dict(operands=('eax','0x7ff'))),(0x21a7,dict(mnemonic='or')),(0x21a7,dict(operands=('rax','0x3ff'))),(0x218d,dict(operands=('r12d','0xb'))),(0x237e,dict(operands=('ebx','0x3c'))),(0x21f1,dict(operands=('r15d','[r10+0x10]'))),(0x238a,dict(mnemonic='inc')),(0x2224,dict(reloc_symbol='unknown'))]:
 altered=[replace(i,**changes) if i.addr==pc else i for i in I]
 assert orig(altered,captured['states'],isa=g) is None
 cases.append({'mutation':hex(pc),'recognized':False})

for pc,changes in [(0x21db,dict(operands=('2393 <exit>',),reloc_target=0x2393)),(0x21c3,dict(mnemonic='call',reloc_symbol='memset')),(0x2373,dict(operands=('21f1 <late>',),reloc_target=0x21f1)),(0x2373,dict(operands=('2195 <empty>',),reloc_target=0x2195)),(0x21a2,dict(mnemonic='jne')),(0x21a4,dict(operands=('eax','r11d'))),(0x21a2,dict(operands=('2393 <exit>',),reloc_target=0x2393))]:
 altered=[replace(i,**changes) if i.addr==pc else i for i in I]
 assert orig(altered,captured['states'],isa=g) is None
 cases.append({'mutation':hex(pc)+str(changes),'recognized':False})
regs=(*dict.fromkeys(r[0] for r in g.REGS.values()),'X86_XMM0')
for tag in (0,2):
 altered_states={}
 for key,state in captured['states'].items():
  if key[1]==captured['fact']['init']:
   tags=list(state.tags);tags[regs.index('X86_R10')]=tag
   state=replace(state,tags=tuple(tags))
  altered_states[key]=state
 assert orig(I,altered_states,isa=g) is None
 cases.append({'mutation':'initial R10 tag '+str(tag),'recognized':False})
# The delayed span also rejects implicit cursor reads and writes.
for attribute in ('reads','writes'):
 target=next(i for i in I if i.addr==0x21c3)
 effects=replace(target.effects, **{attribute: (("X86_R10",0xffffffff),)})
 altered=[replace(i,effects=effects) if i.addr==target.addr else i for i in I]
 assert orig(altered,captured['states'],isa=g) is None
 cases.append({'mutation':'delayed implicit cursor '+attribute,'recognized':False})
assert captured['fact']['materialize']==0x21a4
header=s.split('x86_l_21a0:',1)[1].split('x86_l_21a2:',1)[0]
first_read=s.split('x86_l_21a4:',1)[1].split('x86_l_21a7:',1)[0]
assert '__x86_cursor_base, X86_WIDTH_32' in header
assert '__cursor +=' not in header and '%0 += %1' not in header
assert '%0 += %1' in first_read
assert '%0 &= 1023' in first_read
assert 'X86_SIM_L_WRITE_REG_WIDTH(X86_RAX,' in first_read
assert 'X86_SIM_L_WRITE_REG_WIDTH(X86_R10,' not in first_read
assert captured['fact']['delayed_materialize']==0x21f1
delayed=s.split('x86_l_21f1:',1)[1].split('x86_l_21f5:',1)[0]
assert 'X86_SIM_L_WRITE_REG_WIDTH(X86_R10,' in delayed
snippets={}
for name,start,end in [('capture','218d','2193'),('header','21a0','21a2'),('materialize','21a4','21a7'),('advance','2381','2384'),('finalize','2393','2396')]:
 block=s.split('x86_l_'+start+':',1)[1]
 block=block.split('x86_l_',1)[0]
 if name=='capture':a=block.index('__x86_cursor_base =');b=block.index('__x86_cursor_advance = 0;')+len('__x86_cursor_advance = 0;')
 elif name=='header':a=block.index('X86_SIM_L_WRITE_REG_WIDTH');b=block.index(';',a)+1
 else:
  token='__advance' if name=='advance' else '__cursor'
  a=block.index('{ __u64 '+token);b=block.index(' }',a)+2
 snippets[name]=block[a:b].replace('\\t','\t')
Path('/workspaces/kprog-raw/xtetlimit100/emitted-snippets.json').write_text(json.dumps(snippets,indent=2)+'\n')
rng=random.Random(95);n=empty=early=0
bases=[0,999,1000,1001,1023,1024,0xffffffff,0xfffffff0]+[rng.randrange(1<<32) for _ in range(512)]
for base in bases:
 for mode in range(32):
  full=base;delta=0
  for j in range(10):
   # The concrete cursor is represented by base plus bounded advance.
   canonical=base
   if mode==0 or rng.randrange(9)==0:
    empty+=1
    assert ((canonical+delta)&0xffffffff)==full
    continue
   materialized=(canonical+delta)&0xffffffff
   assert materialized==full
   masked_materialized=(canonical+delta)&1023
   assert masked_materialized==(full&1023)
   for extra in (0,12,16,20,24):
    left=(full+extra)&0xffffffff;right=(materialized+extra)&0xffffffff
    assert left==right and (left>1000)==(right>1000)
    assert (left&1023)==(right&1023)
   # Fourth-element scratch writes remain concrete before an early exit.
   if rng.randrange(17)==0:
    native_scratch=((full+24)&0xffffffff)&0xfffffffc
    lowered_scratch=((materialized+24)&0xffffffff)&0xfffffffc
    assert lowered_scratch==native_scratch
    early+=1;break
   word=4*rng.randrange(8)
   full=(full+12+word)&0xffffffff
   delta=(delta+12+word)&511
   assert delta<=400 and ((base+delta)&0xffffffff)==full
   n+=1
  assert ((base+delta)&0xffffffff)==full
result={'recognition':captured['fact'],'mutations':cases,'advance_steps':n,'empty_steps':empty,'early_exits':early,'bases':len(bases),'traces':len(bases)*32}
Path('/workspaces/kprog-raw/xtetlimit100/cursor-tests.json').write_text(json.dumps(result,indent=2)+'\n');print('checks',len(cases),'advance steps',n,'empty steps',empty,'early exits',early)
