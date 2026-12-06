from pathlib import Path
import json,shutil,gzip,subprocess
r=Path('/workspaces/kprog-raw/aframe211');o=Path('/var/tmp/kprog-worktrees/kprog-aframe211/kprog/results/verify-tasks/aframe211')
phases={p.stem:json.loads(p.read_text()) for p in r.glob('*candidate.json')}
(o/'phases.json').write_text(json.dumps(phases,indent=2)+'\n')
alloc=None
if (r/'candidate-allocations.json').exists():
 alloc=json.loads((r/'candidate-allocations.json').read_text())
 compact={k:alloc[k] for k in ['returncode','allocations','instruction_count','names','first_instruction']}
 (o/'candidate-allocation-summary.json').write_text(json.dumps(compact,indent=2)+'\n')
 with (r/'candidate-allocations.json').open('rb') as a,gzip.open(o/'candidate-allocation-origins.json.gz','wb') as b:shutil.copyfileobj(a,b)
for n in ['candidate-allocations.py','candidate-allocations-driver.log','generation.log']:
 if (r/n).exists():shutil.copy2(r/n,o/n)
jobs=[]
for n in ['generation','candidate-allocations']:
 p=r/(n+'.pid')
 if p.exists():
  pid=int(p.read_text());stat=subprocess.run(['ps','-p',str(pid),'-o','stat='],stdin=subprocess.DEVNULL,text=True,capture_output=True).stdout.strip()
  if stat and not stat.startswith('Z'):jobs.append(dict(job=n,pid=pid,status=stat))
status='running' if not (r/'generation.rc').exists() else 'exit '+(r/'generation.rc').read_text().strip()
phase_text='; '.join(f"{k}: return {v['returncode']}, peak {v['peak_rss_kib']} KiB, {v['seconds']:.2f} seconds" for k,v in phases.items())
allocation_text='Candidate allocation analysis is running.' if alloc is None else f"Candidate frontend allocations {367544} -> {alloc['allocations']}; instructions {6752767} -> {alloc['instruction_count']}."
next_step="Read generation.rc, phases, candidate-allocations.json and gen/*/gen.json under /workspaces/kprog-raw/aframe211. Do not regenerate this candidate to confirm its result. If full generation completed, generate only eligible unaccepted requests from requests.tsv using this worktree, compare the prescribed two refused objects through bsame.py, and claim/load each changed reserved B once in the 16 GiB arm64 guest outside generation limits. Land on named gains. If optimization exceeds the bound, retain its phase/diagnostic and use candidate-allocation-summary.json to target the largest remaining group, preserving single evaluation and canonical BTF. Save/drop the worktree after the measured step if no named gain exists."
text=f"""# aframe211: fixed-width decoded register writes

Restored candidates b630a33a0d (0078b07089) and 487488ada4 (2555fc16fd) on master 504f9e801a. New production candidate 2fa51f740d feeds compile-time fixed-width, non-SP register writes directly to their destination cells. Dynamic widths, dynamic registers and SP use the captured path. Discarded destinations evaluate their value once. Design sentence: design.md specialization step 2 specializes the simulator against the constant native instruction array and uses constant propagation to produce instruction handlers. All three candidate commits remain unlanded.

The predecessor B generation at 2555fc16fd failed in function(simplifycfg),default<O2> optimization: return -6, peak RSS 6182676 KiB, 227.75 seconds under the 6291456 KiB address-space limit. Its frontend completed at 4924568 KiB. There is no final B or checker verdict from that attempt.

A completed allocation diagnostic at that source measures 367544 entry allocations and 6752767 instructions. The largest named group is __a64_l_next, 10415 slots at 10187 generated-source sites; first sites are lines 376, 387 and 398, four allocations each. The header definition is arm64_sim_local_bpf.h:588 at 2555fc16fd. The next groups are __a64_read_value and __a64_read_tag, 9977 each. Allocation origins and instruction-evidence.json retain the measured source evidence.

Focused parent/candidate O0 and O2 checks agree on 8960 cases each, including dynamic and decoded destinations, fixed/dynamic widths, SP, read-only and out-of-range destinations, tags, value bits and operand side effects. Fixture instructions fall 2109 -> 1777 and allocations 174 -> 106. bsame.py reports same executable content, relocations, data and canonical BTF. These are unit inputs.

One production generation for post-5VMIVk uses this task worktree's gen.py, CPUs 8-19 and a 6 GiB limit on generation only. Status: {status}. {phase_text}. {allocation_text}

Counts before -> after: bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 139/169 -> 139/169; total 263/349 -> 263/349. These retain the supplied snapshot; no census refresh ran. The cohort is Tracee 13 and OTel 7 without B. No request-object comparison, claim, guest load or new verdict ran in this session.

Next step: {next_step}

Background jobs: {json.dumps(jobs)}. Expected generation/analysis output within ten minutes. Generation log: /workspaces/kprog-raw/aframe211/generation.log; phase JSON files and candidate-allocation output are in that directory. Worktree /var/tmp/kprog-worktrees/kprog-aframe211 remains for those jobs and the continuation; land or save/drop it before 17:20Z, within its 3-hour lifetime.
"""
(o/'README.md').write_text(text)
result=f"Production candidate 2fa51f740d: fixed-width decoded writes feed destination cells directly; restore commits b630a33a0d and 487488ada4. All remain unlanded. O0/O2 agree on 8960 cases; fixture allocations 174 -> 106; bsame same including canonical BTF. Prior optimizer returned -6 at 6182676 KiB. {allocation_text} Candidate generation {status}. {phase_text}.\n\nCounts before -> after: bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 139/169 -> 139/169; total 263/349 -> 263/349. Zero new request verdicts or loads.\n\nExact next step: {next_step}\n\nBackground jobs: {json.dumps(jobs)}. Expected output within ten minutes in /workspaces/kprog-raw/aframe211. Keep the worktree while its generation runs, then land or save/drop before 17:20Z. Receipt commit follows in receipt-commit.log.\n"
(o/'result.md').write_text(result)
Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/aframe211/result.md').write_text(result)
print('Generation',status,'active jobs',jobs,'phases',phase_text)
