from pathlib import Path
from dataclasses import replace
from types import SimpleNamespace
import sys,json
W=Path(sys.argv[1]);sys.path.insert(0,str(W/'kprog'));sys.path.insert(0,str(W/'kprog/arm64'))
import trusted_specializer as ts
from verifier_shaping import append_bounded_copy
D=Path('/workspaces/kprog-raw/agenerr154/candidate/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz')
functions,_=ts.gen.parse_native_linked_program(ts.gen.Bench('trusted_arm64','trace_ret_vfs_writev_tail','raw'),D)
original=next(iter(functions.values()));index=next(i for i,x in enumerate(original) if x.addr==0x346c)
base_incoming={ts.gen.branch_target(x.operands[-1]) for x in original if (x.mnemonic.startswith('b.') or x.mnemonic in {'b','cbz','cbnz','tbz','tbnz'})}
results=[]
def check(name,expected,*,target=None,entry=None,redefine=False,maximum=4095):
 ins=[]
 for x in original:
  if x.addr==0x3454 and target is not None:x=replace(x,operands=(x.operands[0],hex(target)))
  if x.addr==0x345c and redefine:x=replace(x,mnemonic='mov',operands=('w13','w8'))
  ins.append(x)
 maxima=[None]*31;maxima[13]=maximum;states={('',0x3468):SimpleNamespace(maxima=maxima)}
 lines=[];fused=set();incoming=base_incoming|({entry} if entry is not None else set())
 matched=append_bounded_copy(lines,index,fused,isa=ts.gen,insns=ins,incoming=incoming,headlen_incoming={0x346c:{0x3488}},all_addrs={x.addr for x in ins},source_states=states)
 iterator=any('bpf_for(' in x for x in lines)
 assert matched and iterator==expected,(name,matched,iterator)
 if iterator:
  assert any('4095ULL' in x for x in lines)
  assert any('ARM64_OP_LOAD' in x for x in lines) and any('ARM64_OP_STORE' in x for x in lines)
 results.append(dict(case=name,iterator=iterator,passed=True))
check('native backward zero edge',True)
check('forward zero exit',True,target=0x4d04)
check('zero edge into guarded interval',False,target=0x3458)
check('zero edge directly to subtraction',False,target=0x3468)
check('external entry after guard',False,entry=0x345c)
check('intervening source definition',False,redefine=True)
check('absent source interval',False,maximum=None)
check('out of range source interval',False,maximum=8191)
Path('/workspaces/kprog-raw/agenerr156/guard-checks.json').write_text(json.dumps(results,indent=2)+'\n')
print('copy guard checks:',len(results),'passed')
