from pathlib import Path
import subprocess,json,re,hashlib,shutil
repo=Path('/workspaces/repository');d=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal21')
out=repo/'kprog/formal/results/m5-shared-tagword-numeric-assignments-20261203'
out.mkdir(parents=True,exist_ok=True)
def git(*args):return subprocess.check_output(['git',*args],cwd=repo,text=True).strip()
proof=re.search(r'commit.sh: pushed ([a-f0-9]{40})',(d/'proof-commit.out').read_text())[1]
initial=json.loads((d/'logs/assign-v1.json').read_text())['start_head']
changed=git('diff','--name-only',initial,proof,'--','kprog/formal/KProgFormal/ClightRefinement').splitlines()
paths=git('ls-files','kprog/formal/KProgFormal/ClightRefinement').splitlines()
counts={}
for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
 ps=[p for p in paths if app in Path(p).name and p.endswith('.lean')]
 assert not any(app in Path(p).name for p in changed), (app,changed)
 counts[app]={'modules':len(ps),'declarations':sum(len(re.findall(r'(?m)^(?:(?:private|protected|noncomputable) )*(?:theorem|lemma)\s',(repo/p).read_text())) for p in ps)}
source='kprog/formal/KProgFormal/ClightRefinement/X86CallFrameClearWord.lean'
final=json.loads((d/'logs/assign-final.json').read_text());query=json.loads((d/'logs/assign-queries.json').read_text());qlog=(d/'logs/assign-queries.log').read_text()
assert final['exit']==query['exit']==0
assert not (d/'logs/assign-final.log').read_text().strip()
sourcehash=hashlib.sha256((repo/source).read_bytes()).hexdigest()
assert sourcehash==final['source_hashes'][str(repo/source)]
assert hashlib.sha256(subprocess.check_output(['git','show',proof+':'+source],cwd=repo)).hexdigest()==sourcehash
assert qlog.count('depends on axioms:')==10 and not any(x in qlog for x in ['sorryAx','Lean.ofReduceBool','error:'])
numstat=git('diff','--numstat',proof+'^',proof,'--',source).split()
next_step='Prove source assignments 0/5 reading the shared tag-word pointer at binding offset 64 and assignment 7 reading the selected pointer at binding offset 16 + 8*slot. Compose these with X86CallFrameClearWord load_step/copyWord_step/maskWord_step/insertZero_step/store_step/clearPointer_step through both original nested loops to replace X86CallFrameClear.execute/selected/stable_temps. Then thread the numeric shared word through X86CallFrameComplete, migrate the 41 formal16 retained drafts and run the full dependency scan.'
receipt={'before_head':initial,'proof_commit':proof,'observed_head':git('rev-parse','HEAD'),
 'before_counts':counts,'after_counts':counts,'production_lines':{'added':0,'removed':0},
 'library_proof_lines':{'added':int(numstat[0]),'removed':int(numstat[1])},
 'new_public_theorems':3,'new_library_modules':0,
 'step':'All-six-slot source-specific numeric assignment transitions, with exact four-bit mask and zero insertion',
 'complete_task':False,'new_library_scan':False,'public_queries':10,'sorryAx':False,'Lean_ofReduceBool':False,
 'imported_semantic_axioms':['CC.externalFunctionsSem','CC.inlineAssemblySem'],
 'compiler':final,'query_compiler':query,'source_sha256':sourcehash,
 'stock_verifier_loads':0,'timing_runs':0,
 'retained_library_public_queries':1317,'retained_library_queries_rerun':False,
 'retained_library_queries_receipt':'kprog/formal/results/m5-config-byte-name-segments-20261203/receipt.json',
 'retained_full_scan':{'modules':2166,'successful_builds':7,'reused':1804,'failed':2,'blocked':353,
 'receipt':'kprog/formal/results/m5-full-library-migration-20261203/receipt.json'},
 'next':next_step,'blockers':[]}
