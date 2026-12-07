from pathlib import Path
import json,shutil,datetime
R=Path('/workspaces/kprog-raw/agenerr130'); S=Path('/workspaces/repository/kprog/results/verify-tasks/agenerr130');S.mkdir(parents=True,exist_ok=True)
C=Path('/workspaces/.agent-state/kprog-lanes/coordinator'); now=datetime.datetime.now(datetime.timezone.utc)
e=R/'instruction-evidence.json'; rows=[]
if e.exists():
 x=json.loads(e.read_text());good=x['full_run_coverage_validated']
 state='Complete whole-run counters collected.' if good else 'Diagnostic returned; counter coverage requires inspection.'
 rows=x['top_regions'][:3] if good else []
else:state='Diagnostic running on Spark; collection pending.' if not (R/'collector-timeout').exists() else 'Collection deadline reached before the archive arrived.'
status=[]
for n in ['out','rc']:
 p=C/'spark-relay/res'/('agenerr130-1.'+n);status.append(n+'='+p.read_text().strip()[:300] if p.exists() else n+'=pending')
pids={n:{'pid':(R/(n+'.pid')).read_text().strip(),'process_present':Path('/proc/'+(R/(n+'.pid')).read_text().strip()).exists()} for n in ['server','collector'] if (R/(n+'.pid')).exists()}
text='''Whole-run instruction-counter collection for post-xKDiTz

Request: arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz (Tracee).
Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Application totals remain with the coordinator census.

Retained B and verification source: 8223ea2e2ddcc20b39c2e8b45f7303258dae3da3. Bytecode SHA256: 43ccd8d20c21ec521d0fdcf9dc41f7e5c500c09659f17aff17b6c2dd13bd850b. Read-only index lookup reused agenerr126's refusal: B32955, 16,777,217 processed instructions, 376-byte frame. The diagnostic leaves this indexed verdict unchanged; candidate generation and any ordinary load are recorded separately below.

The previous rotating capture covers only 823,469 final visits (4.908%). This task schedules the distinct whole-run processing-loop diagnostic requested by the coordinator, using aframe242's direct observer and the identical kernel digest, checker binary, retained B and request context. Runner and observer both name agenerr130_insn. Kernel, checker and B are unchanged. The counter reader covers every one of the 35,738 B slots. Whole-run evidence requires the recorded 16,777,217 visits, sequence 0..16,777,216, zero gaps and zero trace overruns. P-region attribution inherits the preceding generated-source BTF anchor within the same section; header mappings stay in that region, while generated-source records without a line number stay unmapped.

Local validation: both C inputs compile; synthetic instruction visits include B3 and B35737 with exact counts and sequence bounds. The three transfer inputs returned HTTP 200 at Workspace address 10.42.1.20:20330. Spark guest memory is 16 GiB, outside the generation-only 6 GiB limit. No timing run.

'''
text+='Status at '+now.isoformat()+': '+state+'\nRelay: '+', '.join(status)+'.\nWorkspace PIDs: '+json.dumps(pids)+'. Remote worker PID/log: /home/yunwei37/kprog-verify/agenerr130/worker.pid and worker.log. Expected remote completion: 5-15 minutes after relay pickup, with a 600-second guest bound. Archive: /workspaces/kprog-raw/agenerr130/agenerr130-diagnostic-result.tar.gz. The collector analyzes and commits the arriving result and stops only this task\'s transfer server after collection.\n\n'
if rows:
 text+='Three largest whole-run P regions:\n'
 for a in rows:text+=f"{a['P']}: {a['visits']} visits ({100*a['share']:.3f}%); leading B sites "+str([(b['B'],b['visits']) for b in a['hot_instructions'][:3]])+'.\n'
 text+='\nExact next step: In one current-master task worktree, restore the saved 8223ea2e2d prerequisites while retaining subsequent master changes, inspect the three measured regions in instruction-evidence.json and change their common largest lowering contributor together. Preserve source semantics and the <=512-byte frame. Generate only post-xKDiTz, compare against the retained B using bsame.py, then claim/load/add each different B once in a 16 GiB guest. Land only a named gain. Candidate status is recorded below.\nBlocker: compiler follow-up remains.\n'
