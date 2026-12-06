from pathlib import Path
import json, subprocess, hashlib
R=Path('/workspaces/kprog-raw/atetframe69')
W=Path('/var/tmp/kprog-worktrees/kprog-atetframe69')
OLD=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe67')
B=Path('/workspaces/kprog-raw/atetframe63/gen/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ/trusted_arm64.bpf.o')
P=B.with_name('trusted_arm64.proof.o')
def run(args):
 r=subprocess.run(args,stdin=subprocess.DEVNULL,capture_output=True,text=True)
 assert r.returncode==0,(args,r.stderr)
 return r.stdout
idx=json.loads(run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','lookup',str(B),str(OLD/'JJoagQ.context.json')]))
(R/'index-lookup.json').write_text(json.dumps(idx,indent=2)+'\n')
bdis=run(['llvm-objdump-18','-d','--no-show-raw-insn','--start-address=270416','--stop-address=270488',str(B)])
pdis=run(['llvm-objdump-18','-d','--no-show-raw-insn','--start-address=12240','--stop-address=12300',str(P)])
(R/'B-sign-branch.txt').write_text(bdis)
(R/'P-sign-branch.txt').write_text(pdis)
mask=(1<<64)-1
cases=[]
for base in [0,0x100000000,0x7ffffffffffff000,0xffff000000000000]:
 for offset in [0,1,144,2191,6287]:
  result=(base+offset+8)&mask
  native_n=result>>63
  native_pl=1-native_n
  complemented=((result^mask)>>63)
  assert native_pl==complemented
  cases.append(dict(base=hex(base),offset=offset,result=hex(result),N=native_n,PL=native_pl,offset_PL=1-(((offset+8)&mask)>>63)))
assert any(c['PL']!=c['offset_PL'] for c in cases)
files=['kprog/arm64/arm64_sim_direct.h','kprog/arm64/arm64_sim_local_bpf.h','kprog/formal/generated/arm64_flags.h','kprog/formal/generated/arm64_cond.h','kprog/formal/generated/arm64_branch.h','kprog/verifier_shaping.py']
evidence=dict(request='post-JJoagQ',retained_source='5d8324c98e049a00ae456673f9b3b2c090f46cec',restored_source=run(['git','-C',str(W),'rev-parse','HEAD']).strip(),verify_source='c65d03ba6587a59916d4e33853e8757c12664b10',B_sha256=hashlib.sha256(B.read_bytes()).hexdigest(),P_sha256=hashlib.sha256(P.read_bytes()).hexdigest(),verdict=idx['verdict'],index_key=idx['key'],matching_loads=idx['matching_loads'],processed=702715,frame_bytes=504,P_pc='0x2fdc',first_refusal_B=33804,B_disassembly=bdis,P_disassembly=pdis,interpretation='B33804 complements the addition result and B33805 shifts by 63: this is PL = !N, consumed at B33806. P0x2fe4 then tests the same result bit 63 with TBZ. The V expression is not the cause identified by this instruction sequence.',representation='arm64_sim_gpr is a union of ptr/x/w, not an independent numeric shadow. MAP_VALUE helper results write ptr and tag. Materialization supplies numeric bases only for STACK and RETURN.',source_sha256={f:hashlib.sha256((W/f).read_bytes()).hexdigest() for f in files},numeric_cases=cases,measurements='Retained load only; this analysis performs zero generation, claim and load operations.')
(R/'instruction-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
print(json.dumps(dict(verdict=idx['verdict'],processed=702715,first_refusal_B=33804,matching_loads=idx['matching_loads'],numeric_cases=len(cases),offset_substitution_counterexamples=sum(c['PL']!=c['offset_PL'] for c in cases))))
