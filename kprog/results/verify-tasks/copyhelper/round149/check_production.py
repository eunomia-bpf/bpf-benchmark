import sys,importlib.util,pickle,json
from pathlib import Path
r=Path(sys.argv[1] if len(sys.argv)>1 else '/var/tmp/kprog-worktrees/kprog-copyhelper149');sys.path[:0]=[str(r/'kprog'),str(r/'kprog/x86/micro-prog')]
s=importlib.util.spec_from_file_location('cursorcheck',r/'kprog/x86/micro-prog/generate_micro_sim_proofs.py');isa=importlib.util.module_from_spec(s);sys.modules[s.name]=isa;s.loader.exec_module(isa)
insns,functions,end,_=isa.parse_native_linked_program('trusted_x86',Path('/workspaces/kprog-raw/copyhelper125/gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp'))
states={};edges=set();isa.check_definedness([*insns,*(i for b in functions.values() for i in b)],{},end,isa,packet_abi=False,incoming_states=states,cfg_edges=edges)
from verifier_shaping import x86_stack_reload_bounds,x86_cursor_reconstruction,x86_scalar_progress_adds,append_x86_scalar_progress_add
provenance=[]
def capture(frame,event,result):
 if event=='return' and frame.f_code.co_qualname.startswith('x86_stack_reload_bounds.') and frame.f_code.co_name in {'nonstack','helper_disjoint','callback_disjoint','location'}:
  local=frame.f_locals
  provenance.append(dict(proof=frame.f_code.co_name,pc=hex(local.get('pc',local.get('i').addr if local.get('i') else 0)),location=str(local.get('reg',local.get('slot',local.get('operand','')))),result=str(result),steps=[(hex(pc),str(reg)) for pc,reg in local.get('seen',[]) if isinstance(pc,int)],roots=str(local.get('roots',''))))
sys.setprofile(capture)
facts=set();mem={};x86_stack_reload_bounds(insns,states,isa=isa,subfunctions=functions.values(),count_disjoint=facts,scalar_memory=mem)
c=x86_cursor_reconstruction(insns,states,edges,facts,isa=isa);e={}
cmps={};loads={};tests={}
a=x86_scalar_progress_adds(insns,states,edges,facts,mem,{v['progress'] for v in c.values()},isa=isa,evidence=e,comparisons=cmps,loads=loads,tests=tests)
print('loads',[(hex(k),v) for k,v in sorted(loads.items())]); assert loads.get(0x478d)==-264
print('comparisons',[(hex(k),v) for k,v in sorted(cmps.items())]); assert cmps.get(0x46f0)==-264
Path('/workspaces/kprog-raw/copyhelper149/comparison-proof.json').write_text(json.dumps({hex(k):v for k,v in cmps.items()},indent=2)+'\n')
assert set(a)=={0x4284,0x446f,0x4644,0x47d5},list(map(hex,a))
for pc,i in a.items():
 lines=[];append_x86_scalar_progress_add(lines,i,isa=isa);print(hex(pc),'emitted',len(lines),'lines')
