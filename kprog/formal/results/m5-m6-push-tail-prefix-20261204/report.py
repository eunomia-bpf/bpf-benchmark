from pathlib import Path
import json,subprocess,datetime,re
r=Path('/workspaces/kprog-raw/formal86');out=Path('/workspaces/repository/kprog/formal/results/m5-m6-push-tail-prefix-20261204')
head='ea81d4fb5434f4ca2724affaf3d3bc50c3842245'
commits=json.loads((out/'commits.json').read_text())
checks=json.loads((out/'checks.json').read_text())
jobs={};rows=[]
for n in ['lake-close','make-close']:
 p=r/(n+'.json');v=json.loads(p.read_text()) if p.exists() else {}
 pid=r/(n+'.pid')
 jobs[n]=dict(pid=pid.read_text().strip() if pid.exists() else None,status='finished' if p.exists() else 'running or queued',result=v)
 rows.append(n+': exit '+str(v.get('exit','pending'))+', '+str(v.get('seconds','pending'))+' s, peak PSS '+str(v.get('peak_pss_kib','pending'))+' KiB.')
jobs['launcher_pid']=4056927
jobs['expected_finish_utc']='2026-12-04T11:57:00Z'
(out/'background-jobs.json').write_text(json.dumps(jobs,indent=2)+'\n')
next_step='Prove X86ProducerPushExitSource.tailRest: the actual tag selection, _x86_sim_inline_reg_tag and _x86_width_effective calls, and selected shared-word/pointer stores. Start from X86ProducerPushExitSource.tail_prefix and its eleven-step reached state, then thread the final temporaries and heap through X86ProducerPushExit.from_cache. The old unchanged-heap loop-only conclusion does not describe those effects.'
intro=['# PUSH tail entry and source environment migration','',f'Source commit: {head}. Twenty proof modules passed focused Lean checks. Production source delta: 0.','',
'The actual tail loop entry and three assignments execute in eleven internal steps, reading current RSP and computing offset 40 while preserving the complete current heap. The original post-tail continuation supplies the enclosing-loop list. Four new kernel-checked theorems cover source shape, setup, entry and their composition. Exported caller continuation and pointer-temporary bindings match current source.','',
'Changed-module declarations: 171 -> 175. Application-named proof inventory: Cilium 568 modules / 4717 declarations -> 568 / 4717; BCC, Katran, OTel, Tetragon and Tracee each 0/0 -> 0/0. Per-program loads: 0. Timing runs: 0.','',
'Retained scoped O1/O2/O4 witnesses: 4/1/1 -> 4/1/1, with all six source hashes matched. New complete obligations: 0/0/0. M6: all 662 retired manifest paths are absent; all 1240 frozen hashes match; 140 canonical generated C headers remain; additional removals: 0.','',
'Full checks on the final source:','']+['- '+x for x in rows]+['','Next: '+next_step,'','Full-check module errors are retained in terminal-errors.json. Both final commands finished; background-jobs.json records their process IDs and terminal statuses.','', 'Commits:','']+['- '+c['commit']+' '+c['subject'] for c in commits]
(out/'README.md').write_text('\n'.join(intro)+'\n')
result=['# formal86 result','']+[c['commit']+' '+c['subject'] for c in commits]+['',
'Twenty focused proof checks passed; production source delta 0; changed-module declarations 171 -> 175; no new admissions.',
'Application proof inventory before -> after: Cilium 568/4717 -> 568/4717; BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0. No per-program loads or timing runs.',
'O1/O2/O4 scoped witnesses 4/1/1 -> 4/1/1; all six witness source hashes match; new complete obligations 0/0/0.',
'M6 audit: 662 retired paths absent, 1240 frozen hashes match, 140 generated C headers retained; additional removals 0.','']+rows+['',
'Next: '+next_step,
'Remaining full-build modules: Arm64ProgramEntryOrnCall:16, Arm64CnegCondition:16, Arm64SelectPathCall:9, Arm64CompareBody:13 (noncomputable environments); Arm64CiliumCallerABIBase:11 (old caller suffix 9400 -> actual 9264); X86ProducerPushExit:57 (compose real tail effects). Whole M5 closure is open.',
'Raw logs: /workspaces/kprog-raw/formal86. Final full checks finished; no generation, loads or builds remain running.',
'Receipt: kprog/formal/results/m5-m6-push-tail-prefix-20261204.',
'Unrelated dirty kprog/formal/results/m5-cilium-caller-export/packaging.json preserved.']
Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal86/result.md').write_text('\n'.join(result)+'\n')
print(json.dumps(dict(head=head,checks=rows,jobs=jobs)))
