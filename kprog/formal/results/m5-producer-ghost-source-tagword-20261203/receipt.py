from pathlib import Path
import subprocess,json,hashlib,re,shutil
root=Path('/workspaces/repository'); d=Path(__file__).parent
out=root/'kprog/formal/results/m5-producer-ghost-source-tagword-20261203';out.mkdir(parents=True,exist_ok=True)
def git(*a):return subprocess.check_output(['git',*a],cwd=root,text=True).strip()
before=(d/'start-head.txt').read_text().strip();proof=re.search(r'pushed ([0-9a-f]{40})',(d/'proof-commit.out').read_text()).group(1)
def counts(rev):
 prefix='kprog/formal/KProgFormal/ClightRefinement'
 paths=git('ls-tree','-r','--name-only',rev,'--',prefix).splitlines()
 decls=git('grep','-n','-E',r'^(private |protected |noncomputable )*(theorem|lemma)[[:space:]]',rev,'--',prefix).splitlines()
 result={}
 for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
  ps={p for p in paths if app in Path(p).name and p.endswith('.lean')}
  result[app]={'modules':len(ps),'declarations':sum(line.split(':',3)[1] in ps for line in decls)}
 return result
bc,ac=counts(before),counts(proof)
compiled={m:json.loads((d/'logs'/(m+'-v4.json')).read_text()) for m in ['X86ProducerAbiSource','X86ProducerGhostSource']}
qrecord=json.loads((d/'logs/closure.json').read_text());q=(d/'logs/closure.log').read_text()
for r in [*compiled.values(),qrecord]:
 assert r['exit']==0 and not r['memory_cutoff']
 for src,h in r['source_hashes'].items():
  p=Path(src);p=p if p.is_absolute() else root/'kprog/formal'/p
  assert hashlib.sha256(p.read_bytes()).hexdigest()==h
assert q.count('depends on axioms')==16 and 'sorryAx' not in q and 'Lean.ofReduceBool' not in q
next_step=('Start with kprog/formal/KProgFormal/ClightRefinement/X86ProducerGhostStore.lean: change Locals, type/size/name facts and write from Fin 12 assignments to the Fin 7 source rows (row 0 maps to source row 8; rows 1..6 map to source rows 2..7), all Mint64/Vlong zero. Use CC.Step.builtin and CC.VolatileStoreSem for the actual EF_vstore, preserving readbacks, separate-block frames, permissions and frontier. Account for the nonvolatile allocated-block premise from the real source environment. Then migrate X86ProducerGhostInitialize.lean: seven stores take 21 transitions and setup takes 36 (6+21+9). Derive the numeric Mint64 read at source row 8, carry it through provider/setup to HeaderViews/HeaderComplete, migrate downstream drafts, run the full dependency scan and retained 1,317-query suite. Pointer-valued unsigned-long ADD stays at its imported boundary.')
summary=('X86ProducerGhostSource matches the actual seven volatile stores: one shared tag word followed by six null-pointer locals. Its row domain is Fin 7 into Fin 19. The source identity and genuine surrounding 6/9-transition context cuts compile. X86ProducerAbiSource is marked noncomputable to rebuild against current exported identifiers; its original 187-assignment theorem compiles. Production code is unchanged.')
boundary=('X86ProducerGhostStore and X86ProducerGhostInitialize retain their old twelve-row contracts and have not been compiled in this step. The numeric tag-word read is not yet derived. Full dependency compilation and the 1,317-query suite remain pending.')
record={'before_head':before,'proof_commit':proof,'production_commit':None,'production_lines':{'added':0,'removed':0},'proof_lines':{'added':19,'removed':8},'before_counts':bc,'after_counts':ac,'count_kind':'application-specific source modules/theorem declarations; not full-build counts','compiler_receipts':compiled,'queries':qrecord,'closure_query_count':16,'sorryAx':False,'Lean_ofReduceBool':False,'new_axioms':0,'stock_verifier_loads':0,'timing_runs':0,'verification_tool_commit_used':None,'completed_step':'seven-store producer ghost source cut','complete_task':False,'next':next_step,'boundary':boundary,'external_blockers':[],'build_overlay':'/var/tmp/kprog-tmp/formal37/lean','prerequisite_artifacts':'formal36 prerequisite overlay, AbiSource and GhostSource freshly compiled; no full dependency scan','failed_attempts':'Source-v1 missing overlay module; Source-v2 stale ABI source constants; AbiSource-v3 requires noncomputable source definitions','diff_review':'two proof modules, +19/-8; exact seven original volatile builtins; source context cuts preserved; no new axiom or production change'}
(out/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
rows=['# Producer ghost source migration','',summary,'',f'Proof commit: {proof}. Production +0/-0; library proof +19/-8.','',boundary,'','Sixteen public closure queries pass without sorryAx or Lean.ofReduceBool. Existing CC.externalFunctionsSem and CC.inlineAssemblySem remain alongside propext, Classical.choice and Quot.sound. No new axiom.','','| Module | Result | Seconds | Peak PSS KiB |','| --- | --- | ---: | ---: |']
for m,r in compiled.items():rows.append(f'| {m} | pass | {r["seconds"]:.2f} | {r["peak_pss_kib"]:,} |')
rows+=['','One compiler on CPUs 16-19 under the inherited memory guard; no cutoff. The formal36 prerequisite overlay was reused with freshly built AbiSource and GhostSource. First attempts located missing overlay linkage and stale ABI artifacts; logs and source hashes are retained.','','| Application | Before modules/declarations | After modules/declarations |','| --- | ---: | ---: |']
for app,v in bc.items():rows.append(f'| {app} | {v["modules"]}/{v["declarations"]} | {ac[app]["modules"]}/{ac[app]["declarations"]} |')
rows+=['','Counts are source inventory at the named commits. Zero stock-verifier loads and timing runs.','','Focused diff review: two proof modules, +19/-8; exact original volatile builtin syntax and surrounding transitions; existing theorem statements preserved for the migrated source domain.','',next_step,'','No external blocker. Remaining proof work is the volatile store semantics, initializer composition, prefix read derivation, downstream migration and full scan.','']
(out/'README.md').write_text('\n'.join(rows));(d/'result.md').write_text('\n'.join(rows)+f'\nReceipt: {out.relative_to(root)}/\n')
for name in ['run.py','PublicQueries.lean','compile-source.sh','compile-source-v2.sh','compile-prereqs.sh','compile-v4.sh','check-closure.sh','receipt.py','compile-source.out','compile-source-v2.out','compile-prereqs.out','compile-v4.out','check-closure.out','proof-commit.out']:
 shutil.copyfile(d/name,out/name)
shutil.copytree(d/'logs',out/'logs',dirs_exist_ok=True)
print(json.dumps({'proof_commit':proof,'before_counts':bc,'after_counts':ac,'closure_queries':16,'receipt':str(out)}))