(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
for name in ['PublicQueries.lean','run.py','receipt.py','check-final.sh','InspectClear.lean']:
 shutil.copyfile(d/name,out/name)
(out/'logs').mkdir(exist_ok=True)
for p in (d/'logs').iterdir():
 if p.is_file():shutil.copyfile(p,out/'logs'/p.name)
rows=['# Shared tag-word numeric clearing assignments','',
'The existing X86CallFrameClearWord module now proves the three original numeric assignments for all six slots. copyWord_step copies the volatile read result. maskWord_step computes word AND NOT (15 shifted by 4 times slot). insertZero_step proves that the original zero-tag insertion keeps the numeric word unchanged. numeric_source checks the exact exported assignments, including their source-specific temporary names.','',
f'Proof commit: {proof}. Production +0/-0; library proof +{numstat[0]}/-{numstat[1]}. Three public theorems added to the existing module.','',
f'Ten public axiom queries pass without sorryAx or Lean.ofReduceBool. Their closures retain the imported CC.externalFunctionsSem and CC.inlineAssemblySem axioms where reported. Compilation: {final["seconds"]:.2f} seconds, peak PSS {final["peak_pss_kib"]:,} KiB, CPUs 16-19, one compiler, existing 8 GiB guard. Zero stock-verifier loads and timing runs.','',
'| Application | Before modules/declarations | After modules/declarations |','| --- | ---: | ---: |']
for app,v in counts.items():rows.append(f'| {app} | {v["modules"]}/{v["declarations"]} | {v["modules"]}/{v["declarations"]} |')
rows+=['','The retained full-scan and 1,317-query results are referenced in receipt.json. This step adds no full-scan or retained-query rerun result.','',next_step,'',
'Start from KProgFormal/ClightRefinement/X86CallFrameClearWord.lean, X86CallFrameClear.lean and X86CallFrameComplete.lean. Layout certificates: results/m5-shared-tagword-clear-boundary-20261203/ClearBoundary.lean. Downstream drafts and scan driver: /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal16/pending-shared-tagword.patch, library-readonly.py, topo-guarded-initial.py and direct-cache.json.','']
(out/'README.md').write_text('\n'.join(rows))
(d/'result.md').write_text(f'''# Numeric clearing assignments completed

Proof commit: {proof} (production +0/-0; library proof +{numstat[0]}/-{numstat[1]}).
Receipt: kprog/formal/results/m5-shared-tagword-numeric-assignments-20261203/.
Ten public axiom queries pass without sorryAx or Lean.ofReduceBool. Three new public assignment transition theorems cover all six slots; exact exported ASTs, mask and zero insertion checked.
Compile {final["seconds"]:.2f} s; peak PSS {final["peak_pss_kib"]:,} KiB; CPUs 16-19; one compiler; existing 8 GiB guard. Zero timing runs and stock-verifier loads.
Cilium 568/4661 -> 568/4661. BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0.

Exact next step: {next_step}
Start from kprog/formal/KProgFormal/ClightRefinement/X86CallFrameClearWord.lean, X86CallFrameClear.lean and X86CallFrameComplete.lean; layout certificates kprog/formal/results/m5-shared-tagword-clear-boundary-20261203/ClearBoundary.lean. The helper's source theorem retains both loop nests; assignments 0 and 5 read tagw, 7 reads pointer. Existing numeric commands are 2/3/4. A loop composition must use Step2 for the volatile builtins, since doStep does not perform these external actions.
After frame composition start from /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal16/pending-shared-tagword.patch, library-readonly.py, topo-guarded-initial.py and direct-cache.json.
Full scan and retained 1,317 closure queries were not rerun. Pointer-valued unsigned-long ADD stays at its imported boundary. No external blocker or task-owned active compiler remains.
''')
print(json.dumps({'proof':proof,'counts':counts,'public_queries':10,'next':next_step}))
