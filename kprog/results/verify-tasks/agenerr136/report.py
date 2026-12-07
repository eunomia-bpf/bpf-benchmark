from pathlib import Path
import datetime,json,shutil,subprocess
R=Path('/workspaces/kprog-raw/agenerr136')
C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
S=Path('/workspaces/repository/kprog/results/verify-tasks/agenerr136');S.mkdir(parents=True,exist_ok=True)
records=json.loads((R/'records.json').read_text()) if (R/'records.json').exists() else {}
candidate=(R/'source-commit.txt').read_text().strip()
landed=(R/'landing.done').exists();done=(R/'pipeline.done').exists();dropped=(R/'worktree.done').exists()
pids={n:(R/(n+'.pid')).read_text().strip() for n in ('generate','loadserver','pipeline') if (R/(n+'.pid')).exists()}
now=datetime.datetime.now(datetime.timezone.utc)
text='Tracee fixed-destination scalar tag-range lowering\n\n'
text+='Previous pipeline.done was read once. B at 50473b8667 remains refused: B32029/P0x2e3c, 16,777,217 processed instructions, frame 392 B. The recorded load was not repeated.\n\n'
text+='Retained instruction evidence at e1b2dbe61b records the P0x3540 tag loop at B32862 with 39,221 exclusive visits, 361 head visits and varying incoming scalar intervals 9..15, 9..23 and 9..31. This motivates removing the tag-loop index for scalar writes with fixed destinations and runtime in-bounds lengths. Copy ranges and other scalar ranges keep the original lowering. Native byte writes, helper calls and logical tags outside the written range keep their semantics.\n\n'
text+='Candidate '+candidate+' includes prerequisites b95b859b39, d3b66d4f56 and 50473b8667. Host checks passed 98,945 runtime-length ranges, including empty, unaligned and original-path out-of-capacity ranges, and 8,192 packed-tag executions over 512 capacities. Generation and verification source: '+candidate+'.\n\n'
text+='Counts before -> after: Tracee named 2/3 -> '+('3/3' if landed else '2/3')+'; post-xKDiTz 0/1 -> '+('1/1' if landed else '0/1')+'. Application totals remain with the coordinator census.\n\n'
text+=('Named acceptance landed: '+(R/'landing.done').read_text().strip()+'.\n' if landed else ('Candidate verdict recorded; worktree saved and removed.\n' if dropped else 'Generation/comparison/first-verdict pipeline pending.\n'))
for key,x in records.items():
 text+='Request '+key+': '+x['status']+'; comparison '+str(x.get('comparison'))+'; claim '+str(x.get('claim_rc'))+'; log '+str(x.get('log'))+'.\n'
if (R/'candidate-vlog.txt').exists():text+='\nChecker summary:\n'+(R/'candidate-vlog.txt').read_text()
if (R/'static-frame.json').exists():text+='\nStatic frame evidence: '+(R/'static-frame.json').read_text().strip()+'\n'
text+='\nRecorded '+now.isoformat()+'. Workspace address: '+subprocess.check_output(['hostname','-I'],stdin=subprocess.DEVNULL).decode().split()[0]+'. PIDs: '+json.dumps(pids)+'. The guest has 16 GiB; only generation is limited to 6 GiB.\n'
text+='Expected output: '+str(R)+'/generate.done, records.json, static-frame.json, agenerr136-000-result.tar.gz and pipeline.done or pipeline.error. Remote directory: /home/yunwei37/kprog-verify/agenerr136.\n'
if (R/'pipeline-start.txt').exists():text+='Pipeline deadline: '+datetime.datetime.fromtimestamp(float((R/'pipeline-start.txt').read_text())+1500,datetime.timezone.utc).isoformat()+'. Relay availability is external. Worktree TTL ends approximately 2026-12-07T05:38Z.\n'
if (R/'pipeline.error').exists():text+='Pipeline error: '+(R/'pipeline.error').read_text()[-1800:]+'\n'
if landed:nextstep='Confirm the named landed acceptance in the coordinator census; retain prior verdicts with their B and source commits.'
elif dropped:nextstep='Read current-instruction-evidence.json and B-mapping.json.gz, then select the next faithful lowering. Restore saved candidate '+candidate+' in a fresh task worktree when needed.'
else:nextstep='Read pipeline.done or pipeline.error and records.json once. The detached pipeline already compares, claims, loads each changed B once, records the verdict, then lands on a named gain or saves and drops on refusal. If interrupted after upload, run driver.py --collect on the existing result archive only. Do not repeat a claim or load. Inspect spark-relay/res/agenerr136-1.out for relay status.'
text+='\nNEXT: '+nextstep+'\nBlockers: '+('none.' if done else 'generation or remote output pending; continuation resumes from the recorded files.')+'\n'
for p in (R/'result.md',S/'README.md',S/'result.md',C/'cx/agenerr136/result.md'):p.write_text(text)
for n in ('check_ranges.py','range-check.json','check_tag_mapping.py','tag-check.json','instruction-evidence.json','previous-instruction-evidence.json','records.json','static-frame.json','verdict-summary.json','current-instruction-evidence.json','candidate-vlog.txt','source-commit.txt','verify-commit.txt','landing.log','generate.sh','driver.py','dispatch.py','load.py','loadserver.py','pipeline.py','map_current.py','reconstruct_current.py','report.py'):
 if (R/n).exists():shutil.copyfile(R/n,S/n)
for x in records.values():
 if x.get('log') and Path(x['log']).exists():shutil.copyfile(x['log'],S/Path(x['log']).name)
msg=R/'receipt-message.txt';msg.write_text('Record fixed-destination arm64 scalar tag-range candidate and verdict progress\n')
paths=[str(p.relative_to('/workspaces/repository')) for p in sorted(S.iterdir()) if p.is_file()]
with (R/'receipt-commit.log').open('a') as f:
 p=subprocess.run(['bash',str(C/'csub/commit.sh'),'agenerr136',str(msg),*paths],cwd='/workspaces/repository',stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
assert p.returncode==0,'Receipt commit requires inspection'
(R/'receipt-head.txt').write_text(subprocess.check_output(['git','-C','/workspaces/repository','rev-parse','HEAD'],stdin=subprocess.DEVNULL).decode())
