from pathlib import Path
import subprocess,json,re,hashlib,shutil
repo=Path('/workspaces/repository');d=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal24')
out=repo/'kprog/formal/results/m5-shared-tagword-writable-clear-20261203'
out.mkdir(parents=True,exist_ok=True)
def git(*args):return subprocess.check_output(['git',*args],cwd=repo,text=True).strip()
proof=git('log','-1','--format=%H','--','kprog/formal/KProgFormal/ClightRefinement/X86CallFrameClear.lean')
initial=(d/'start-head.txt').read_text().strip()
source='kprog/formal/KProgFormal/ClightRefinement/X86CallFrameClear.lean'
def counts_at(rev):
 prefix='kprog/formal/KProgFormal/ClightRefinement'
 paths=git('ls-tree','-r','--name-only',rev,'--',prefix).splitlines()
 lines=git('grep','-n','-E',r'^(private |protected |noncomputable )*(theorem|lemma)[[:space:]]',rev,'--',prefix).splitlines()
 result={}
 for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
  ps={p for p in paths if app in Path(p).name and p.endswith('.lean')}
  result[app]={'modules':len(ps),'declarations':sum(line.split(':',3)[1] in ps for line in lines)}
 return result
before=counts_at(initial);after=counts_at(proof)
compiler=json.loads((d/'logs/clear-v2.json').read_text());query=json.loads((d/'logs/clear-queries.json').read_text())
s=git('show',proof+':'+source)+'\n'
sourcehash=hashlib.sha256(subprocess.check_output(['git','show',proof+':'+source],cwd=repo)).hexdigest()
assert compiler['exit']==query['exit']==0
assert sourcehash==compiler['source_hashes']['KProgFormal/ClightRefinement/X86CallFrameClear.lean']
qlog=(d/'logs/clear-queries.log').read_text()
assert qlog.count('depends on axioms:')==22 and not any(t in qlog for t in ['sorryAx','Lean.ofReduceBool','error:'])
assert before==after
stat=git('diff','--numstat',proof+'^',proof,'--',source).split()
next_step='Migrate X86CallFrameComplete.lean: replace byte-tag headerOffset reads with binding+64 shared-word and pointerOffset slot reads, track the numeric shared word and its readback through View/stage_run and the six-stage chain, carry nonvolatile-block hypotheses, and replace InternalRun composition with CC.Star (CC.Step2 ge). Use X86CallFrameClear.execute/selected and the exported temps/stable_temps aliases, which now take word. Then migrate the 41 formal16 drafts and run the full dependency scan and closure suite.'
receipt={'before_head':initial,'proof_commit':proof,'before_counts':before,'after_counts':after,
'count_kind':'application-specific source modules/theorem declarations, not a new full-library build',
'production_lines':{'added':0,'removed':0},'library_proof_lines':{'added':int(stat[0]),'removed':int(stat[1])},
'migrated_modules':['KProgFormal.ClightRefinement.X86CallFrameClear'],
'compiler':compiler,'queries':query,'closure_query_count':22,'unique_theorems_queried':21,
'sorryAx':False,'Lean_ofReduceBool':False,'imported_semantic_axioms':['CC.externalFunctionsSem','CC.inlineAssemblySem'],
'source_sha256':sourcehash,'full_scan_rerun':False,'retained_1317_query_suite_rerun':False,
'stock_verifier_loads':0,'timing_runs':0,'complete_task':False,'next':next_step,'blockers':[]}
(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
for name in ['run.py','PublicQueries.lean','receipt.py','land.out']:shutil.copyfile(d/name,out/name)
(out/'logs').mkdir(exist_ok=True)
for p in (d/'logs').iterdir():
 if p.is_file():shutil.copyfile(p,out/'logs'/p.name)
rows=['# Shared tag-word clearing from writable rights','',
'X86CallFrameClear.execute constructs both Mint64 stores from the initial writable rights and retains exact numeric shared-word and null-pointer readbacks, permissions, nextblock and the outside-target memory frame. X86CallFrameClear.selected composes the original guard with the nested volatile clearing loops using CC.Star over CC.Step2. The temps and stable_temps exports use the original nine-command temporaries.','',
f'Proof commit: {proof}. Production +0/-0; library proof +{stat[0]}/-{stat[1]}.','',
f'The migrated module compiles in {compiler["seconds"]:.2f} seconds with peak PSS {compiler["peak_pss_kib"]:,} KiB. Twenty-two closure queries (21 unique theorems) pass without sorryAx or Lean.ofReduceBool. Existing CC.externalFunctionsSem and CC.inlineAssemblySem remain in the closures. CPUs 16-19, one compiler, existing 8 GiB guard.','',
'| Application | Before modules/declarations | After modules/declarations |','| --- | ---: | ---: |']
for app,v in before.items():rows.append(f'| {app} | {v["modules"]}/{v["declarations"]} | {after[app]["modules"]}/{after[app]["declarations"]} |')
rows+=['','Counts are source inventory at the two named commits. The full dependency scan and retained 1,317-query suite remain pending. Zero stock-verifier loads and timing runs.','',
'Compilation used an isolated worktree artifact overlay. The first attempt stopped at import lookup before elaboration; the second used symlinked unchanged dependency artifacts and compiled the migrated source. Both logs are retained. The worktree was landed and removed. run.py records that build root for provenance; a new worktree is needed to rerun it.','',next_step,'',
'Start from kprog/formal/KProgFormal/ClightRefinement/X86CallFrameComplete.lean and X86CallFrameClear.lean. The removed byte-tag source/header_offset/headerOffset names describe the old layout; use X86CallFrameClearWord.source, pointerOffset and pointer_offset_exact for the shared-word layout.','',
'Downstream drafts and scan drivers: /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal16/pending-shared-tagword.patch, library-readonly.py, topo-guarded-initial.py and direct-cache.json. Pointer-valued unsigned-long ADD remains at its imported boundary. No external blocker.','']
(out/'README.md').write_text('\n'.join(rows))
(d/'result.md').write_text('\n'.join(rows)+f'\nReceipt: {out.relative_to(repo)}/\nNo task-owned compiler remains active.\n')
print(json.dumps({'proof':proof,'before_counts':before,'after_counts':after,'proof_lines':stat[:2],'receipt_files':len(list(out.glob('**/*')))}))
