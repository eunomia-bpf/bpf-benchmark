import pathlib,json,csv,subprocess,datetime,gzip,collections,os
R=pathlib.Path('/workspaces/kprog-raw/xframetr');T=pathlib.Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
S=R/'receipt';S.mkdir(exist_ok=True)
before=json.loads((R/'before.json').read_text())
ds={d['post']:d for p in (R/'decisions').glob('*.json') for d in [json.loads(p.read_text())]}
logs=list(dict.fromkeys(d['verifier_log'] for d in ds.values() if d.get('status') in ['accepted','refused']))
summary=subprocess.check_output(['python3',str(T/'vlog.py'),*logs],text=True) if logs else ''
(S/'after-vlog.tsv').write_text(summary)
newlog={l.split('\t')[0]:l.split('\t')[1:] for l in summary.splitlines()}
oldlog={l.split('\t')[0]:l.split('\t')[1:] for l in (R/'before-vlog.tsv').read_text().splitlines()}
(S/'before-vlog.tsv').write_text((R/'before-vlog.tsv').read_text())
fields=['app','post','before_status','before_B','before_log','before_first_error','after_status','mode','comparison','B','source_commit','verifier_log','first_error','B_index','processed','stack','native_sha256_equal']
rows=[];excerpts=[]
for b in before:
 d=ds.get(b['post'],{});after=d.get('status','pending-generation');gen=d.get('generation',{})
 line=newlog.get(d.get('verifier_log'),[]);oldline=oldlog.get(b['verifier_log'],[])
 equal=''
 if d.get('B'):
  try:
   a=json.loads((pathlib.Path(d['B']).parent/'artifacts.json').read_text())
   o=json.loads((pathlib.Path(b['B']).parent/'artifacts.json').read_text())
   equal=str(a['native_sha256']==o['native_sha256'])
  except FileNotFoundError:equal='retained metadata missing'
 rows.append(dict(app=b['app'],post=b['post'],before_status=b['status'],before_B=b['B'],before_log=b['verifier_log'],before_first_error=oldline[2] if len(oldline)>2 else '',
  after_status=after,mode=d.get('mode',''),comparison=d.get('comparison',''),B=d.get('B',''),source_commit=gen.get('source_commit',''),
  verifier_log=d.get('verifier_log',''),first_error=line[2] if len(line)>2 else '',B_index=line[1] if len(line)>1 else '',
  processed=line[3] if len(line)>3 else '',stack=line[4] if len(line)>4 else '',native_sha256_equal=equal))
 if after=='refused' and len(line)>2 and line[2]:
  q=collections.deque(maxlen=25)
  with gzip.open(d['verifier_log'],'rt') as f:
   for l in f:
    q.append(l)
    if line[2] in l:excerpts.append(b['post']+'\n'+''.join(q));break
