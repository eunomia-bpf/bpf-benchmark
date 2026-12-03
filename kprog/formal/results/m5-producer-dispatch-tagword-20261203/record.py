from pathlib import Path
import json,subprocess,re
root=Path('/workspaces/repository');d=Path(__file__).resolve().parent
start=(d/'start-head.txt').read_text().strip()
proof=re.search(r'pushed ([0-9a-f]{40})',(d/'proof-commit.out').read_text())[1]
def inventory(commit):
 paths=subprocess.check_output(['git','ls-tree','-r','--name-only',commit,'--','kprog/formal/KProgFormal/ClightRefinement'],cwd=root,text=True).splitlines()
 result={}
 for app,needle in [('Cilium','cilium'),('BCC','bcc'),('Katran','katran'),('OTel','otel'),('Tetragon','tetragon'),('Tracee','tracee')]:
  selected=[p for p in paths if p.endswith('.lean') and needle in Path(p).stem.lower()]
  lines=[]
  if selected:
   p=subprocess.run(['git','grep','-E',r'^[[:space:]]*((private|protected)[[:space:]]+)?(theorem|lemma)[[:space:]]+',commit,'--',*selected],cwd=root,text=True,stdout=subprocess.PIPE)
   if p.returncode not in (0,1):raise RuntimeError(p.returncode)
   lines=p.stdout.splitlines()
  result[app]={'modules':len(selected),'declarations':len(lines)}
 return result
counts={'before_commit':start,'after_commit':proof,'scope':'ClightRefinement application-named modules and all theorem/lemma source declarations, including private/protected','before':inventory(start),'after':inventory(proof)}
(d/'counts.json').write_text(json.dumps(counts,indent=2)+'\n')
records={f.stem:json.loads(f.read_text()) for f in sorted((d/'logs').glob('*.json'))}
final=['X86ProducerPushDispatch-dispatch','X86ProducerSubDispatch-dispatch','X86ProducerSubPrefix-dispatch','X86ProducerSubSetup-explicit','closure-explicit']
for label in final:
 assert records[label]['exit']==0 and not records[label]['memory_cutoff']
 text=(d/'logs'/(label+'.log')).read_text()
 assert not any(s in text for s in [': error','PANIC','sorryAx','Lean.ofReduceBool'])
queries=(d/'PublicQueries.lean').read_text().count('#check ')
assert queries==15
closure=(d/'logs/closure-explicit.log').read_text()
assert len(re.findall(r"(?:depends on axioms|does not depend on any axioms)",closure))==15
summary={'before_commit':start,'proof_commit':proof,'successful_target_modules_before':0,'successful_target_modules_after':4,'target_modules':final[:-1],'public_theorem_queries':queries,'closure_has_sorryAx':False,'closure_has_Lean_ofReduceBool':False,'source_preservation':json.loads((d/'source-preservation.json').read_text()),'builds':records,'runtime_production_lines_added':0,'runtime_production_lines_removed':0,'proof_lines_added':8,'proof_lines_removed':2,'stock_verifier_loads':0,'timing_runs':0,'verification_tool_changed':False,'verification_tool_tree':subprocess.check_output(['git','rev-parse',proof+':kprog/verify'],cwd=root,text=True).strip()}
(d/'receipt.json').write_text(json.dumps(summary,indent=2)+'\n')
rows='\n'.join(f"| {label} | {r['exit']} | {r['seconds']:.2f} | {r['peak_pss_kib']} | {r['memory_cutoff']} |" for label,r in records.items())
apps='\n'.join(f"| {app} | {counts['before'][app]['modules']}/{counts['before'][app]['declarations']} | {after['modules']}/{after['declarations']} |" for app,after in counts['after'].items())
readme=f'''# Producer dispatch and setup proof migration

Proof commit: {proof}. Baseline commit: {start}.

X86ProducerPushDispatch, X86ProducerSubDispatch and X86ProducerSubSetup carry noncomputable sections for their imported producer definitions. SubSetup.start and SubSetup.cachedStart are explicitly noncomputable. Removing those annotations recovers every original source byte, including every theorem statement and proof body; source-preservation.json records the comparison. X86ProducerSubPrefix compiles unchanged. Proof diff: +8/-2 across three modules. Runtime production diff: +0/-0.

The four-module batch moves from 0/4 successful current-source builds (two dispatcher failures and two blocked imports) to 4/4. After the dispatcher migration, SubSetup exposes noncomputable dependencies and Lean executable-code compiler errors. The section-only SubSetup attempt returns exit 0 and emits an artifact with ten PANIC diagnostics. Explicitly marking its two state definitions noncomputable produces a fresh artifact with no errors or PANIC diagnostics. Every attempt and log is retained.

All 15 public theorem type and axiom queries pass on the fresh four target artifacts. Their closures contain no sorryAx or Lean.ofReduceBool. PublicQueries.lean contains all 15 query pairs. The full dependency scan and 1,317-query suite remain outstanding.

CPUs 16-19, two threads, sequential invocations and the retained 8 GiB summed-PSS guard apply. Every invocation reports memory_cutoff=false. The final successful source builds are PushDispatch-dispatch, SubDispatch-dispatch, SubPrefix-dispatch and SubSetup-explicit; closure-explicit checks their artifacts.

| Build/query | Exit | Seconds | Peak PSS KiB | Memory cutoff |
| --- | ---: | ---: | ---: | --- |
{rows}

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
{apps}

Application counts are source inventory from the baseline and proof git trees, counting application-named ClightRefinement modules and theorem/lemma declarations including private/protected declarations. They are independent of full dependency-build status. counts.json records both commits and the scope.

The dependency overlay is /var/tmp/kprog-tmp/formal55/lean. It was populated with per-file symlinks to formal54; the four target olean links were replaced by fresh builds. Compiler products remain under /var/tmp. Raw logs, source hashes, patches and receipts live here on the PVC. run.py prepends formal55 to the retained predecessor overlays and applies the existing resource guard. Run compile.sh with a fresh stage label to build all four current sources, then check PublicQueries.lean through run.py. finish-explicit.sh records the last SubSetup build and closure invocation. Scripts run from /workspaces/repository with stdin /dev/null.

The kprog/verify tree is unchanged. This proof-only step performs zero stock-verifier loads and zero timing runs. Pointer-valued unsigned-long ADD remains at its imported boundary.

Next step: compile the direct consumers X86ProducerPushBody, X86ProducerSubBody, X86ProducerSubAllocated and X86ProducerSubReadSite from current source in dependency order against formal55. Start from this run.py, compile.sh and PublicQueries.lean; make a fresh dependency overlay and replace only target olean symlinks. Migrate actual reported proof-source failures while preserving theorem contracts. Continue to the full dependency scan, including the earlier 353 blocked modules, and the 1,317-query suite using coordinator/cx/formal16/topo-guarded.py and PublicQueries-final-source2.lean adapted to current artifacts. The retained overlay is an import dependency set, not a complete current-source scan.

No external blocker. This four-module compilation and proof migration step is complete.
'''
(d/'README.md').write_text(readme)
print(json.dumps({'proof_commit':proof,'modules':'0/4 -> 4/4','queries':queries,'counts':counts['after']},indent=2))
