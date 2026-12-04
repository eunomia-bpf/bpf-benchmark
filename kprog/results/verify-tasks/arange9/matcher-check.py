from pathlib import Path
import sys,json,subprocess,random,hashlib
W=Path('/var/tmp/kprog-worktrees/kprog-arange7');R=Path('/workspaces/kprog-raw/arange7')
sys.path[:0]=[str(W/'kprog/arm64/micro-prog'),str(W/'kprog')]
import generate_micro_sim_proofs as isa
from verifier_shaping import Arm64RangeProvenance
rows=json.load(open('/workspaces/kprog-raw/arange3/inputs.json'));result=[];emissions={}
for r in rows:
 proof=Path(r['old_object']).with_name('trusted_arm64.proof.o')
 insns=isa.parse_flat_instructions(subprocess.check_output(['aarch64-linux-gnu-objdump','-dr',str(proof)],text=True))
 incoming={isa.branch_target(i.operands[-1]) for i in insns if i.mnemonic=='b' and not i.reloc_symbol or i.mnemonic.startswith('b.') or i.mnemonic in {'cbz','cbnz','tbz','tbnz'}}
 a=Arm64RangeProvenance.__new__(Arm64RangeProvenance);a.isa=isa;a.insns=insns;a.branches={};a.incoming=incoming;a.rodata_idents={};a.reloc_idents={}
 hits=[]
 for n,i in enumerate(insns):
  if i.mnemonic!='cmp':continue
  lines=[];fused=set();a.append_compare_range(lines,n,fused)
  if '__a64_range_word' not in '\n'.join(lines):continue
  assert fused=={insns[n+1].addr,insns[n+2].addr}
  hits.append(hex(i.addr));emissions[r['request']]=lines
  for addr in [i.addr,insns[n+1].addr,insns[n+2].addr]:
   a.incoming=incoming|{addr};ls=[];a.append_compare_range(ls,n,set());assert '__a64_range_word' not in '\n'.join(ls),(r['request'],addr)
  a.incoming=incoming
 result.append(dict(request=r['request'],application=r['app'],matched_P=hits,proof_sha256=hashlib.sha256(proof.read_bytes()).hexdigest()))
(R/'matcher.json').write_text(json.dumps(result,indent=2)+'\n')
(R/'emissions.json').write_text(json.dumps(emissions,indent=2)+'\n')
print('requests',len(rows),'changed',sum(bool(r['matched_P']) for r in result),'accepted-pair-matches',[r for r in result if r['request'] in ['post-BCcnzN','post-j1Jnx6']])
