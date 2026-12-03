from pathlib import Path
import subprocess,json,re,hashlib,shutil
root=Path('/workspaces/repository');formal=root/'kprog/formal';d=Path(__file__).parent
out=formal/'results/m5-producer-rax-tag-source-20261203';out.mkdir(parents=True,exist_ok=True)
def git(*a):return subprocess.check_output(['git',*a],cwd=root,text=True).strip()
before=(d/'start-head.txt').read_text().strip()
commits=[re.search(r'pushed ([0-9a-f]{40})',(d/n).read_text()).group(1) for n in ['proof-commit-input.out','proof-commit-source.out']]
names=['X86ProducerInputReturn','X86ProducerGprLayout','X86ProducerGprAddress']
paths=['kprog/formal/KProgFormal/ClightRefinement/'+n+'.lean' for n in names]
records={label:json.loads((d/'logs'/(label+'.json')).read_text()) for label in ['input-return-v2','X86ProducerGprLayout-v2','gpr-address-v3','closure','inspect-tag-v2']}
for r in records.values():
 assert r['exit']==0 and not r['memory_cutoff']
 for n,h in r['source_hashes'].items():
  p=Path(n);p=p if p.is_absolute() else formal/p
  assert hashlib.sha256(p.read_bytes()).hexdigest()==h
q=(d/'logs/closure.log').read_text();qc=int((d/'query-count.txt').read_text())
assert qc==37
assert len(re.findall("^'[^']+' (?:depends on axioms:|does not depend on any axioms)",q,re.M))==qc
assert 'sorryAx' not in q and 'Lean.ofReduceBool' not in q
fresh_axioms=re.findall(r'depends on axioms: \[(.*?)\]',q,re.S)
assert all(set(re.findall(r'(?:CC\.)?[A-Za-z][A-Za-z0-9_.]*',a))<= {'propext','Classical.choice','Quot.sound','CC.externalFunctionsSem','CC.inlineAssemblySem'} for a in fresh_axioms)
def counts(rev):
 prefix='kprog/formal/KProgFormal/ClightRefinement'
 ps=git('ls-tree','-r','--name-only',rev,'--',prefix).splitlines()
 ds=git('grep','-n','-E',r'^(private |protected |noncomputable )*(theorem|lemma)[[:space:]]',rev,'--',prefix).splitlines()
 result={}
 for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
  files={p for p in ps if app in Path(p).name and p.endswith('.lean')}
  result[app]={'modules':len(files),'declarations':sum(line.split(':',3)[1] in files for line in ds)}
 return result
