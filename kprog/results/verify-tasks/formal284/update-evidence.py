import gzip,hashlib,json,pathlib,re,subprocess
raw=pathlib.Path('/workspaces/kprog-raw/formal284');repo=pathlib.Path('/workspaces/repository');out=repo/'kprog/results/verify-tasks/formal284';out.mkdir(exist_ok=True)
base=json.loads((raw/'baseline-source.json').read_text());proof='3b503b2268ee7b4bac9f71b9ca7351b0c6a7e2fd'
pat=re.compile(r'^(?:(?:private|noncomputable)\s+)*(def|abbrev|theorem|lemma)\s+([A-Za-z0-9_]+)',re.M)
def declarations(t):
 ms=list(pat.finditer(t));d={m[2]:{'kind':m[1],'definition':t[m.start():(ms[i+1].start() if i+1<len(ms) else len(t))].strip(),'statement':t[m.start():(ms[i+1].start() if i+1<len(ms) else len(t))].split(':=',1)[0].strip()} for i,m in enumerate(ms)}
 if 'export X86RegisterWriteRspReleaseShape (source)' in t:d['source']={'kind':'theorem','statement':'X86RegisterWriteRspReleaseShape.source (exported alias)','definition':'export X86RegisterWriteRspReleaseShape (source)'}
 return d
rows=[]
for p,old in base['files'].items():
 new=(repo/p).read_text();a,b=declarations(old),declarations(new);changes=[]
 for k in sorted(a.keys()|b.keys()):
  if a.get(k)==b.get(k):continue
  changes.append({'declaration':k,'old_statement':a.get(k,{}).get('statement'),'new_statement':b.get(k,{}).get('statement'),'old_definition':a.get(k,{}).get('definition') if a.get(k,{}).get('kind') in ['def','abbrev'] else None,'new_definition':b.get(k,{}).get('definition') if b.get(k,{}).get('kind') in ['def','abbrev'] else None})
 rows.append({'module':p,'changes':changes,'theorem_names_before':sorted(k for k in a if a[k]['kind']=='theorem'),'theorem_names_after':sorted(k for k in b if b[k]['kind']=='theorem'),'new_axioms':len(re.findall(r'^\s*axiom\b',new,re.M))-len(re.findall(r'^\s*axiom\b',old,re.M)),'new_unfinished_proofs':len(re.findall(r'\b(?:sorry|admit)\b',new))-len(re.findall(r'\b(?:sorry|admit)\b',old)),'source_sha256_before':hashlib.sha256(old.encode()).hexdigest(),'source_sha256_after':hashlib.sha256(new.encode()).hexdigest(),'committed_source_matches':subprocess.check_output(['git','show',proof+':'+p],cwd=repo)==new.encode()})
sig={'baseline_commit':base['commit'],'proof_source_commit':proof,'modules':rows,'operational_signature_changes':{'enter':'11 -> 22 transitions; layout, binding/header, from/to temporary observations and increasing comparison are explicit local read/selection premises','from_table':'29 -> 40 transitions; explicit stack/header observation; wrapper temporary assignments and continuation','select_from_table':'38 -> 49 transitions; same local stack/header observation and wrapper state'},'native_state_assumptions':'No native invariant structure or higher-level memory/register refinement signature was edited. The local operational premises above are signature changes and are not counted as new axioms. Higher-level caller migration is incomplete.','existing_header_origin':'X86ReleaseProvider.View.header; X86ReleaseOuterComplete.View.cache.header and X86ReleaseOuterCacheFrame.View cache view','existing_axiom_dependencies':['propext','CC.externalFunctionsSem','CC.inlineAssemblySem','Classical.choice','Quot.sound']}
(raw/'signature-comparison.json').write_text(json.dumps(sig,indent=2)+'\n')
prior=json.loads((repo/'kprog/results/verify-tasks/formal283/inventory.json').read_text());status=json.loads((raw/'check-status.json').read_text());inv={**prior,'inventory_commit':status['source_commit'],'check_source_commit':status['source_commit'],'proof_source_commit':proof,'prior_inventory':'kprog/results/verify-tasks/formal283/inventory.json','before':prior['after'],'scoped_obligations_before':prior['scoped_obligations_after']}
for key,outkey in [('application_sources','application_source_hash_differences'),('scoped_witnesses','scoped_witness_hash_differences')]:
 diffs=[]
 for row in inv[key]:
  digest=hashlib.sha256((repo/'kprog/formal'/row['file']).read_bytes()).hexdigest();previous=row.get('sha256',row.get('current_source_sha256',row.get('source_sha256')))
  if previous!=digest:diffs.append({'file':row['file'],'old':previous,'new':digest})
 inv[outkey]=diffs
(raw/'inventory.json').write_text(json.dumps(inv,indent=2)+'\n')
observation={'source_commit':status['source_commit'],'proof_source_commit':proof,'exit_code':status['exit_code'],'first_failure':{'file':'KProgFormal/ClightRefinement/X86RegisterWriteRspReleaseWord.lean','line':77,'column':89,'diagnostic':'unsolved goals'},'other_word_diagnostics':[146,239],'successful_targets':['X86RegisterWriteRspReleaseLoop','X86RegisterWriteRspReleaseSelect'],'new_B_generations':0,'B_comparisons':0,'checker_loads':0,'running_jobs':[]}
(raw/'check-observation.json').write_text(json.dumps(observation,indent=2)+'\n')
for p in raw.iterdir():
 if p.suffix in ['.json','.py','.sh','.lean'] or p.name=='result.md':(out/p.name).write_bytes(p.read_bytes())
 if p.name.endswith('-build.log') or p.name.endswith('-commit.log'):
  with gzip.open(out/(p.name+'.gz'),'wb') as f:f.write(p.read_bytes())
print('Compared modules:',len(rows),'new axioms/unfinished:',[(r['new_axioms'],r['new_unfinished_proofs']) for r in rows]);print('Application/scoped hash differences:',len(inv['application_source_hash_differences']),len(inv['scoped_witness_hash_differences']));print('First full-check failure:',observation['first_failure'])
