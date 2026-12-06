from pathlib import Path
import json,subprocess,shutil,datetime
raw=Path('/workspaces/kprog-raw/aframe213');root=Path('/var/tmp/kprog-worktrees/kprog-aframe213');out=root/'kprog/results/verify-tasks/aframe213';out.mkdir(exist_ok=True)
phases={p.stem:json.loads(p.read_text()) for p in raw.glob('*candidate.json')}
status='running' if not (raw/'generation.rc').exists() else 'exit '+(raw/'generation.rc').read_text().strip()
alloc=None
if (raw/'candidate-allocations.json').exists():
 j=json.loads((raw/'candidate-allocations.json').read_text());alloc={k:j[k] for k in ['returncode','allocations','instruction_count','names','first_instruction']};(out/'candidate-allocation-summary.json').write_text(json.dumps(alloc,indent=2)+'\n')
for n in ['analyze-frontend.py','generation.log','generation.rc','candidate-allocations-driver.log']:
 if (raw/n).exists():shutil.copy2(raw/n,out/n)
for p in raw.glob('*candidate.json'):shutil.copy2(p,out/p.name)
(out/'phases.json').write_text(json.dumps(phases,indent=2)+'\n')
jobs=[]
for name in ['generation','candidate-allocations']:
 p=raw/(name+'.pid')
 if p.exists():
  pid=int(p.read_text());s=subprocess.run(['ps','-p',str(pid),'-o','stat='],stdin=subprocess.DEVNULL,capture_output=True,text=True).stdout.strip()
  if s and not s.startswith('Z'):jobs.append({'job':name,'pid':pid,'status':s})
phase_text='; '.join(f"{n}: return {j['returncode']}, peak RSS {j['peak_rss_kib']} KiB, {j['seconds']:.2f} seconds" for n,j in phases.items())
counts='bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 139/169 -> 139/169; total 263/349 -> 263/349.'
next_step='Read generation.rc, phase JSON, candidate-allocation-summary.json (or raw candidate-allocations.json), and gen/*/gen.json in /workspaces/kprog-raw/aframe213. Do not repeat this candidate generation. If complete under 6 GiB, generate only the named 20 requests still without retained acceptance using this task worktree on current master; compare the prescribed two retained refused objects with bsame.py, claim every changed B through vindex, load only reserved keys once in a 16 GiB arm64 guest, and add every verdict. Land through wt.sh only on named gains. If optimization exceeds the limit, record its return code and peak with the allocation origins, then target the largest remaining measured allocation group in a new candidate. Save/drop aframe213 once no job needs its source, or land when the named requests gain; finish before 17:35Z to respect the three-hour TTL.'
text=f'''# aframe213: decoded register-read capture reduction

Restored the saved candidate chain onto master 6f91d60363: f966f576ef (b630a33a0d), c1c68d22bb (487488ada4), and 6bba5965ec (2fa51f740d). New production candidate 681581919f feeds decoded constant register values and tags directly into materialization, which already captures the value before the tag. Dynamic indices retain their original evaluation sequence. All candidates remain unlanded.

Design sentence, design.md compilation pipeline step 2: 受保护的 service 把忠实解释器 `I` 特化到 P,得到一份 C 源码(sim C,P 的指令和冻结的 .rodata 都是 `static const`),编成直线 eBPF `B_{{I,P}}`,交 stock verifier 检查。

The predecessor generation at 2fa51f740d ended in the function(simplifycfg),default<O2> optimizer with return -6, peak RSS 6182604 KiB, and 225.88 seconds under the 6291456 KiB address-space limit. Its frontend completed at 5010836 KiB. There is no final B or new checker verdict from that generation. The predecessor entry has 361622 allocations and 6717325 instructions. Its 9977 __a64_read_value captures and 9977 __a64_read_tag captures start at instruction ordinals 99 and 100 (%100 = alloca i64; %101 = alloca i8), generated-source line 354. The receipt keeps their source origins.

Focused checks agree across 8960 cases at both O0 and O2, covering decoded/dynamic registers, SP, tags, value bits, discarded indices, operand effects and output effects. Fixture allocations fall 435 -> 295 and instructions 5535 -> 4200. bsame.py reports the same executable content, relocations, data and canonical BTF. These are unit inputs; no retained request B was reloaded.

One full generation for post-5VMIVk is {status}, using this task worktree's gen.py on CPUs 8-19 with the address-space limit on generation only. {phase_text}. The separate diagnostic reads that same frontend product and generates no second B. Allocation summary: {'pending' if alloc is None else str(alloc['allocations'])+' allocations; '+str(alloc['instruction_count'])+' instructions'}.

Counts before -> after: {counts} Counts retain the task snapshot. No census refresh, new request verdict, claim or guest load ran. The named cohort remains Tracee 13 and OTel 7 requests without B, listed in requests.tsv.

Exact next step: {next_step}

Background jobs: {json.dumps(jobs)}. Generation is expected to finish within ten minutes. Outputs: /workspaces/kprog-raw/aframe213/generation.log, generation.rc, gen/*/gen.json, phase JSON, candidate-allocations.json and candidate-allocations.rc. Source: /var/tmp/kprog-worktrees/kprog-aframe213. Receipt snapshot at {datetime.datetime.now(datetime.timezone.utc).isoformat()}.
'''
(out/'README.md').write_text(text)
result=f'''Production candidates (unlanded): f966f576ef — restore saved memory-reduction chain; c1c68d22bb — restore decoded write capture reduction; 6bba5965ec — restore fixed-width direct writes; 681581919f — omit decoded read value/tag capture locals.
Focused O0/O2: 8960 cases agree; fixture allocations 435 -> 295; instructions 5535 -> 4200; bsame same including canonical BTF.
Predecessor optimizer: return -6, 6182604 KiB. Candidate full generation {status}. {phase_text}.
Counts before -> after: {counts} Zero new verdicts or loads.
Exact next step: {next_step}
Background jobs: {json.dumps(jobs)}; expected within ten minutes under /workspaces/kprog-raw/aframe213. Keep the worktree for them, then land or save/drop before 17:35Z. Receipt commit is recorded in receipt-commit.log.
'''
(out/'result.md').write_text(result);Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/aframe213/result.md').write_text(result)
shutil.copy2(raw/'report.py',out/'report.py')
for p in out.iterdir():
 if p.is_file():shutil.copy2(p,raw/'receipt-worktree-copy'/p.name)
print('generation',status,'jobs',jobs,'phases',phase_text)
