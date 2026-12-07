import copy,gzip,hashlib,json,pathlib,re,subprocess
repo=pathlib.Path('/workspaces/repository');out=repo/'kprog/results/verify-tasks/formal288';raw=pathlib.Path('/workspaces/kprog-raw/formal288');formal=repo/'kprog/formal'
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()
inv=copy.deepcopy(json.loads((repo/'kprog/results/verify-tasks/formal287/inventory.json').read_text()))
check=json.loads((raw/'check-status.json').read_text())
inv.update(inventory_commit=head,check_source_commit=check['source_commit'],proof_source_commit='2cbb0387c0fcc58624e55f59a8657b6ceef342f8',prior_inventory='kprog/results/verify-tasks/formal287/inventory.json')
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
checks.update(proof_commits=['c355fe2fc1079df83c278602ae314766c9638322','2cbb0387c0fcc58624e55f59a8657b6ceef342f8'],new_axioms=0,unfinished_proofs=0,axiom_report_declarations=13,first_failure={'file':'KProgFormal/ClightRefinement/X86CallFrameClearWord.lean','line':14,'column':70,'message':'eight-command extraction differs from the exported two-command pointer arm'},production_changes=0,new_B_generations=0,new_B_comparisons=0,new_B_loads=0)
checks['proof_sha256']={f:hashlib.sha256((formal/'KProgFormal/ClightRefinement'/(f+'.lean')).read_bytes()).hexdigest() for f in ['X86CallFramePrefixes','X86CallFrameStages']}
(out/'checks.json').write_text(json.dumps(checks,indent=2)+'\n')
for name in ['run.sh','stage.py','axiom-report.lean','range.lean','receipt.py','signatures.py','inspect.lean','names.lean']:
 (out/name).write_text((raw/name).read_text())
print('inventory',inv['after'],'source differences',len(inv['application_source_hash_differences']),'witness differences',len(inv['scoped_witness_hash_differences']))
