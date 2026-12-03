from pathlib import Path
import subprocess,json,re,hashlib,shutil
repo=Path('/workspaces/repository');d=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal22')
out=repo/'kprog/formal/results/m5-shared-tagword-pointer-assignments-20261203'
out.mkdir(parents=True,exist_ok=True)
def git(*args):return subprocess.check_output(['git',*args],cwd=repo,text=True).strip()
proof=re.search(r'commit.sh: pushed ([a-f0-9]{40})',(d/'proof-commit.out').read_text())[1]
initial=(d/'start-head.txt').read_text().strip()
changed=git('diff','--name-only',initial,proof,'--','kprog/formal/KProgFormal/ClightRefinement').splitlines()
paths=git('ls-files','kprog/formal/KProgFormal/ClightRefinement').splitlines()
counts={}
for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
 ps=[p for p in paths if app in Path(p).name and p.endswith('.lean')]
 assert not any(app in Path(p).name for p in changed), (app,changed)
 counts[app]={'modules':len(ps),'declarations':sum(len(re.findall(r'(?m)^(?:(?:private|protected|noncomputable) )*(?:theorem|lemma)\s',(repo/p).read_text())) for p in ps)}
source='kprog/formal/KProgFormal/ClightRefinement/X86CallFrameClearWord.lean'
final=json.loads((d/'logs/pointer-v5.json').read_text());query=json.loads((d/'logs/pointer-queries.json').read_text());qlog=(d/'logs/pointer-queries.log').read_text()
assert final['exit']==query['exit']==0
assert not (d/'logs/pointer-v5.log').read_text().strip()
sourcehash=hashlib.sha256((repo/source).read_bytes()).hexdigest()
assert sourcehash==final['source_hashes'][str(repo/source)]
assert hashlib.sha256(subprocess.check_output(['git','show',proof+':'+source],cwd=repo)).hexdigest()==sourcehash
assert qlog.count('depends on axioms:')==17 and not any(x in qlog for x in ['sorryAx','Lean.ofReduceBool','error:'])
numstat=git('diff','--numstat',proof+'^',proof,'--',source).split()
next_step='Compose the nine primitive commands using X86CallFrameClearWord.source through both original nested loops. Use readWordPointer_step/load_step/copyWord_step/maskWord_step/insertZero_step/writeWordPointer_step/store_step/readPointer_step/clearPointer_step to replace X86CallFrameClear.execute/selected/stable_temps. Thread the numeric shared word through X86CallFrameComplete, migrate the 41 formal16 drafts and run the full dependency scan.'
receipt={'before_head':initial,'proof_commit':proof,'observed_head':git('rev-parse','HEAD'),
'before_counts':counts,'after_counts':counts,'production_lines':{'added':0,'removed':0},
'library_proof_lines':{'added':int(numstat[0]),'removed':int(numstat[1])},
'new_public_theorems':7,'new_assignment_transition_theorems':3,'new_library_modules':0,
'step':'All-six-slot source-specific pointer-reading assignment transitions and binding field layouts',
'complete_task':False,'new_library_scan':False,'public_queries':17,'sorryAx':False,'Lean_ofReduceBool':False,
'imported_semantic_axioms':['CC.externalFunctionsSem','CC.inlineAssemblySem'],
'compiler':final,'query_compiler':query,'source_sha256':sourcehash,
'stock_verifier_loads':0,'timing_runs':0,
'retained_library_public_queries':1317,'retained_library_queries_rerun':False,
'retained_library_queries_receipt':'kprog/formal/results/m5-config-byte-name-segments-20261203/receipt.json',
'retained_full_scan':{'modules':2166,'successful_builds':7,'reused':1804,'failed':2,'blocked':353,
'receipt':'kprog/formal/results/m5-full-library-migration-20261203/receipt.json'},
'next':next_step,'blockers':[]}
(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
for name in ['PublicQueries.lean','run.py','receipt.py']:
 shutil.copyfile(d/name,out/name)
(out/'logs').mkdir(exist_ok=True)
for p in (d/'logs').iterdir():
 if p.is_file():shutil.copyfile(p,out/'logs'/p.name)
rows=['# Shared tag-word pointer-reading assignments','',
'The existing X86CallFrameClearWord module proves source assignments 0, 5 and 7 for all six slots. The first two read the shared tag-word pointer at binding byte 64; the last reads the selected pointer at byte 16 + 8*slot. pointer_source checks the exact exported statements and their temporary names. The field layout certificates are now library theorems.','',
f'Proof commit: {proof}. Production +0/-0; library proof +{numstat[0]}/-{numstat[1]}. Seven public theorems added, including the three assignment transitions.','',
f'Seventeen public theorem axiom queries pass without sorryAx or Lean.ofReduceBool. Closures retain CC.externalFunctionsSem and CC.inlineAssemblySem where reported. Compilation: {final["seconds"]:.2f} seconds, peak PSS {final["peak_pss_kib"]:,} KiB; CPUs 16-19, one compiler, existing 8 GiB guard. Zero stock-verifier loads and timing runs.','',
'| Application | Before modules/declarations | After modules/declarations |','| --- | ---: | ---: |']
for app,v in counts.items():rows.append(f'| {app} | {v["modules"]}/{v["declarations"]} | {v["modules"]}/{v["declarations"]} |')
rows+=['','Application-specific module/theorem counts are unchanged; these are shared X86 helper proofs. The retained full scan and 1,317-query results are referenced in receipt.json. Neither scan was rerun during this step.','',next_step,'',
'Start from KProgFormal/ClightRefinement/X86CallFrameClearWord.lean, X86CallFrameClear.lean and X86CallFrameComplete.lean. Commands 0/5/7 now have assignment theorems; commands 2/3/4 have the numeric assignment theorems, and commands 1/6/8 have volatile builtin Step2 theorems. Loop composition must use the Step2 relation for volatile builtins. The source theorem preserves both original loop nests. Pointer-read memory premises for the later assignments must be preserved across the shared word store.','',
'Downstream drafts and scan driver: /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal16/pending-shared-tagword.patch, library-readonly.py, topo-guarded-initial.py and direct-cache.json. Pointer-valued unsigned-long ADD stays at its imported boundary.','']
(out/'README.md').write_text('\n'.join(rows))
(d/'result.md').write_text(f'''# Pointer-reading assignment proofs completed

Proof commit: {proof} (production +0/-0; library proof +{numstat[0]}/-{numstat[1]}).
Receipt: kprog/formal/results/m5-shared-tagword-pointer-assignments-20261203/.
All six slots: assignments 0/5 read tagw at binding byte 64; assignment 7 reads pointer at 16 + 8*slot. Exact exported statements checked. Seven public theorems added, including three assignment transitions.
Seventeen public theorem closures pass without sorryAx or Lean.ofReduceBool. Imported CC.externalFunctionsSem and CC.inlineAssemblySem retained where reported.
Compile {final["seconds"]:.2f} s; peak PSS {final["peak_pss_kib"]:,} KiB; CPUs 16-19; one compiler; existing 8 GiB guard.
Cilium 568/4661 -> 568/4661. BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0. Application-specific module/theorem counts; shared helper proof growth reported separately.

Exact next step: {next_step}
Start from kprog/formal/KProgFormal/ClightRefinement/X86CallFrameClearWord.lean, X86CallFrameClear.lean and X86CallFrameComplete.lean. All nine primitive commands now have transition theorems. Volatile builtin commands 1/6/8 use Step2; numeric and pointer-reading assignments use InternalRun. Preserve the binding field reads across the shared word store before composing the later assignments.
After frame composition: /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal16/pending-shared-tagword.patch, library-readonly.py, topo-guarded-initial.py and direct-cache.json.
Full scan and retained 1,317 closure queries were not rerun. Pointer-valued unsigned-long ADD stays at its imported boundary. Zero timing runs and stock-verifier loads. No external blocker or task-owned active compiler remains.
''')
print(json.dumps({'proof':proof,'counts':counts,'public_queries':17,'proof_lines':numstat[:2]}))
