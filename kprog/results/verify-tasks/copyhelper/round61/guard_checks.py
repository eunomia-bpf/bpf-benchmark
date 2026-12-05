import sys,json
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-copyhelper61/kprog');import verifier_shaping as v
source=Path('/var/tmp/kprog-tmp/copyhelper58/x86/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp/generated/trusted_x86.bpf.packed.mir').read_text()
document=next(d for d in source.split('\n---\n') if 'body:             |' in d)
mutations={
 'unsigned-comparison':('$r1, killed $r2, %bb.21466','$r2, killed $r1, %bb.21466'),
 'tag-kind':('JNE_ri_32 killed $w3, 4, %bb.21459','JNE_ri_32 killed $w3, 5, %bb.21459'),

 'scratch-entry':('    $r2 = MOV_ri 0\n    $w1 = MOV_ri_32 0\n    DBG_LABEL !3141','    $r2 = MOV_ri 1\n    $w1 = MOV_ri_32 0\n    DBG_LABEL !3141'),
}
out=json.loads(Path('/workspaces/kprog-raw/copyhelper61/guard-checks.json').read_text()); mutations={}
start=document.index('  bb.21525 '); end=document.index('    STD killed $r9, %stack.346, 0', start)
old=document[start:end+len('    STD killed $r9, %stack.346, 0')]
mutations['base-write']=(old,old.replace('%stack.346, 0','%stack.342, 0'))
for name,(old,new) in mutations.items():
 assert old in document,name
 altered=document.replace(old,new,1);result,records=v.reconstruct_scalar_selection(altered)
 out[name]=dict(refused_rewrite=not records,unchanged=result==altered)
Path('/workspaces/kprog-raw/copyhelper61/guard-checks.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out),flush=True)
