from pathlib import Path
import json,subprocess,datetime,shutil
raw=Path('/workspaces/kprog-raw/aframe215');dest=Path('/workspaces/repository/kprog/results/verify-tasks/aframe215');dest.mkdir(parents=True,exist_ok=True)
phases={q.stem:json.loads(q.read_text()) for q in raw.glob('*-candidate.json')}
jobs=[]
for name in ['generation','probe']:
 pid=(raw/(name+'.pid')).read_text().strip();r=subprocess.run(['ps','-p',pid,'-o','stat='],stdin=subprocess.DEVNULL,text=True,capture_output=True)
 jobs.append(dict(job=name,pid=int(pid),status=r.stdout.strip() or 'exited'))
summary=dict(source_commit='9fbe66a950',timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat(),phases=phases,jobs=jobs,new_final_objects=0,new_loads=0,new_verdicts=0)
probe=raw/'probe-opt.json'
if probe.exists():summary['optimizer_probe']=json.loads(probe.read_text())
(raw/'snapshot.json').write_text(json.dumps(summary,indent=2)+'\n')
counts='bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 139/169 -> 139/169; total 263/349 -> 263/349.'
next_step='Read /workspaces/kprog-raw/aframe215/generation.rc, gen/*/gen.json, all phase JSON, probe-opt.json and the last pass names in probe-opt.log without repeating either run. Candidate 9fbe66a950 is in /var/tmp/kprog-worktrees/kprog-aframe215. If generation produces B under 6 GiB, reuse its post-5VMIVk product and generate only the remaining eligible requests from /workspaces/kprog-raw/aframe207/requests.tsv (20 manifest requests before this run), rechecking retained acceptances. Compare the two prescribed retained refused requests with bsame.py; same preserves their verdict. Claim each changed B through vindex, load only reserved keys once in a 16 GiB arm64 guest outside the generation limit, add verdicts and land with wt.sh land aframe215 on named gains. If optimization fails, retain the measured pass, per-phase peak and instruction evidence, then save/drop aframe215 and implement a reduction at that pass, such as native-basic-block function partitioning with shared simulator state and unchanged canonical BTF. Keep the worktree while generation reads it; land or save/drop it before 18:00Z (created about 15:05Z; hard TTL 3 h).'
body='''# aframe215: scalar promotion before aggregate expansion

Predecessor d348a1b53f finished with frontend return 0, peak 5,885,336 KiB and optimizer return -6, peak 6,182,504 KiB. The optimizer trace identifies PromoteMemToReg inside SROAPass::run. Its entry has 6,416,984 instructions and 327,032 allocations. The first materialization slots occur at allocation instruction ordinals 99 and 100 (%100 = alloca i64, %101 = alloca i8), generated-source line 354. The complete named allocation diagnostic remains at /workspaces/kprog-raw/aframe214/candidate-allocations.json. The completed predecessor worktree was saved and dropped.

Existing whole-generation records were read once, with no candidate rerun. RSS values are KiB:

| Source head | Frontend peak | Optimizer observed peak | Result |
| --- | ---: | ---: | --- |
| fd92be3c11 | 4740992 | 5993580 (sampled) | generation failed |
| 2555fc16fd | 4924568 | 6182676 | optimizer -6 |
| 2fa51f740d | 5010836 | 6182604 | optimizer -6 |
| 681581919f | 5186984 | 6182348 | optimizer -6 |
| d348a1b53f | 5885336 | 6182504 | optimizer -6 |

Every optimization was limited to 6,291,456 KiB virtual address space. These are observed peaks from terminated attempts, not the memory needed to complete generation. candidate-peaks.json names the original records. No completed whole-generation peak demonstrates a gain for the later capture reductions.

Production candidate 9fbe66a950 restores the saved fd92be3c11 chain and inserts standard mem2reg after simplifycfg, before O2 aggregate expansion. The design sentence is the compilation path from target P through specialization of faithful interpreter I to B. No runtime transformation or condition was added. Candidate source was committed in the task worktree with freeze evidence rows. Landing remains conditional on named request gains.

The focused restored-header O0/O2 executions agree on 163,840 cases. Both optimizer pipelines independently agree on the same 163,840 cases; bsame.py reports identical executable content, relocations, data and canonical BTF for the optimized BPF fixture. Raw BTF string-table bytes differ. The optimizer diagnostic uses the already generated d348a1b53f frontend product; it is a different pipeline from its previous failing run. The full generation uses the task worktree gen.py and candidate 9fbe66a950. Each generation or optimizer process has its own 6 GiB limit. The diagnostic last reported PromotePass on 5,140,317 instructions and DominatorTreeAnalysis.

Optimizer diagnostic result: '''+json.dumps(summary.get('optimizer_probe',{}))+'''. This new ordering also ended in scalar promotion under the limit; it provides no demonstrated whole-generation gain.

Phase snapshot: '''+json.dumps(phases)+'''.

Counts before -> after: '''+counts+''' Zero new final B, checker loads or verdicts at this snapshot.

Exact next step: '''+next_step+'''

Background jobs: '''+json.dumps(jobs)+'''. Expected within ten minutes of launch: generation.log, generation.rc, gen/*/gen.json and phase JSON; probe-opt.log and probe-opt.json. The raw directory is /workspaces/kprog-raw/aframe215. Read those outputs in the continuation; do not repeat either run. Snapshot: '''+summary['timestamp']+'''.
'''
(raw/'README.md').write_text(body)
for name in ['probe-opt.json','preprocessing-candidate.json','frontend-candidate.json','README.md','candidate-peaks.json','instruction-evidence.json','pipeline-unit.json','tag-unit.json','snapshot.json','check-pipeline.py','check-tag.py','report.py','generate.sh','phase.py','probe-opt.py','probe-opt.sh','restore-heads.txt']:
 shutil.copyfile(raw/name,dest/name)
result='Production candidate (unlanded): 9fbe66a950 — Promote scalar arm64 handler locals before aggregate expansion (5 production/evidence files).\nSaved candidates all fail whole generation under the 6 GiB virtual address bound; predecessor d348a1b53f optimizer -6, peak 6182504 KiB, PromoteMemToReg inside SROA.\nFocused cases: 163840 agree; fixture executable content and canonical BTF same through bsame.py.\nCounts before -> after: '+counts+' Zero new checker loads or verdicts.\nPhase snapshot: '+json.dumps(phases)+'\nExact next step: '+next_step+'\nBackground jobs: '+json.dumps(jobs)+'; expected outputs within ten minutes under /workspaces/kprog-raw/aframe215.\n'
(raw/'result.md').write_text(result)
Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/aframe215/result.md').write_text(result)
print('Receipt files:',len(list(dest.iterdir())),'; jobs:',json.dumps(jobs))
