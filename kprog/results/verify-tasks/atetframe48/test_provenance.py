import importlib.util,json,sys
sys.path.insert(0,"/var/tmp/kprog-worktrees/kprog-atetframe48/kprog")
from pathlib import Path
spec=importlib.util.spec_from_file_location('alignment_provenance',str(Path(__file__).with_name('provenance.py')))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
lines=[
 '  bb.0:', '    $r1 = MOV_ri -112', '    STD $r1, %stack.0, 0',
 '    $r2 = MOV_ri 42', '    STD $r2, %stack.2, 0',
 '  bb.1:', '    $r1 = LDD %stack.0, 0', '    $r1 = ADD_ri $r1, -16',
 '    $r1 = AND_ri $r1, 15', '    STD $r1, %stack.1, 0',
 '  bb.2:', '    $r1 = LDD %stack.1, 0', '    JEQ_ri $r1, 0, %bb.3',
 '  bb.3:', '    $r0 = MOV_ri 0']
blocks={0:dict(succ=[1]),1:dict(succ=[2]),2:dict(succ=[3]),3:dict(succ=[])}
events=[dict(line=2,store=True,width=8,node=0),dict(line=4,store=True,width=8,node=2),dict(line=6,store=False,width=8,node=0),dict(line=9,store=True,width=8,node=1),dict(line=11,store=False,width=8,node=1)]
scalar,report=m.classify(lines,blocks,events,lambda x:x,[],[])
assert scalar=={0:True,1:True,2:True},scalar
assert report['alignment_components']==[0,1],report
assert report['context_components']==[0,1],report
assert report['alignment_predicates']==1,report
print(json.dumps(dict(test='cross-block SP arithmetic and spilled mask predicate',status='passed',alignment_components=report['alignment_components'],unrelated_scalar_mapped=True)))

lines=[
 '  bb.0:', '    $r8 = MOV_ri 176', '    STD $r8, %stack.0, 0',
 '    $r2 = MOV_ri 42', '    STD $r2, %stack.1, 0',
 '  bb.1:', '    $r8 = LDD %stack.0, 0',
 '    $r2 = LD_imm64 @__a64_stack',
 '    INLINEASM &"$0 += $1", 25, 131082 /* regdef:GPR */, def $r2, 131081 /* reguse:GPR */, killed $r8, 2147483657 /* reguse tiedto:$0 */, killed $r2(tied-def 3)',
 '    $r0 = MOV_ri 0']
blocks={0:dict(succ=[1]),1:dict(succ=[])}
events=[dict(line=2,store=True,width=8,node=0),dict(line=4,store=True,width=8,node=1),dict(line=6,store=False,width=8,node=0)]
scalar,report=m.classify(lines,blocks,events,lambda x:x,[],[])
assert scalar=={0:True,1:True},scalar
assert report['context_components']==[0],report
assert report['arena_offset_seeds']==1,report
print(json.dumps(dict(test='arena offset interval dependency through a spill',status='passed',retained_offset_components=report['context_components'],unrelated_scalar_mapped=True)))
