import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xfacomplex7/kprog/x86')
import trusted_specializer as t
out=Path('/workspaces/kprog-raw/xfacomplex7')
rows=json.loads((out/'native-evidence.json').read_text())
for row in rows:
 rid=row['request_id'];p=Path('/workspaces/kprog-raw/xfacomplex4/gen3')/('x86_kvm_corpus_20261201_164031_677736-'+rid)
 ins,subs,end,ro=t.gen.parse_native_linked_program('trusted_x86',p)
 bypc={i.addr:i for i in ins+sum(subs.values(),[])}
 actual=[]
 for old in row['instructions']:
  i=bypc[int(old['pc'],16)]
  v=dict(pc=hex(i.addr),opcode=i.mnemonic,operands=','.join(i.operands).split(' <')[0])
  assert v==old,(rid,old,v)
  actual.append(v)
 row['instructions']=actual
 row['candidate3_proof_path']=str(p/'trusted_x86.proof.o')
 row['candidate3_proof_sha256']=hashlib.sha256((p/'trusted_x86.proof.o').read_bytes()).hexdigest()
 print(rid,len(actual),'native instructions match retained candidate10 evidence; proof',row['candidate3_proof_sha256'])
(out/'native-evidence.json').write_text(json.dumps(rows,indent=2)+'\n')
