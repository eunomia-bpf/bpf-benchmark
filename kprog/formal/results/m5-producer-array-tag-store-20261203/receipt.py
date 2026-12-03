from pathlib import Path
import json,re,subprocess,hashlib,shutil
root=Path('/workspaces/repository'); formal=root/'kprog/formal'; d=Path(__file__).parent
out=formal/'results/m5-producer-array-tag-store-20261203'; out.mkdir(parents=True,exist_ok=True)
def git(*args): return subprocess.check_output(['git',*args],cwd=root,text=True).strip()
before=(d/'start-head.txt').read_text().strip()
proof=re.search(r'pushed ([0-9a-f]{40})',(d/'proof-commit.out').read_text()).group(1)
runs={n:json.loads((d/'logs'/(n+'.json')).read_text()) for n in ['store-v3','closure']}
for r in runs.values():
 assert r['exit']==0 and not r['memory_cutoff']
 for name,digest in r['source_hashes'].items():
  path=Path(name); path=path if path.is_absolute() else formal/path
  assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
s=(d/'logs/closure.log').read_text()
qc=len(re.findall("^'[^']+' (?:depends on axioms:|does not depend on any axioms)",s,re.M))
assert qc==39 and 'sorryAx' not in s and 'Lean.ofReduceBool' not in s
allowed={'propext','Classical.choice','Quot.sound','CC.externalFunctionsSem','CC.inlineAssemblySem'}
for a in re.findall(r'depends on axioms: \[(.*?)\]',s,re.S):
 assert set(re.findall(r'(?:CC\.)?[A-Za-z][A-Za-z0-9_.]*',a))<=allowed
def counts(rev):
 prefix='kprog/formal/KProgFormal/ClightRefinement'
 paths=git('ls-tree','-r','--name-only',rev,'--',prefix).splitlines()
 declarations=git('grep','-n','-E',r'^(private |protected |noncomputable )*(theorem|lemma)[[:space:]]',rev,'--',prefix).splitlines()
 result={}
 for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
  files={p for p in paths if app in Path(p).name and p.endswith('.lean')}
  result[app]={'modules':len(files),'declarations':sum(line.split(':',3)[1] in files for line in declarations)}
 return result
bc,ac=counts(before),counts(proof)
review='Proof review: one library module, +7/-5; production +0/-0. All sixteen tag-byte targets use the actual array-cell lvalue and its existing source-layout address theorem. Both localType annotations match Fin 19. A noncomputable section permits the source-extracted expression constants. The store theorem retains its existing permission, loadback, disjoint-row and frame contract; no premise or axiom is added.'
boundary='This focused check rebuilds X86ProducerGprStore and queries its write theorem against the new artifact. Thirty-eight other queries use retained dependency artifacts, including the predecessor array-address proof. These checks do not establish downstream source compilation. RaxReturn, RaxPrefix and GprPrefix migration, the full dependency scan including the 353 previously blocked modules, and the retained 1,317-query suite remain pending. Pointer-valued unsigned-long ADD stays at its imported boundary.'
next_step='Start from KProgFormal/ClightRefinement/X86ProducerRaxReturn.lean and X86ProducerGprStore.lean. The store target now matches the source array lvalue, but returned still treats the original Sloop as a straight assignment. Support its assignment continuation under Kloop1, compose the actual Ssequence entry, Sloop entry, assignment, skip/backedge, Sbreak exit and outer sequence exit, and derive the transition count from that source execution. Compile RaxReturn using this run.py and /var/tmp/kprog-tmp/formal44/lean. Then migrate RaxPrefix and GprPrefix with the retained pending-rax-consumers.patch as an unvalidated draft, threading tagWord and row-eight reads through Outcome.frame. Rebuild downstream modules before the full scan and query suite.'
record={'before_head':before,'proof_commits':[proof],'proof_lines':{'added':7,'removed':5},'production_lines':{'added':0,'removed':0},'before_counts':bc,'after_counts':ac,'count_kind':'application-specific source modules/theorem declarations, not full-build counts','runs':runs,'closure_query_count':qc,'fresh_query_count':1,'retained_query_count':38,'sorryAx':False,'Lean_ofReduceBool':False,'new_axioms':0,'stock_verifier_loads':0,'timing_runs':0,'verification_tool_commit_used':None,'complete_task':False,'completed_step':'GPR store migration to actual array-tag targets and source-local rows','build_overlay':'/var/tmp/kprog-tmp/formal44/lean','retained_overlay':'/var/tmp/kprog-tmp/formal43/lean','diff_review':review,'boundary':boundary,'next':next_step,'external_blockers':[],'failed_attempts':'store-v1 stopped before proof checking because the new overlay lacked imported artifacts. store-v2 reached proof checking and reported computability/realization errors for source-extracted targets. store-v3 uses the populated dependency overlay and a noncomputable section. All attempt logs and source patches are retained.'}
(out/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
r=runs['store-v3']
rows=['# Producer array-tag store migration','','Proof commit: '+proof+'.','',review,'',f'X86ProducerGprStore: pass; {r["seconds"]:.2f} seconds; peak PSS {r["peak_pss_kib"]:,} KiB. CPUs 16-19, two threads, 8 GiB guard; no cutoff.','39 public axiom queries pass without sorryAx or Lean.ofReduceBool; no new axiom.','','| Application | Before modules/declarations | After modules/declarations |','| --- | ---: | ---: |']
for app,v in bc.items():
 w=ac[app]; rows.append(f'| {app} | {v["modules"]}/{v["declarations"]} | {w["modules"]}/{w["declarations"]} |')
rows+=['','Counts are source inventory at the named commits. Zero stock-verifier loads and timing runs.','',boundary,'',next_step,'','No external blocker. The next dependency is the actual one-shot-loop execution.','']
text='\n'.join(rows); (out/'README.md').write_text(text); (d/'result.md').write_text(text+'\nReceipt: '+str(out.relative_to(root))+'/\n')
for name in ['run.py','PublicQueries.lean','compile-store.sh','compile-store-v2.sh','compile-store-v3.sh','compile-store.out','compile-store-v2.out','compile-store-v3.out','check-closure.sh','check-closure.out','check.py','proof-commit.out','start-head.txt','receipt.py']:
 shutil.copyfile(d/name,out/name)
shutil.copytree(d/'logs',out/'logs',dirs_exist_ok=True)
(d/'receipt-message.txt').write_text('Record producer array-tag store proof and loop handoff\n\nRetain the focused compile, 39 axiom queries, source inventory, attempt logs and exact continuation.\n')
print(json.dumps({'proof_commit':proof,'queries':qc,'before_counts':bc,'after_counts':ac,'receipt':str(out)}))
