import copy,gzip,hashlib,json,pathlib,re,subprocess
repo=pathlib.Path('/workspaces/repository');out=repo/'kprog/results/verify-tasks/formal289';raw=pathlib.Path('/workspaces/kprog-raw/formal289');formal=repo/'kprog/formal'
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()
commits=['2c873c62e27a5ece78d98008a3df11a39b14cb06','ecdcacf0d1a2beb743f79919ad534a248f83914e','15d694c34bf6f9096b97d2a1f2ded462b3547f3a']
inv=copy.deepcopy(json.loads((repo/'kprog/results/verify-tasks/formal288/inventory.json').read_text()))
check=json.loads((raw/'check-status.json').read_text())
inv.update(inventory_commit=head,check_source_commit=check['source_commit'],proof_source_commit=commits[-1],prior_inventory='kprog/results/verify-tasks/formal288/inventory.json')
inv['application_source_hash_differences']=[];inv['scoped_witness_hash_differences']=[]
for row in inv['application_sources']:
 digest=hashlib.sha256((formal/row['file']).read_bytes()).hexdigest()
 if row['sha256']!=digest:inv['application_source_hash_differences'].append({'file':row['file'],'before':row['sha256'],'after':digest})
for row in inv['scoped_witnesses']:
 digest=hashlib.sha256((formal/row['file']).read_bytes()).hexdigest()
 if row['current_source_sha256']!=digest:inv['scoped_witness_hash_differences'].append({'file':row['file'],'before':row['current_source_sha256'],'after':digest})
 row['current_source_sha256']=digest
(out/'inventory.json').write_text(json.dumps(inv,indent=2)+'\n')
checks={}
for p in raw.glob('*-status.json'):
 status=json.loads(p.read_text());checks[status['stage']]=status
 (out/p.name).write_text(p.read_text())
 log=raw/(status['stage']+'-build.log')
 if log.exists():
  with gzip.open(out/(log.name+'.gz'),'wb') as z:z.write(log.read_bytes())
checks.update(proof_commits=commits,new_axioms=0,unfinished_proofs=0,axiom_report_declarations=23,first_failure={'file':'KProgFormal/ClightRefinement/X86FullWidthReleaseReturn.lean','line':145,'column':4,'message':'composed run starts at exported ALU statement s_x86_sim_inline_arm_ALU_REG_120; theorem expects s_x86_sim_inline_arm_ALU_REG_110'},additional_failure={'file':'KProgFormal/ClightRefinement/X86FullWidthReleaseCacheFrame.lean','line':149,'column':4,'message':'same exported ALU statement 120 versus expected statement 110'},production_changes=0,new_B_generations=0,new_B_comparisons=0,new_B_loads=0)
modules=['X86CallFramePrefixes','X86CallFrameClearWord','X86CallFrameClear','X86CallFrameComplete','X86ReleaseOuterComplete','X86ReleaseOuterCacheFrame']
checks['proof_sha256']={f:hashlib.sha256((formal/'KProgFormal/ClightRefinement'/(f+'.lean')).read_bytes()).hexdigest() for f in modules}
checks['axiom_dependencies']=['propext','externalFunctionsSem','inlineAssemblySem','Classical.choice','Quot.sound']
(out/'checks.json').write_text(json.dumps(checks,indent=2)+'\n')
for name in ['run.sh','stage.py','axiom-report.lean','receipt.py','signatures.py']:
 (out/name).write_text((raw/name).read_text())
print('inventory',inv['after'],'source differences',len(inv['application_source_hash_differences']),'witness differences',len(inv['scoped_witness_hash_differences']))
print('check exit',check.get('exit_code','running'),'pid',check['pid'])
