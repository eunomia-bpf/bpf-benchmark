import hashlib,json,pathlib,re,subprocess
root=pathlib.Path('/workspaces/kprog-raw/formal283');repo=pathlib.Path('/workspaces/repository')
base=json.loads((root/'baseline-source.json').read_text())
pat=re.compile(r'^(?:(?:private|noncomputable)\s+)*(def|theorem|lemma)\s+([A-Za-z0-9_]+)',re.M)
def declarations(t):
 ms=list(pat.finditer(t));return {m[2]:{'kind':m[1],'body':t[m.start():(ms[i+1].start() if i+1<len(ms) else len(t))].strip(),'statement':t[m.start():(ms[i+1].start() if i+1<len(ms) else len(t))].split(':=',1)[0].strip()} for i,m in enumerate(ms)}
def exclusions(s):return re.findall(r"id ≠ X86_program_profile_bpf\.(\S+)",s)
commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip();records=[]
for path,old in base['files'].items():
 current=(repo/path).read_text();before=declarations(old);after=declarations(current)
 changes=[]
 for k in after.keys()-before.keys():
  changes.append({'declaration':k,'old_statement':None,'new_statement':after[k]['statement'],'old_temporary_exclusions':[],'new_temporary_exclusions':exclusions(after[k]['statement'])})
 for k in before:
  a,b=before[k],after.get(k,{})
  if a==b:continue
  row={'declaration':k,'old_statement':a['statement'],'new_statement':b.get('statement'),'old_temporary_exclusions':exclusions(a['statement']),'new_temporary_exclusions':exclusions(b.get('statement',''))}
  if a['kind']=='def':row.update(old_definition=a['body'],new_definition=b.get('body'))
  changes.append(row)
 records.append({'module':path,'declarations_before':len(before),'declarations_after':len(after),'declaration_names_unchanged':list(before)==list(after),'changes':changes,'new_axioms':len(re.findall(r'^\s*axiom\b',current,re.M))-len(re.findall(r'^\s*axiom\b',old,re.M)),'new_unfinished_proofs':len(re.findall(r'\b(?:sorry|admit)\b',current))-len(re.findall(r'\b(?:sorry|admit)\b',old)),'source_sha256_before':hashlib.sha256(old.encode()).hexdigest(),'source_sha256_after':hashlib.sha256(current.encode()).hexdigest()})
(root/'signature-comparison.json').write_text(json.dumps({'baseline_commit':base['commit'],'proof_source_commit':commit,'modules':records},indent=2)+'\n')
prior=json.loads((repo/'kprog/results/verify-tasks/formal282/inventory.json').read_text());inv={**prior,'inventory_commit':commit,'check_source_commit':commit,'prior_inventory':'kprog/results/verify-tasks/formal282/inventory.json','before':prior['after'],'scoped_obligations_before':prior['scoped_obligations_after']}
for key,outkey in [('application_sources','application_source_hash_differences'),('scoped_witnesses','scoped_witness_hash_differences')]:
 diffs=[]
 for row in inv[key]:
  path=repo/'kprog/formal'/row['file'];digest=hashlib.sha256(path.read_bytes()).hexdigest();previous=row.get('sha256',row.get('current_source_sha256',row.get('source_sha256')))
  if previous!=digest:diffs.append({'file':row['file'],'old':previous,'new':digest})
 inv[outkey]=diffs
(root/'inventory.json').write_text(json.dumps(inv,indent=2)+'\n')
for row in records:print(pathlib.Path(row['module']).name,'names',row['declaration_names_unchanged'],'changes',len(row['changes']),'new axioms/unfinished',row['new_axioms'],row['new_unfinished_proofs'])
print('application/scoped hash differences',len(inv['application_source_hash_differences']),len(inv['scoped_witness_hash_differences']))