with (S/'programs.tsv').open('w') as f:
 w=csv.DictWriter(f,fields,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
(S/'refusal-excerpts.txt').write_text('\n'.join(excerpts))
c=collections.Counter(d['status'] for d in ds.values());pending=len(before)-len(ds)
active=[]
for name in ['generation','observe','guest']:
 p=R/(name+'.pid')
 if p.exists():
  pid=int(p.read_text());state=subprocess.run(['ps','-o','stat=,etime=,args=','-p',str(pid)],capture_output=True,text=True).stdout.strip()
  if state and not state.startswith('Z'):active.append(dict(job=name,pid=pid,state=state))
(S/'background.json').write_text(json.dumps(active,indent=2))
for n in ['requests.tsv','verification-identity.json','generate.sh','observe.py','report.py','reuse-inspection.json','machine-frame-evidence.txt','lifetime-check.c','lifetime-check.log','lifetime-owner.json','generator-sha256.json','latest-retained-comparisons.json']:
 if (R/n).exists():(S/n).write_bytes((R/n).read_bytes())
source=subprocess.check_output(['git','-C','/var/tmp/kprog-worktrees/kprog-xframetr','rev-parse','HEAD'],text=True).strip()
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
text=f"""# Tracee frame cohort refresh

Snapshot {now}. Generation is pinned to landed source `{source}`.
The fixed census at `252f7ed9822c22cf9d1bf84ffff1127d948164e3` records 28 named requests with 0 accepted / 28 refused; all 28 first refusals are stack writes below -512. Each old verdict remains attached to its old B.

| Application | Named | Before accepted / refused | New B accepted | New B refused | Generation errors | Deferred claims | Claimed / awaiting load | Pending generation |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| Tracee | 28 | 0 / 28 | {c['accepted']} | {c['refused']} | {c['generation-error']} | {c['deferred-claim']} | {c['claimed']} | {pending} |

`programs.tsv` preserves every request's old B, old verdict, current B comparison, source identity and first current refusal. `before-vlog.tsv` and `after-vlog.tsv` are the first summaries read for their logs. `refusal-excerpts.txt` contains local branch and register evidence at current refusals. A pending request retains its old refusal while its newly generated B awaits its own observation.

Each completed generated B is compared with its census B using executable/data/BTF identity. An identical B retains the old verdict. A different B uses the shared claim protocol, then its first per-program load or an already retained index verdict. `observe.py` records each claim/add operation under the raw run. Comparison classification uses the printed same/different result; `bsame.py` exits 0 for both outcomes.

The load source and actual loader/kernel checksums are in `verification-identity.json`. The guest uses two load workers, 4 GiB and host CPUs 8-19. Generation uses three workers, each under 6 GiB. Raw generation, B, contexts and load output stay at `/workspaces/kprog-raw/xframetr/`.

The first tag-storage representation of post-4ZLWnI has 79 directly sized machine cells plus one byte cell. Applying the existing disjoint-lifetime frame reuse to that completed intermediate reused zero cells; `reuse-inspection.json` and `machine-frame-evidence.txt` record that inspection. The current generator's selected B has a separate retained verdict in the table.

The existing xframe worktree owns the same tag-guarded lifetime change; `lifetime-owner.json` identifies its active source, patch and test records. Its uncommitted header and running generation remain in place. `lifetime-check.c` exercises initial reads, overlapping partial invalidation, neighboring cells, zero-length helper writes, narrow-width reads, overwrite, call-frame release and global clear. The same assertions pass with current macros and the candidate macro definitions at GCC O2 with warnings treated as errors; `lifetime-check.log` records that result. The candidate has no generated B or checker verdict yet.

Production changes: 0 lines. No performance run occurred. This receipt records current landed generator output; application-wide totals remain with the coordinator census.
"""
(S/'README.md').write_text(text)
jobs='\n'.join(f"- {j['job']}: PID {j['pid']}; {j['state']}" for j in active) or 'No active background jobs.'
(S/'result.md').write_text(f"""# Continuation

Snapshot {now}. Source `{source}`, task worktree `/var/tmp/kprog-worktrees/kprog-xframetr`.
Current named Tracee outcomes: {c['accepted']} accepted, {c['refused']} refused, {pending} pending generation, {c['deferred-claim']} deferred claims. Production has no edits.

{jobs}

Generation estimate: 06:20-06:50 UTC on 2026-12-04, based on observed 3-worker completion times; first-load observations follow each completion. Read `generation.log`, `progress.json`, `observe.log`, then rerun `python3 /workspaces/kprog-raw/xframetr/report.py` to refresh this snapshot. Reuse completed decisions and never rerun their B loads.

Exact next step: finish the pinned current-master generation/comparison/first-load pass for all 28 rows of `requests.tsv`. Resolve any deferred key by lookup after its owner finishes. If a claim is left without a verdict, reconcile that attempt's guest log before taking another action.

After that pass, reuse the existing xframe lifetime fix rather than create a second implementation. Start from `lifetime-owner.json`, `/workspaces/kprog-raw/xframe23/lifetimes24-source.json` and `/workspaces/kprog-raw/xframe23/lifetimes24.patch`. The active owner is `/var/tmp/kprog-worktrees/kprog-xframe`; preserve its uncommitted header and running generation. The change removes zero initialization and invalidation stores for named auxiliary representatives while preserving typed volatile save/load pairs and the generic fallback. Check its current landing status first.

The relevant source is `kprog/verifier_range_shaping.h`: `X86_SIM_L_SV_DECLARE`, `X86_SIM_L_SV_CLEAR_ONE` and the guard in `X86_SIM_L_SV_READ_ONE`, together with the binding in `kprog/x86/x86_sim_inline.h`. `lifetime-check.log` records the independent host semantic cases against the corresponding named-cell macro definitions.
Start the changed-source pilot with post-0Zd0KG and post-AkiUJ2: their current B first refuses at B142803, a constant 16384 spill to R10-528 after 8783 processed instructions. post-7vL5se first refuses at B1, R10-568. Regenerate through the worktree's `kprog/verify/gen.py`, compare against this pass's retained B and load only a new B once through claim/add. Extend to every named request and other changed B before landing a gain. Keep accepted post-DEtKbV's current B verdict. post-4ZLWnI has moved to a different problem: B193735 dereferences ctx(off=80), stack 472.

This task has not applied a production candidate. The existing owner is implementing the same fix; this task keeps its named-request evidence and host semantic check for that continuation. The worktree is retained for running generation and remains subject to its three-hour TTL.
""")
print(json.dumps(dict(counts=c,pending=pending,active=active),indent=2))
