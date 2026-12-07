import hashlib,json,pathlib,re,subprocess
root=pathlib.Path('/workspaces/kprog-raw/formal278');repo=pathlib.Path('/workspaces/repository')
base=json.loads((root/'baseline-source.json').read_text()); old=base['source']; current=(repo/base['path']).read_text()
pat=re.compile(r'^(?:(?:private|noncomputable)\s+)*(?:def|theorem|lemma)\s+([A-Za-z0-9_]+)',re.M)
def declarations(t):
 ms=list(pat.finditer(t));return {m[1]:t[m.start():(ms[i+1].start() if i+1<len(ms) else len(t))].split(':=',1)[0].strip() for i,m in enumerate(ms)}
before=declarations(old);after=declarations(current)
commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()
j={'baseline_commit':base['commit'],'proof_source_commit':commit,'module':base['path'],'declarations_before':len(before),'declarations_after':len(after),'declaration_names_unchanged':list(before)==list(after),'changes':[{'declaration':k,'old_statement':before[k],'new_statement':after[k]} for k in before if before[k]!=after[k]],'temporary_exclusions':{'old':["_t\'71","_t\'70","_t\'207"],'new':["_t\'71","_t\'70","_t\'199"]},'source_fragment':{'old':'s_x86_sim_inline_arm_ALU_REG_91','new':'s_x86_sim_inline_arm_ALU_REG_94'},'overflow_frame_exclusions_retained':["_t\'204","_t\'205","_t\'206","_t\'207","_t\'208"],'source_sha256_before':hashlib.sha256(old.encode()).hexdigest(),'source_sha256_after':hashlib.sha256(current.encode()).hexdigest(),'new_axioms':len(re.findall(r'^\s*axiom\b',current,re.M))-len(re.findall(r'^\s*axiom\b',old,re.M)),'new_unfinished_proofs':len(re.findall(r'\b(?:sorry|admit)\b',current))-len(re.findall(r'\b(?:sorry|admit)\b',old))}
(root/'signature-comparison.json').write_text(json.dumps(j,indent=2)+'\n')
prior=json.loads((repo/'kprog/results/verify-tasks/formal277/inventory.json').read_text())
inv={**prior,'inventory_commit':commit,'check_source_commit':commit,'prior_inventory':'kprog/results/verify-tasks/formal277/inventory.json','before':prior['after'],'scoped_obligations_before':prior['scoped_obligations_after']}
for key,outkey in [('application_sources','application_source_hash_differences'),('scoped_witnesses','scoped_witness_hash_differences')]:
 diffs=[]
 for row in inv[key]:
  path=repo/'kprog/formal'/row['file']; digest=hashlib.sha256(path.read_bytes()).hexdigest()
  previous=row.get('sha256',row.get('current_source_sha256',row.get('source_sha256')))
  if previous!=digest: diffs.append({'file':row['file'],'old':previous,'new':digest})
 inv[outkey]=diffs
(root/'inventory.json').write_text(json.dumps(inv,indent=2)+'\n')
print('signatures changed:',','.join(c['declaration'] for c in j['changes']))
print('declarations:',len(before),'->',len(after),'new axioms:',j['new_axioms'],'new unfinished proofs:',j['new_unfinished_proofs'])
print('application/scoped source hash differences:',len(inv['application_source_hash_differences']),len(inv['scoped_witness_hash_differences']))
