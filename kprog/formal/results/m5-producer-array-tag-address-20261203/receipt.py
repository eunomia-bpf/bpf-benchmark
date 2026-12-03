from pathlib import Path
import subprocess,json,re,hashlib,shutil
root=Path('/workspaces/repository');formal=root/'kprog/formal';d=Path(__file__).parent
out=formal/'results/m5-producer-array-tag-address-20261203';out.mkdir(parents=True,exist_ok=True)
def git(*a):return subprocess.check_output(['git',*a],cwd=root,text=True).strip()
before=(d/'start-head.txt').read_text().strip()
proof=re.search(r'pushed ([0-9a-f]{40})',(d/'proof-commit.out').read_text()).group(1)
records={x:json.loads((d/'logs'/(x+'.json')).read_text()) for x in ['address-v4','closure']}
for r in records.values():
 assert r['exit']==0 and not r['memory_cutoff']
 for n,h in r['source_hashes'].items():
  p=Path(n);p=p if p.is_absolute() else formal/p
  assert hashlib.sha256(p.read_bytes()).hexdigest()==h
q=(d/'logs/closure.log').read_text()
qc=len(re.findall("^'[^']+' (?:depends on axioms:|does not depend on any axioms)",q,re.M))
assert qc==38 and 'sorryAx' not in q and 'Lean.ofReduceBool' not in q
axioms=re.findall(r'depends on axioms: \[(.*?)\]',q,re.S)
assert all(set(re.findall(r'(?:CC\.)?[A-Za-z][A-Za-z0-9_.]*',a)) <= {'propext','Classical.choice','Quot.sound','CC.externalFunctionsSem','CC.inlineAssemblySem'} for a in axioms)
def counts(rev):
 prefix='kprog/formal/KProgFormal/ClightRefinement'
 paths=git('ls-tree','-r','--name-only',rev,'--',prefix).splitlines()
 decls=git('grep','-n','-E',r'^(private |protected |noncomputable )*(theorem|lemma)[[:space:]]',rev,'--',prefix).splitlines()
 result={}
 for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
  files={p for p in paths if app in Path(p).name and p.endswith('.lean')}
  result[app]={'modules':len(files),'declarations':sum(line.split(':',3)[1] in files for line in decls)}
 return result
bc,ac=counts(before),counts(proof)
path='kprog/formal/KProgFormal/ClightRefinement/X86ProducerGprAddress.lean'
num=git('show','--format=','--numstat',proof,'--',path).split()
review=f'Proof review: one library module, +{num[0]}/-{num[1]}; production +0/-0. The theorem evaluates the actual exported array-tag lvalue for every Fin 16 index using the existing source-built composite environment. The existing named-field theorems and source certificates are unchanged. No premise or axiom is added. The finite arithmetic fact is local to this theorem.'
boundary='This focused check rebuilds X86ProducerGprAddress and checks its five public theorems against that new artifact. Thirty-three other queries use retained dependency artifacts. These checks do not establish downstream source compilation. GprStore, RaxReturn, RaxPrefix and GprPrefix migration, the full dependency scan including 353 previously blocked modules, and the retained 1,317-query suite remain pending. Pointer-valued unsigned-long ADD remains at its imported boundary.'
next_step='Start from KProgFormal/ClightRefinement/X86ProducerGprStore.lean: replace tagTarget/tag_address by arrayTagTarget/array_tag_address and migrate localType from Fin 24 to the actual Fin 19 source rows. Rebuild it using this run.py with /var/tmp/kprog-tmp/formal43/lean. Then compose the real Sloop entry, assignment, skip/backedge and Sbreak exit in X86ProducerRaxReturn.lean, deriving its transition count from the actual source. Continue RaxPrefix and GprPrefix with the predecessor pending-rax-consumers.patch as an unvalidated draft; thread tagWord and preserve row-eight reads via Outcome.frame. Rebuild downstream modules before the full scan and query suite.'
record={'before_head':before,'proof_commits':[proof],'proof_lines':{'added':int(num[0]),'removed':int(num[1])},'production_lines':{'added':0,'removed':0},'before_counts':bc,'after_counts':ac,'count_kind':'application-specific source modules/theorem declarations, not full-build counts','runs':records,'closure_query_count':qc,'fresh_query_count':5,'retained_query_count':33,'sorryAx':False,'Lean_ofReduceBool':False,'new_axioms':0,'stock_verifier_loads':0,'timing_runs':0,'verification_tool_commit_used':None,'complete_task':False,'completed_step':'actual array-tag lvalue address for all sixteen GPR cells','build_overlay':'/var/tmp/kprog-tmp/formal43/lean','diff_review':review,'boundary':boundary,'next':next_step,'external_blockers':[],'failed_attempts':'address-v1 omitted source binding and array/cast simplification; address-v2 exposed the finite arithmetic remainder. address-v3 encountered a transport encoding error in the finite quantifier; address-v4 uses ASCII forall. All logs and source patches are retained.'}
(out/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
r=records['address-v4']
rows=['# Producer array-tag address proof','','The actual original array-cell tag target evaluates to byte 16*i+8 in the allocated GPR object for every index i below sixteen. Source union/cell layouts and the actual unsigned-byte narrowing determine the address.','','Proof commit: '+proof+'.','',review,'',f'X86ProducerGprAddress: pass; {r["seconds"]:.2f} seconds; peak PSS {r["peak_pss_kib"]:,} KiB. CPUs 16-19, two threads, inherited 8 GiB guard; no cutoff.',f'{qc} public axiom queries pass without sorryAx or Lean.ofReduceBool; no new axiom.','','| Application | Before modules/declarations | After modules/declarations |','| --- | ---: | ---: |']
for app,v in bc.items():rows.append(f'| {app} | {v["modules"]}/{v["declarations"]} | {ac[app]["modules"]}/{ac[app]["declarations"]} |')
rows+=['','Counts are source inventory at the named commits. Zero stock-verifier loads and timing runs.','',boundary,'',next_step,'','No external blocker. The next dependency is the real array-tag store and one-shot-loop execution.','']
text='\n'.join(rows);(out/'README.md').write_text(text);(d/'result.md').write_text(text+'\nReceipt: '+str(out.relative_to(root))+'/\n')
for name in ['run.py','PublicQueries.lean','compile-address.sh','compile-address.out','compile-address-v2.out','compile-address-v3.out','compile-address-v4.out','check-closure.sh','check-closure.out','proof-commit.out','start-head.txt','receipt.py']:
 shutil.copyfile(d/name,out/name)
shutil.copytree(d/'logs',out/'logs',dirs_exist_ok=True)
(d/'receipt-message.txt').write_text('Record array-tag address proof and store migration handoff\n\nRetain the focused build, 38 axiom queries, failed attempts, source inventory and exact continuation.\n')
print(json.dumps({'proof_commit':proof,'queries':qc,'before_counts':bc,'after_counts':ac,'receipt':str(out)}))