bc,ac=counts(before),counts(commits[-1])
num=git('diff','--numstat',before,commits[-1],'--',*paths)
added=sum(int(l.split()[0]) for l in num.splitlines());removed=sum(int(l.split()[1]) for l in num.splitlines())
summary='The input-return continuation and GPR layout/address prerequisite modules compile against the migrated first-input overlay. InputReturn and GprLayout mark source-derived definitions noncomputable. GprAddress.source_tag now certifies the real array-cell tag lvalue inside its one-shot loop; arrayTagTarget records that original expression. The named-field address lemmas remain available as layout facts.'
review=f'Proof review: three library modules, +{added}/-{removed}; production +0/-0. Existing four-step input return, GPR offsets and address lemmas are unchanged. The corrected source certificate is checked by kernel equality against the actual export. No premise, successful-store assumption or axiom is added.'
boundary='This completes the input-return/layout/address prerequisite step and records the RAX tag-store source diagnosis. GprStore, RaxReturn, RaxPrefix and GprPrefix remain uncompiled against the migrated chain. The full dependency scan, including the 353 previously blocked modules, and retained 1,317-query suite remain pending. Twenty-seven queries use inherited artifacts, including retained downstream HeaderComplete; ten queries cover freshly rebuilt prerequisite theorems. These checks do not establish downstream source compilation. Pointer-valued unsigned-long ADD remains at its imported boundary.'
next_step='Start from KProgFormal/ClightRefinement/X86ProducerGprAddress.lean: prove the address of arrayTagTarget using cells_offset, source_layouts and X86RegisterLayout.tag_offset. Update X86ProducerGprStore.lean to use that actual tag lvalue (and Fin 19 source rows). In X86ProducerRaxReturn.lean compose the real Sloop tag update with its loop entry/break transitions and derive the execution count from that source. Then migrate X86ProducerRaxPrefix.lean and X86ProducerGprPrefix.lean to the added tagWord result, direct prefix Star closure, Fin 7 ghost names and Fin 19 source rows. Preserve row-eight shared-word reads through Outcome.frame and store frames. The pending-rax-consumers.patch retains unvalidated interface drafts; review them before applying. Use this receipt run.py with /var/tmp/kprog-tmp/formal42/lean, which has fresh InputReturn, GprLayout and GprAddress artifacts. Rebuild GprStore/RaxReturn/RaxPrefix rather than using inherited artifacts. Continue the later prefixes and full scan after this chain compiles.'
record={'before_head':before,'proof_commits':commits,'production_lines':{'added':0,'removed':0},'proof_lines':{'added':added,'removed':removed},'before_counts':bc,'after_counts':ac,'count_kind':'application-specific source modules/theorem declarations, not full-build counts','runs':records,'closure_query_count':qc,'fresh_query_count':10,'inherited_query_count':27,'sorryAx':False,'Lean_ofReduceBool':False,'new_axioms':0,'stock_verifier_loads':0,'timing_runs':0,'verification_tool_commit_used':None,'complete_task':False,'completed_step':'input-return/layout/address prerequisite migration and actual RAX tag source diagnosis','next':next_step,'boundary':boundary,'external_blockers':[],'build_overlay':'/var/tmp/kprog-tmp/formal42/lean','diff_review':review,'failed_attempts':'InputReturn initially lacked noncomputable; GprLayout initially lacked noncomputable; GprAddress source_tag expected a named direct assignment, whereas current source uses an array tag lvalue inside Sloop. Initial source inspector had elaborator context errors, fixed in the retained second run. All attempt logs are retained.'}
(out/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
rows=['# Producer RAX tag source prerequisites','',summary,'','Proof commits: '+', '.join(commits)+'.','',review,'',f'{qc} public axiom queries pass without sorryAx or Lean.ofReduceBool; no new axiom. Ten queries cover freshly rebuilt theorems.','','| Module | Result | Seconds | Peak PSS KiB |','| --- | --- | ---: | ---: |']
for label,name in [('input-return-v2','X86ProducerInputReturn'),('X86ProducerGprLayout-v2','X86ProducerGprLayout'),('gpr-address-v3','X86ProducerGprAddress')]:
 r=records[label];rows.append(f'| {name} | pass | {r["seconds"]:.2f} | {r["peak_pss_kib"]:,} |')
rows+=['','One compiler at a time on CPUs 16-19, two Lean threads, under the inherited 8 GiB guard; no cutoff. Wrapper lock wait is included in elapsed time.','','| Application | Before modules/declarations | After modules/declarations |','| --- | ---: | ---: |']
for app,v in bc.items():rows.append(f'| {app} | {v["modules"]}/{v["declarations"]} | {ac[app]["modules"]}/{ac[app]["declarations"]} |')
rows+=['','Counts are source inventory at the named commits. Zero stock-verifier loads and timing runs.','',boundary,'',next_step,'','No external blocker. The next proof dependency is the array-tag address/store and one-shot-loop execution.','']
(out/'README.md').write_text('\n'.join(rows));(d/'result.md').write_text('\n'.join(rows)+f'\nReceipt: {out.relative_to(root)}/\n')
for name in ['run.py','PublicQueries.lean','prepare.py','queries.py','query-count.txt','fix-input-return.py','fix-prerequisites.py','migrate-rax-prefix.py','fix-tag-source.py','InspectRaxTag.lean','pending-rax-consumers.patch','compile-prerequisites.sh','compile-prerequisites.out','compile-input-return.sh','compile-input-return.out','compile-chain.sh','compile-chain.out','compile-address.sh','compile-address.out','check-closure.sh','check-closure.out','inspect-tag.out','inspect-tag-v2.out','proof-commit-input.out','proof-commit-source.out','start-head.txt','receipt.py']:
 shutil.copyfile(d/name,out/name)
shutil.copytree(d/'logs',out/'logs',dirs_exist_ok=True)
(d/'receipt-message.txt').write_text('Record RAX tag source prerequisites and store migration boundary\n\nRetain three focused builds, 37 axiom queries, source inventory,\nraw failed attempts, array-tag source inspection and continuation drafts.\n')
print(json.dumps({'proof_commits':commits,'proof_lines':{'added':added,'removed':removed},'before_counts':bc,'after_counts':ac,'queries':qc,'receipt':str(out)}))
