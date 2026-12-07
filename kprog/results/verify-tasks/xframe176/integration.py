import sys,json,re
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xframe176/kprog')
import verifier_shaping as v
R=Path('/workspaces/kprog-raw/xframe176')
p=Path('/var/tmp/kprog-tmp/xframe175/selected/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j/generated/trusted_x86.bpf.packed.mir')
s=p.read_text()
# Reconstitute each exact split pair into its identical eight-byte store.
pattern=r'(?m)^(\s*)STW32 \$w(\d+), %stack\.(\d+), 0(, debug-location !\d+)?\n\s*STW_imm 0, %stack\.\3, 4(?:, debug-location !\d+)?$'
s,count=re.subn(pattern,lambda m:f'{m[1]}STD $r{m[2]}, %stack.{m[3]}, 0{m[4] or ""}',s)
parts=s.split('\n---\n');records=[]
for i,doc in enumerate(parts):
 out,rr=v.split_zero_extended_private_stores(doc);parts[i]=out
 records += [dict(document=i,**r) for r in rr]
scratch=Path('/var/tmp/kprog-tmp/xframe176');scratch.mkdir(parents=True,exist_ok=True)
(scratch/'integration.mir').write_text('\n---\n'.join(parts))
summary=dict(restored_split_pairs=count,split_stores=sum(r.get('split_u32_store',False) for r in records),narrow_reloads=sum(r.get('u32_reload',False) for r in records),records=records)
(R/'integration-tests.json').write_text(json.dumps(summary,indent=2)+'\n')
print({k:v for k,v in summary.items() if k!='records'})