else:
 text+='Exact next step: Once the existing relay request is picked up, collect its single diagnostic archive; run analyze.py once and inspect full_run_coverage_validated plus the three largest top_regions. Do not submit another diagnostic or reload this retained B for a verdict. The background collector performs this analysis and updates this receipt when the archive arrives. If the deadline has expired, retrieve the already-started worker outputs from Spark and run the prepared analysis without repeating the diagnostic. Then use those measured contributors for a semantics-preserving lowering change in one fresh current-master task worktree restoring the 8223ea2e2d prerequisites, generate only post-xKDiTz, bsame/claim/load/add each different B once and land only a named gain.\nBlocker: awaiting relay pickup or the running diagnostic output; the whole-run ranking is not yet available.\n'
if (R/'source-commit.txt').exists():
 text=text.split('Exact next step:',1)[0]
 sha=(R/'source-commit.txt').read_text().strip()
 if (R/'landing.done').exists():text=text.replace('Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1','Tracee named 2/3 -> 3/3; post-xKDiTz 0/1 -> 1/1')
 text+='\nCompiler follow-up: candidate '+sha+' (unlanded unless landing.done says otherwise) restores saved tag-layout/reset prerequisites and removes the slot-4 mask after its earlier dedicated dispatch arm. All tags, payload bytes and return conditions are preserved. Host equivalence checks passed 512 capacities, 1024 reset cases and 8192 executions.\n'
 for name in ['generate','pipeline','loadserver']:
  p=R/(name+'.pid')
  if p.exists():text+=name+' PID '+p.read_text().strip()+'; log '+str(R/(name+'.log'))+'.\n'
 for name,seconds in [('generate',900),('pipeline',1800)]:
  stamp=R/(name+'.pid')
  if stamp.exists():text+=name+' estimated finish/deadline '+datetime.datetime.fromtimestamp(stamp.stat().st_mtime+seconds,datetime.timezone.utc).isoformat()+' (generation is an estimate; pipeline has a finite 30-minute bound).\n'
 for name in ['generate.done','pipeline.done','pipeline.error','landing.done','worktree.done']:
  p=R/name
  if p.exists():text+=name+': '+p.read_text()[:1500].strip()+'.\n'
 if (R/'records.json').exists():
  rec=json.loads((R/'records.json').read_text())
  for key,x in rec.items():text+='Candidate request '+key+': '+str(x.get('status'))+'; comparison '+str(x.get('comparison'))+'; claim '+str(x.get('claim_rc'))+'; log '+str(x.get('log'))+'.\n'
 text+='Blocker: candidate generation or its first-verdict pipeline is still active unless pipeline.done records completion.\nExact compiler continuation: read pipeline.done or pipeline.error and records.json. The finite pipeline waits for the existing generation, performs bsame/frame/claim checks, loads only a different reserved B once on Spark, records its indexed verdict, then lands a named acceptance or saves/drops a refused candidate. No repeat generation or diagnostic is requested. Retain the worktree while its generator is active; its current creation was about 2026-12-07T00:55Z and the 3-hour TTL ends about 03:55Z.\n'
for p in [S/'README.md' ,S/'result.md',R/'result.md',C/'cx/agenerr130/result.md']:p.write_text(text)
for name in ['count_load.c','count_trace.c','diagnose.py','analyze.py','report.py','collector.py','retained-lookup.json','synthetic-counts.json','instruction-evidence.json','instruction-counts.tsv.gz','vlog.txt','local-validation.json','lowering-sites.json','driver.py','dispatch.py','load.py','loadserver.py','generate.sh','pipeline.py','check_tag_mapping.py','tag-check.json','source-commit.txt','verify-commit.txt','static-frame.json','records.json','verdict-summary.json','candidate-vlog.txt']:
 p=R/name
 if not p.exists():continue
 if name=='check_tag_mapping.py':
  (S/name).write_text(p.read_text().replace("ROOT=Path('/var/tmp/kprog-worktrees/kprog-agenerr130')","ROOT=Path(__file__).resolve().parents[4]"))
 else:shutil.copyfile(p,S/name)
if (R/'diagnostic').exists():
 for name in ['identity.json','counter.log','trace-stats.txt','event-format.txt']:
  p=R/'diagnostic'/name
  if p.exists():shutil.copyfile(p,S/name)
print(state)
for a in rows:print(a['P'],a['visits'],f"{100*a['share']:.3f}%")
