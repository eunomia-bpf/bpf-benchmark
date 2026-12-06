from pathlib import Path
import csv,json,collections,datetime,subprocess,sys
R=Path('/workspaces/kprog-raw/aframe163');D=Path('/workspaces/repository/kprog/results/verify-tasks/aframe163');D.mkdir(parents=True,exist_ok=True)
b=json.loads((R/'before.json').read_text());rec=json.loads((R/'records.json').read_text()) if (R/'records.json').exists() else {};jobs=json.loads((R/'jobs.json').read_text());source=(R/'source-commit.txt').read_text().strip();verify=(R/'verify-commit.txt').read_text().strip();rows={k:v.split('\t') for k,v in b['requests'].items()};retained=set(b['retained_acceptances']);states=collections.Counter(x['status'] for x in rec.values());states['pending-generation']=len(b['selected'])-len(rec);actual=[x for x in rec.values() if x.get('mode')=='one-changed-B-load'];complete=(R/'driver.done').exists();pids={p.stem:p.read_text().strip() for p in R.glob('*.pid')};now=datetime.datetime.now(datetime.timezone.utc).isoformat()
with (D/'counts.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['application','retained_before','retained_after','manifest_total','selected','new_source_accepted','new_source_refused','pending_or_other'])
 for app in sorted({r[1] for r in rows.values()}):
  keys={k for k,v in rows.items() if v[1]==app};selected=keys&set(b['selected']);accepted=sum(rec.get(k,{}).get('status')=='accepted' for k in selected);refused=sum(rec.get(k,{}).get('status')=='refused' for k in selected)
  w.writerow([app,len(keys&retained),len(keys&retained),len(keys),len(selected),accepted,refused,len(selected)-accepted-refused])
with (D/'programs.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['request','application','retained_stack_depth','retained_object_frame','master_direct_frame','comparison','status','mode','first_refusal_instruction','processed','source_commit','verify_commit','B','retained_B','log'])
 for k in b['selected']:
  x=rec.get(k,{});old=b['previous'][k];master=x.get('master_frame',{});previous=x.get('retained_object_frame') or {};instruction='';processed=''
  if x.get('log'):
   p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',x['log']],stdin=subprocess.DEVNULL,capture_output=True,text=True);v=p.stdout.strip();(D/(k+'.vlog.txt')).write_text(v+'\n');parts=v.split('\t');instruction=parts[2] if len(parts)>2 and x.get('status')=='refused' else '';processed=next((v.split('=',1)[1] for v in parts if v.startswith('processed=')),'')
  w.writerow([k,rows[k][1],old['retained_stack'],previous.get('max_frame',''),master.get('max_frame',''),x.get('comparison',''),x.get('status','pending-generation'),x.get('mode',''),instruction,processed,source,verify,x.get('B',''),old['object'],x.get('log','')])
for n in ['accepted-inventory.json','before.json','retained-vlog.tsv','records.json','jobs.json','source-commit.txt','verify-commit.txt','scan.py','append-receipt.py','prepare.py','generate.sh','generate-extra.sh','driver.py','run-driver.py','load.py','server.py','frame.py','report.py','cleanup-guard.py']:
 if (R/n).exists():(D/n).write_bytes((R/n).read_bytes())
(D/'processes.json').write_text(json.dumps(pids,indent=2)+'\n')
err=(R/'pipeline-error.txt').read_text() if (R/'pipeline-error.txt').exists() else 'none recorded'
text=f'''Arm64 retained-acceptance frame review aframe163

Snapshot {now}. Generation source {source} is landed master and includes 0f7d290a8f. Verification source {verify}. Production changes: zero. This task is the requested exception to the ordinary accepted-request generation exclusion: it reviews frames near the bound after the destination-word packed-tag update.

The retained inventory contains {len(retained)} accepted requests from the verdict index, the retained census and task receipts. Every inventory log was summarized with vlog.py. The selected cohort is {len(b['selected'])} requests at 400 bytes or more: 38 Tracee, 16 Tetragon and 2 Cilium. The remaining 204 accepted requests receive zero generation and zero load. post-X3m69G retains its aplimit2 cross-request equivalent-B acceptance and is included. Eleven Tetragon census object paths were resolved to atetcopy25/rest-gen and their full-object hashes matched the accepted census records. Each original verdict stays with its B and generation source.

Retained application counts before -> after: BCC 23/23 -> 23/23; Cilium 27/28 -> 27/28; Katran 1/1 -> 1/1; OTel 6/13 -> 6/13; Tetragon 66/115 -> 66/115; Tracee 137/169 -> 137/169. Total 260/349 -> 260/349. These counts preserve earlier acceptances; counts.tsv separately gives the selected new-source verdicts. Snapshot cohort states: {dict(states)}. Actual new loads: {len(actual)}. programs.tsv records retained checker depths, emitted frame measurements, canonical B comparison and each new-source verdict.

Retained stack depth is the checker's reported per-subprogram depth string. Emitted frame measurement is the maximum direct r10 memory offset or constant r10-derived address per executable section, with section-relative B instruction evidence in records.json; it is not a replacement for checker call-chain accounting. Canonical comparison uses bsame.py against retained B, or its indexed canonical digest when the old object is absent. Same B keeps its retained verdict. A different B uses vindex claim: 0 retained, 1 reserved for its first load, 3 busy and skipped. Each actual load is summarized with vlog.py and indexed with vindex add.

Two generation workers use CPUs 8-19 with a generation-only 6 GiB limit. The receipt-only request runs after the main generation, with one worker. Guest loads run on two Sparks using separate 16 GiB KVM guests and fresh per-batch directories. Transfer manifests record source, checker, executable and kernel identities. Raw outputs stay under {R}; Spark-side outputs stay under /home/yunwei37/kprog-verify/aframe163 until uploaded. Worktree: {'removed after generation and packaging' if (R/'worktree-removed.txt').exists() else '/var/tmp/kprog-worktrees/kprog-aframe163; generation-only snapshot, dropped after packaging or by the 130-minute guard'}. Background PIDs: {pids}. Main generation deadline is 2026-12-06T11:05Z; lifecycle guard deadline is 2026-12-06T11:17Z. Batch guest completion depends on checker work.

Exact next step: {'Read the completed programs.tsv and records.json. Route each new-source refusal by its first B instruction and emitted frame evidence; earlier accepted B retains its acceptance. Busy claims remain with their owning tasks. Generation errors require their own recorded step.' if complete else 'Continue collection from generate.log, generate.rc, generate-extra.log, all-generate.rc, driver.log, records.json, jobs.json and results/. The existing driver owns comparison, claims, dispatch, indexing, worktree removal and the final receipt commit. Do not regenerate a completed request or repeat any indexed load. After driver.done exists, classify new-source refusals by their recorded first instruction and frame evidence. If the driver exits early, resume only uncompleted collection from the existing claims and logs.'}

Blockers: {err}.
'''
(D/'README.md').write_text(text);(D/'result.md').write_text(text);C=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/aframe163');C.mkdir(parents=True,exist_ok=True);(C/'result.md').write_text(text)
print('snapshot',dict(states),'new loads',len(actual),'retained',len(retained),flush=True)
if '--commit' in sys.argv:
 msg=R/'receipt-message.txt';msg.write_text('Record arm64 retained-acceptance frame review results\n' if complete else 'Record arm64 retained-acceptance frame review launch\n')
 args=['bash','/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh','aframe163',str(msg),*[str(p.relative_to('/workspaces/repository')) for p in sorted(D.iterdir()) if p.is_file()]]
 with (R/('final-commit.log' if complete else 'launch-commit.log')).open('w') as f:p=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
 p.check_returncode();print('receipt committed',flush=True)
