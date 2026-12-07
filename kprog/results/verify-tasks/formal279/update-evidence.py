import hashlib,json,pathlib,re,subprocess
root=pathlib.Path('/workspaces/kprog-raw/formal279');repo=pathlib.Path('/workspaces/repository')
base=json.loads((root/'baseline-source.json').read_text())
pat=re.compile(r'^(?:(?:private|noncomputable)\s+)*(?:def|theorem|lemma)\s+([A-Za-z0-9_]+)',re.M)
def declarations(t):
 ms=list(pat.finditer(t));return {m[1]:t[m.start():(ms[i+1].start() if i+1<len(ms) else len(t))].split(':=',1)[0].strip() for i,m in enumerate(ms)}
def exclusions(s): return re.findall(r"id ≠ X86_program_profile_bpf\.(\S+)",s)
commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()
records=[]
for path,old in base['files'].items():
 current=(repo/path).read_text();before=declarations(old);after=declarations(current)
 changes=[{'declaration':k,'old_statement':before[k],'new_statement':after[k],'old_temporary_exclusions':exclusions(before[k]),'new_temporary_exclusions':exclusions(after[k])} for k in before if before[k]!=after[k]]
 def norm(t,new):
  if not new:return t
  tm={i:i+8 for i in range(192,197)} if 'Logic' in path else {i:i+2 for i in [143,144,162,163,164,165,166,167]}
  t=re.sub(r"_t'(\d+)\b",lambda m:"_t'"+str(tm.get(int(m[1]),int(m[1]))),t)
  if 'Writeback' in path:
   fm={**{i+10:i for i in range(104,112)},123:116}
   t=re.sub(r'ALU_REG_(\d+)\b',lambda m:'ALU_REG_'+str(fm.get(int(m[1]),int(m[1]))),t)
  return t
 records.append({'module':path,'declarations_before':len(before),'declarations_after':len(after),'declaration_names_unchanged':list(before)==list(after),'changes':changes,'non_alignment_statement_changes':[k for k in before if norm(before[k],False)!=norm(after[k],True)],'new_axioms':len(re.findall(r'^\s*axiom\b',current,re.M))-len(re.findall(r'^\s*axiom\b',old,re.M)),'new_unfinished_proofs':len(re.findall(r'\b(?:sorry|admit)\b',current))-len(re.findall(r'\b(?:sorry|admit)\b',old)),'source_sha256_before':hashlib.sha256(old.encode()).hexdigest(),'source_sha256_after':hashlib.sha256(current.encode()).hexdigest()})
(root/'signature-comparison.json').write_text(json.dumps({'baseline_commit':base['commit'],'proof_source_commit':commit,'modules':records},indent=2)+'\n')
prior=json.loads((repo/'kprog/results/verify-tasks/formal278/inventory.json').read_text())
inv={**prior,'inventory_commit':commit,'check_source_commit':commit,'prior_inventory':'kprog/results/verify-tasks/formal278/inventory.json','before':prior['after'],'scoped_obligations_before':prior['scoped_obligations_after']}
for key,outkey in [('application_sources','application_source_hash_differences'),('scoped_witnesses','scoped_witness_hash_differences')]:
 diffs=[]
 for row in inv[key]:
  path=repo/'kprog/formal'/row['file']; digest=hashlib.sha256(path.read_bytes()).hexdigest();previous=row.get('sha256',row.get('current_source_sha256',row.get('source_sha256')))
  if previous!=digest:diffs.append({'file':row['file'],'old':previous,'new':digest})
 inv[outkey]=diffs
(root/'inventory.json').write_text(json.dumps(inv,indent=2)+'\n')
for row in records: print(pathlib.Path(row['module']).name,'names',row['declaration_names_unchanged'],'changes',len(row['changes']),'other statement changes',row['non_alignment_statement_changes'],'new axioms/unfinished',row['new_axioms'],row['new_unfinished_proofs'])
print('application/scoped hash differences',len(inv['application_source_hash_differences']),len(inv['scoped_witness_hash_differences']))