sys.setprofile(None)
Path('/workspaces/kprog-raw/copyhelper149/memory-provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
Path('/workspaces/kprog-raw/copyhelper149/scalar-proof.json').write_text(json.dumps(e,indent=2)+'\n')
print('proof nodes',len(e['graph']),'open',sum(bool(n.get('errors')) for n in e['graph'].values()),'pending',e['pending'])
from dataclasses import replace
old=next(i for i in insns if i.addr==0x18)
changed=replace(old,operands=[old.operands[0],'rsp'],raw='mov QWORD PTR [rsp+0xc0],rsp')
counter=[changed if i.addr==0x18 else i for i in insns]
negative_cmps={}
negative=x86_scalar_progress_adds(counter,states,edges,facts,mem,{v['progress'] for v in c.values()},isa=isa,comparisons=negative_cmps)

assert not negative,negative
print('tagged-spill counterexample retained all four decoded ADDs')

following=next(i for i in insns if i.addr==0x4287)
recovery=replace(following,operands=['QWORD PTR [rax+0x28]',following.operands[1]],raw='cmp QWORD PTR [rax+0x28],0')
mutated=[recovery if i.addr==0x4287 else i for i in insns]
negative=x86_scalar_progress_adds(mutated,states,edges,facts,mem,{v['progress'] for v in c.values()},isa=isa)
assert 0x4284 not in negative
print('CMP with scalar-read recovery retains preceding decoded ADD')
from types import SimpleNamespace
ri={r:n for n,r in enumerate(dict.fromkeys(x[0] for x in isa.REGS.values()))}
entry=SimpleNamespace(addr=0,raw='nop',mnemonic='nop',operands=[],reloc_symbol=None,effects=SimpleNamespace(writes=[],flags_read=0,flags_written=0))
addition=replace(a[0x4284],addr=4)
comparison=replace(following,addr=8)
tags=[1]*len(ri);tags[ri['X86_R14']]=2
initial=SimpleNamespace(tags=tags,aliases=[False]*len(ri),constants=[None]*len(ri),cell_tags={})
ss={((),pc):initial for pc in [0,4,8]};ee={(0,4),(4,8)}
mm={'location':lambda i,op:None,'callback_disjoint':lambda pc,slot:False}
assert not x86_scalar_progress_adds([entry,addition,comparison],ss,ee,set(),mm,{'X86_R13'},isa=isa)
tags[ri['X86_R14']]=1
assert 4 in x86_scalar_progress_adds([entry,addition,comparison],ss,ee,set(),mm,{'X86_R13'},isa=isa)
print('entry ABI-tag input retained; scalar-tag input specialized')

word_store=next(i for i in insns if i.addr==0x46a1)
assert word_store.mnemonic=='mov' and isa.is_mem(word_store.operands[0]),word_store
tagged=replace(word_store,operands=[word_store.operands[0],'rsp'],raw='mov QWORD PTR [rsp+0x20],rsp')
counter=[tagged if i.addr==0x46a1 else i for i in insns]
negative_cmps={}
x86_scalar_progress_adds(counter,states,edges,facts,mem,{v['progress'] for v in c.values()},isa=isa,comparisons=negative_cmps)
assert 0x46f0 not in negative_cmps,negative_cmps
print('stack-tagged private-word store retains decoded CMP at P0x46f0')
from verifier_shaping import append_x86_scalar_progress_cmp
lines=[];append_x86_scalar_progress_cmp(lines,next(i for i in insns if i.addr==0x46f0),cmps[0x46f0],isa=isa)
Path('/workspaces/kprog-raw/copyhelper149/cmp-body.c').write_text('\n'.join(lines)+'\n')

negative_loads={}
x86_scalar_progress_adds(counter,states,edges,facts,mem,{v['progress'] for v in c.values()},isa=isa,loads=negative_loads)
assert 0x478d not in negative_loads,negative_loads
print('stack-tagged store retains decoded load at P0x478d')
from verifier_shaping import append_x86_scalar_progress_load
lines=[];append_x86_scalar_progress_load(lines,next(i for i in insns if i.addr==0x478d),loads[0x478d],isa=isa)
Path('/workspaces/kprog-raw/copyhelper149/load-body.c').write_text('\n'.join(lines)+'\n')
assert set(loads)=={0x4406,0x45de,0x478d},loads
helper=next(i for i in insns if i.addr==0x4792)
other=replace(helper,reloc_symbol='unresolved_helper')
negative_loads={}
x86_scalar_progress_adds([other if i.addr==helper.addr else i for i in insns],states,edges,facts,mem,{v['progress'] for v in c.values()},isa=isa,loads=negative_loads)
assert 0x478d not in negative_loads
negative_loads={}
x86_scalar_progress_adds(insns,states,edges,facts,mem,{v['progress'] for v in c.values()},isa=isa,incoming={0x478d},loads=negative_loads)
assert 0x478d not in negative_loads
print('unmatched helper and external entry retain decoded size load')
Path('/workspaces/kprog-raw/copyhelper149/loads-proof.json').write_text(json.dumps({hex(k):v for k,v in loads.items()},indent=2)+'\n')

from verifier_shaping import x86_private_word_promotions
pe={}
capture,promoted=x86_private_word_promotions(insns,states,edges,cmps,loads,facts,mem,isa=isa,evidence=pe)
assert set(promoted)==set(loads),(capture,promoted)
assert set(capture)==set(cmps),capture
print('promoted', [hex(pc) for pc in promoted], 'captured',len(capture))
Path('/workspaces/kprog-raw/copyhelper149/promotion-proof.json').write_text(json.dumps(pe,indent=2)+'\n')
for pc in promoted:
 assert x86_private_word_promotions(insns,states,edges,cmps,{pc:loads[pc]},facts,mem,isa=isa,incoming={pc})==({}, {})
print('external reload entries retain memory reads')
original=next(i for i in insns if i.addr==0x4725)
for name,changed in [
 ('overlap',replace(original,mnemonic='mov',operands=['QWORD PTR [rsp+0x20]','rax'])),
 ('partial-overlap',replace(original,mnemonic='mov',operands=['BYTE PTR [rsp+0x21]','al'])),
 ('unknown-alias',replace(original,mnemonic='mov',operands=['QWORD PTR [rax]','rcx'])),
 ('call',replace(original,mnemonic='call',operands=['0x9999'],reloc_symbol='unresolved_helper')),
 ('sp-change',replace(original,effects=SimpleNamespace(writes=[('X86_RSP',64)])))]:
 changed_insns=[changed if i.addr==original.addr else i for i in insns]
 _,negative=x86_private_word_promotions(changed_insns,states,edges,cmps,loads,set(),mem,isa=isa)
 assert 0x478d not in negative,(name,negative)
 print(name,'retains memory reload')
# No all-path initialization source means there is no reusable word value.
rootstores={0x46a1,0x46c5,0x470c}
changed_insns=[replace(i,mnemonic='nop',operands=[]) if i.addr in rootstores else i for i in insns]
_,negative=x86_private_word_promotions(changed_insns,states,edges,cmps,loads,facts,mem,isa=isa)
assert 0x478d not in negative,negative
print('missing initializing stores retain memory reload')

assert tests.get(0x43c1)==-264,tests
Path('/workspaces/kprog-raw/copyhelper149/tests-proof.json').write_text(json.dumps({hex(k):v for k,v in tests.items()},indent=2)+'\n')
print('proved scalar TEST sites',len(tests),'target P0x43c1')
from verifier_shaping import append_x86_scalar_progress_test
site=next(i for i in insns if i.addr==0x43c1)
body=[];append_x86_scalar_progress_test(body,site,tests[site.addr],isa=isa)
Path('/workspaces/kprog-raw/copyhelper149/test-body.c').write_text('\n'.join(body)+'\n')
assert 'X86_SIM_L_SET_LOGIC_FLAGS(lhs & rhs, X86_WIDTH_8)' in '\n'.join(body)
for label,counter in [('tagged-initial-store',[replace(i,operands=[i.operands[0],'rsp'],raw='mov QWORD PTR [rsp+0xc0],rsp') if i.addr==0x18 else i for i in insns]),('external-entry',insns)]:
 negative={}
 x86_scalar_progress_adds(counter,states,edges,facts,mem,{v['progress'] for v in c.values()},isa=isa,tests=negative,incoming={0x43c1} if label=='external-entry' else ())
 assert 0x43c1 not in negative,(label,negative)
print('TEST tagged initial store and external entry retain decoded operations')

from verifier_shaping import x86_strided_copy_loops,x86_residual_copy_indices,append_x86_residual_index
bounds=x86_stack_reload_bounds(insns,states,isa=isa,subfunctions=functions.values(),count_disjoint=facts,scalar_memory=mem)
copies=x86_strided_copy_loops(insns,bounds,isa=isa)
residual=x86_residual_copy_indices(insns,copies,facts,isa=isa)
rl={};e2={}
x86_scalar_progress_adds(insns,states,edges,facts,mem,{v['progress'] for v in c.values()},isa=isa,residual_indices=residual,residual_loads=rl,evidence=e2)
print('residual candidates',[(hex(k),v) for k,v in residual.items()])
print('residual scalar loads',[(hex(k),v) for k,v in rl.items()])
assert set(rl)=={0x4466,0x4440,0x4452,0x463b,0x4617,0x4628,0x47cc,0x47a6,0x47b8}
assert rl[0x4466]==-264 and rl[0x463b]==-296
Path('/workspaces/kprog-raw/copyhelper149/residual-proof.json').write_text(json.dumps(e2,indent=2)+'\n')
Path('/workspaces/kprog-raw/copyhelper149/residual-facts.json').write_text(json.dumps({hex(k):dict(fact=residual[k],offset=v,native=next(i.raw for i in insns if i.addr==k)) for k,v in rl.items()},indent=2)+'\n')
neg={}
tagged_initial=[replace(i,operands=[i.operands[0],'rsp'],raw='mov QWORD PTR [rsp+0xc0],rsp') if i.addr==0x18 else i for i in insns]
x86_scalar_progress_adds(tagged_initial,states,edges,facts,mem,{v['progress'] for v in c.values()},isa=isa,residual_indices=residual,residual_loads=neg)
assert 0x4466 not in neg,neg
print('tagged private-word store retains residual decoded read')
for pc,offset in rl.items():
 lines=[];append_x86_residual_index(lines,residual[pc],isa=isa,scalar_offset=offset)
 assert f'X86_SIM_L_STACK_READ({offset}, X86_WIDTH_32)' in '\n'.join(lines)
 assert 'READ_MEM_VALUE' not in '\n'.join(lines)
 lines=[];append_x86_residual_index(lines,residual[pc],isa=isa)
 assert 'READ_MEM_VALUE' in '\n'.join(lines)
print('scalar proof and decoded fallback emission pass')

for label, mutated in [('tagged-initial',tagged_initial), ('external-entry',insns)]:
 neg={}
 x86_scalar_progress_adds(mutated,states,edges,facts,mem,{v['progress'] for v in c.values()},isa=isa,residual_indices=residual,residual_loads=neg,incoming={0x4466} if label=='external-entry' else ())
 assert 0x4466 not in neg,(label,neg)
print('residual tagged store and external entry counterexamples pass')

pe2={}
captures2,promoted2=x86_private_word_promotions(insns,states,edges,cmps,{**loads,**rl},facts,mem,isa=isa,evidence=pe2)
assert set(rl) <= set(promoted2), (rl,promoted2)
Path('/workspaces/kprog-raw/copyhelper149/residual-promotions.json').write_text(json.dumps(pe2,indent=2)+'\n')
for pc,offset in rl.items():
 lines=[];append_x86_residual_index(lines,residual[pc],isa=isa,scalar_offset=offset,promoted=promoted2[pc])
 assert f'(__u32){promoted2[pc]}' in '\n'.join(lines)
 assert 'STACK_READ' not in '\n'.join(lines)
 for entry in [pc, *(int(x,16) for x in pe2[hex(pc)]['comparisons'])]:
  _,neg=x86_private_word_promotions(insns,states,edges,cmps,{pc:offset},facts,mem,isa=isa,incoming={entry})
  assert pc not in neg,(hex(pc),hex(entry),neg)
print('residual promotions',len(rl),'external entries preserve reloads')

# A byte-preserving cycle carries a definition; a bypass entry does not.
def node(pc,mnemonic='nop',operands=()):
 return SimpleNamespace(addr=pc,mnemonic=mnemonic,operands=list(operands),effects=SimpleNamespace(writes=[]))
nodes=[node(0,'mov',['QWORD PTR [rsp]','rax']),node(4,'cmp',['QWORD PTR [rsp]','1']),node(8),node(12),node(16),node(20)]
aliases=[False]*len(ri);aliases[ri['X86_RSP']]=0
state=SimpleNamespace(aliases=aliases,constants=[None]*len(ri))
ss={((),i.addr):state for i in nodes};ee={(0,4),(4,8),(8,12),(12,8),(12,16)}
mm={'location':lambda i,op:None}
def promote(nn=nodes,edges=ee,incoming=()):
 return x86_private_word_promotions(nn,ss,edges,{4:0},{16:0},set(),mm,isa=isa,incoming=incoming)[1]
assert 16 in promote()
assert not promote(edges=ee|{(20,12)})
assert not promote(incoming={8})
for operands in [['QWORD PTR [rax]','rcx'],['BYTE PTR [rsp+1]','cl']]:
 assert not promote(nn=[node(8,'mov',operands) if i.addr==8 else i for i in nodes])
assert not promote(nn=[node(0) if i.addr==0 else i for i in nodes])
assert not promote(nn=[node(8,'call') if i.addr==8 else i for i in nodes])
print('cyclic definition: preserved bytes pass; bypass, external entry, unresolved alias, partial store, missing initialization, call retain reload')
