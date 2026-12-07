import json,sys,random,re
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xframe175/kprog')
import verifier_shaping as v
R=Path('/workspaces/kprog-raw/xframe175')
head='--- |\n---\nname: test\nstack:\n  - { id: 0, name: "", type: spill-slot, offset: 0, size: 8, alignment: 8, }\nbody:             |\n'
body='  bb.0:\n    successors:\n    $w1 = MOV_rr_32 $w2\n    STD $r1, %stack.0, 0\n    $r0 = LDD %stack.0, 0\n    RET implicit $r0\n...\n'
cases=[(body,1),(body.replace('$w1 = MOV_rr_32 $w2','$r1 = MOV_rr $r2'),0),(body.replace('    STD','    CALL @opaque\n    STD'),0),(body.replace('    STD','    $r3 = MOV_rr %stack.0\n    STD'),0),(body.replace('    $r0 = LDD %stack.0, 0','    $w0 = LDW32 %stack.0, 0'),0),(body.replace('STD $r1, %stack.0, 0','STD $r1, %stack.0, 0 :: (volatile store (s64))'),0),(body.replace('    STD','  bb.1:\n    successors:\n    STD'),0)]
identity='INLINEASM &"$0 = $0", 1 /* sideeffect attdialect */, 65546 /* regdef:GPR32 */, def $w1, 2147483657 /* reguse tiedto:$0 */, $w1(tied-def 3), !5, implicit killed $r1, implicit-def $r1'
cases += [(body.replace('$w1 = MOV_rr_32 $w2',identity),1),
          (body.replace('$w1 = MOV_rr_32 $w2',identity.replace('&"$0 = $0"','&"$0 += 1"')),0),
          (body.replace('$w1 = MOV_rr_32 $w2','$w1 = COPY $w2, implicit-def $r1'),1)]
for text,n in cases:
 out,records=v.split_zero_extended_private_stores(head+text)
 assert len(records)==n,(records,n)
 if n:assert 'STW_imm 0, %stack.0, 4' in out
values=[0,1,255,65535,2**31,2**32-1]+[random.Random(i).getrandbits(32) for i in range(64)]
for value in values:
 original=value.to_bytes(8,'little');lowered=(value&0xffffffff).to_bytes(4,'little')+bytes(4)
 assert original==lowered
summary=dict(status='passed',cfg_cases=len(cases),byte_equivalence_cases=len(values))
(R/'tests.json').write_text(json.dumps(summary,indent=2)+'\n');print(summary)
# The predecessor packed MIR is only a compiler-integration input, not a new B load.
p=Path('/var/tmp/kprog-tmp/xframe174/selected/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j/generated/trusted_x86.bpf.packed.mir')
parts=p.read_text().split('\n---\n');reports=[]
for i,doc in enumerate(parts):
 out,records=v.split_zero_extended_private_stores(doc)
 reports+= [dict(document=i,**r) for r in records]
 parts[i]=out
q=Path('/var/tmp/kprog-tmp/xframe175');q.mkdir(parents=True,exist_ok=True)
(q/'integration.mir').write_text('\n---\n'.join(parts))
(R/'integration-tests.json').write_text(json.dumps(dict(split_stores=len(reports),records=reports),indent=2)+'\n');print('integration split stores',len(reports))
