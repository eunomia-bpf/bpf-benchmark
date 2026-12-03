from pathlib import Path
import hashlib,json,subprocess,ast
W=Path('/var/tmp/kprog-worktrees/kprog-atetcopy20');R=Path('/workspaces/kprog-raw/atetcopy20');M=Path('/workspaces/repository')
old=M/'kprog/results/verify-tasks/atetcopy'
row=(old/'continuation19-requests.tsv').read_text().strip().split('\t');meta=json.loads(Path(row[5]).read_text())
parts=[('kprog/arm64/arm64_sim_local_bpf.h',1300,1316),('kprog/arm64/arm64_sim_local_bpf.h',2215,2225),('kprog/formal/generated/arm64_flags.h',4,20),('kprog/stock-path/include/stock_native_input.h',18,28)]
contexts=[]
for p,a,b in parts:
 lines=(W/p).read_text().splitlines();contexts.append(p+'\n'+'\n'.join(f'{i+1}: {lines[i]}' for i in range(a-1,b)))
(R/'receipt/source-context.txt').write_text('\n\n'.join(contexts)+'\n')
patch=subprocess.check_output(['git','diff','HEAD','--','kprog/arm64'],cwd=W);(R/'receipt/candidate.patch').write_bytes(patch)
proof=Path('/workspaces/kprog-raw/atetcopy19/gen')/(row[0]+'-'+row[2])/'trusted_arm64.proof.o'
ident=json.loads((old/'continuation19-artifacts.json').read_text())
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert h(proof)==ident['P_sha256']
assert h(Path(row[4]))==ident['native_sha256']
assert h(Path(row[5]))==ident['metadata_sha256']
ast.parse((W/'kprog/arm64/micro-prog/generate_micro_sim_proofs.py').read_text())
subprocess.run(['git','diff','--check'],cwd=W,check=True)
examples=[]
for base in (0x10000,0xffff000000010000):
 off=16383;result=(base+off+144)&((1<<64)-1)
 examples.append(dict(base=f'0x{base:016x}',offset=off,immediate=144,result=f'0x{result:016x}',N=result>>63,PL=1-(result>>63)))
assert examples[0]['N'] != examples[1]['N']
rec=dict(task='atetcopy21',inherited_worktree='atetcopy20',request='post-3zovZd',application='tetragon',worktree_base=subprocess.check_output(['git','rev-parse','HEAD'],cwd=W,text=True).strip(),master_observed=subprocess.check_output(['git','rev-parse','HEAD'],cwd=M,text=True).strip(),verification_tool_commit=subprocess.check_output(['git','log','-1','--format=%H','--','kprog/verify'],cwd=W,text=True).strip(),retained_load_verification_tool_commit=ident['verify_tool_commit'],P_sha256=h(proof),native_sha256=h(Path(row[4])),metadata_sha256=h(Path(row[5])),candidate_patch_sha256=hashlib.sha256(patch).hexdigest(),source_sha256={p:h(W/p) for p in ('kprog/arm64/arm64_sim_local_bpf.h','kprog/arm64/micro-prog/generate_micro_sim_proofs.py')},metadata_fields=sorted(meta),map_record_fields=sorted(set().union(*(set(x) for x in meta['maps']))),matching_map_shapes=[{k:v for k,v in x.items() if k!='name'} for x in meta['maps'] if x.get('value_size')==25632],arithmetic_examples=examples,example_domain='64-bit arithmetic examples; neither is an observation of a kernel allocation',new_generations=0,new_loads=0,new_production_changes=0,retained_verdict=dict(B_index=4142,processed=17209,stack=392,refusal=ident['refusal']),classification='unresolved pointer-sign translation; no P-side safety classification',validation=['inherited diff whitespace check','generator syntax parse','retained proof/native/metadata identity matches continuation19','two exact 64-bit sign calculations'])
(R/'receipt/source-audit.json').write_text(json.dumps(rec,indent=2)+'\n')
(R/'receipt/source-audit.py').write_bytes((R/'source-audit.py').read_bytes())
print(json.dumps({k:rec[k] for k in ('task','worktree_base','verification_tool_commit','new_generations','new_loads','validation')},indent=2))
