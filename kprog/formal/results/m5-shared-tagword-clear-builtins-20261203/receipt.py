from pathlib import Path
import json,subprocess,re,hashlib,shutil
repo=Path('/workspaces/repository');d=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal20')
out=repo/'kprog/formal/results/m5-shared-tagword-clear-builtins-20261203';out.mkdir(parents=True,exist_ok=True)
proof=re.search(r'commit.sh: pushed ([a-f0-9]{40})',(d/'proof-commit.out').read_text())[1]
def git(*args):return subprocess.check_output(['git',*args],cwd=repo,text=True).strip()
initial=json.loads((d/'logs/word-v1.json').read_text())['start_head']
paths=git('ls-files','kprog/formal/KProgFormal/ClightRefinement').splitlines()
changed=git('diff','--name-only',initial,proof,'--','kprog/formal/KProgFormal/ClightRefinement').splitlines()
counts={}
for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
 ps=[p for p in paths if app in Path(p).name and p.endswith('.lean')]
 assert not any(app in Path(p).name for p in changed)
 counts[app]={'modules':len(ps),'declarations':sum(len(re.findall(r'(?m)^(?:(?:private|protected|noncomputable) )*(?:theorem|lemma)\s',(repo/p).read_text())) for p in ps)}
source=repo/'kprog/formal/KProgFormal/ClightRefinement/X86CallFrameClearWord.lean'
final=json.loads((d/'logs/word-final.json').read_text());query=json.loads((d/'logs/word-queries.json').read_text());qlog=(d/'logs/word-queries.log').read_text()
assert final['exit']==query['exit']==0
assert hashlib.sha256(source.read_bytes()).hexdigest()==final['source_hashes'][str(source)]
assert qlog.count('depends on axioms:')==7 and not any(x in qlog for x in ['sorryAx','Lean.ofReduceBool','error:'])
next_step='Use X86CallFrameClearWord source/load_step/store_step/clearPointer_step to migrate X86CallFrameClear.execute: evaluate the six assignments, clear the selected 4-bit tag nibble in one numeric word, compose both loops, and preserve the other nibbles. Then migrate X86CallFrameComplete View/Separated/stage_run and the 41 formal16 downstream drafts before the full dependency scan.'
receipt={'before_head':initial,'proof_commit':proof,'observed_head':git('rev-parse','HEAD'),'before_counts':counts,'after_counts':counts,
 'production_lines':{'added':0,'removed':0},'library_proof_lines':{'added':129,'removed':0},
 'step':'Exact source decomposition and volatile shared-tag-word and pointer builtin transitions for all six clearing slots',
 'complete_task':False,'new_library_scan':False,'public_queries':7,'sorryAx':False,'Lean_ofReduceBool':False,
 'compiler':final,'query_compiler':query,'retained_library_public_queries':1317,
 'retained_library_queries_receipt':'kprog/formal/results/m5-config-byte-name-segments-20261203/receipt.json',
 'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'stock_verifier_loads':0,'timing_runs':0,
 'retained_full_scan':{'modules':2166,'successful_builds':7,'reused':1804,'failed':2,'blocked':353,
 'receipt':'kprog/formal/results/m5-full-library-migration-20261203/receipt.json'},
 'next':next_step,'blockers':[]}
(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
for name in ['PublicQueries.lean','run.py','receipt.py']:
 shutil.copyfile(d/name,out/name)
(out/'logs').mkdir(exist_ok=True)
for p in (d/'logs').iterdir():
 if p.is_file():shutil.copyfile(p,out/'logs'/p.name)
lines=['# Shared tag-word clearing builtin transitions','',
'The library module X86CallFrameClearWord proves the exact original nesting and nine primitive commands for all six slots. Its three Step2 derivations execute the Mint64 volatile read, updated numeric-word store and null-pointer store. Each derivation uses the imported nonvolatile-block rule and retains the memory read or store premise. Source-specific temporary identifiers are checked at every slot.','',
'Seven public theorem axiom queries pass with neither sorryAx nor Lean.ofReduceBool. The three builtin derivations retain the imported CC.externalFunctionsSem and CC.inlineAssemblySem axioms in their printed closures. Compilation used CPUs 16-19, one compiler and the existing 8 GiB guard: 1.56 seconds, peak PSS 1,796,185 KiB.','',
f'Proof commit: {proof}. Production +0/-0; library proofs +129/-0. Zero stock-verifier loads and timing runs.','',
'| Application | Before modules/declarations | After modules/declarations |','| --- | ---: | ---: |']
for app,v in counts.items():lines.append(f"| {app} | {v['modules']}/{v['declarations']} | {v['modules']}/{v['declarations']} |")
lines+=['','The named-application inventory is unchanged. The new x86 helper adds one library module and seven public theorems. The predecessor full scan and its 353 blocked modules are retained in receipt.json; this step makes no new full-scan claim.','',next_step,'']
(out/'README.md').write_text('\n'.join(lines))
(d/'result.md').write_text(f'''# Shared tag-word builtin proof completed

Proof commit: {proof} (library proof +129/-0; production +0/-0).
Receipt: kprog/formal/results/m5-shared-tagword-clear-builtins-20261203/.
Seven public closure queries pass without sorryAx or Lean.ofReduceBool. Compile 1.56 s, peak PSS 1,796,185 KiB, existing 8 GiB guard, CPUs 16-19.
Cilium 568/4661 -> 568/4661; BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0. New x86 helper: +1 module, +7 public theorems. Zero timing runs and stock-verifier loads.

Exact next step: {next_step}
Start from kprog/formal/KProgFormal/ClightRefinement/X86CallFrameClearWord.lean (new checked primitives), X86CallFrameClear.lean and X86CallFrameComplete.lean. The source theorem exposes command indices 0/2/3/4/5/7 for the six assignments; wordValue uses valueIdent, which differs per slot. Original 4-bit nibble mask and zero-insertion assignments still need evaluation. Existing layouts are in the formal19 ClearBoundary.lean receipt. After frame composition, use /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal16/pending-shared-tagword.patch, library-readonly.py, topo-guarded-initial.py and direct-cache.json.
Full-library completion remains open; no fresh full scan or retained 1317-query rerun in this session. No external blocker or active task-owned compiler remains. Pointer-valued unsigned-long ADD stays at its imported boundary.
''')
print(json.dumps({'proof_commit':proof,'counts':counts,'queries':7,'new_library_module':1,'full_scan_complete':False}))
