from pathlib import Path
import datetime,json,shutil,subprocess
R=Path('/workspaces/kprog-raw/agenerr137');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
S=Path('/workspaces/repository/kprog/results/verify-tasks/agenerr137');S.mkdir(parents=True,exist_ok=True)
rec=json.loads((R/'records.json').read_text()) if (R/'records.json').exists() else {}
source=(R/'source-commit.txt').read_text().strip();landed=(R/'landing.done').exists();done=(R/'pipeline.done').exists();dropped=(R/'worktree.done').exists()
pids={n:(R/(n+'.pid')).read_text().strip() for n in ('generate','loadserver','pipeline') if (R/(n+'.pid')).exists()}
text='Tracee runtime-destination scalar tag-range lowering\n\n'
text+='The agenerr136 pipeline completed with a same-B comparison against agenerr135. Its retained refusal remains B32029/P0x2e3c, 16,777,217 processed instructions, frame 392 B. No claim or load was repeated. The current-instruction-evidence.json and B-mapping.json.gz files named by the preceding receipt were absent; the first refusal was mapped using agenerr135 retained B-mapping.json.gz.\n\n'
text+='Candidate '+source+' restores prerequisites b95b859b39, d3b66d4f56, 50473b8667 and 2264282c05. The previous scalar range lowering required a compile-time destination and generated the same B. The new lowering enumerates constant logical tag slots for runtime in-bounds destinations and lengths. It preserves native byte writes, helper calls, all tags outside the range, and the original paths for copies and out-of-capacity ranges. Host checks passed 98,945 runtime destination/length pairs and 8,192 packed-tag executions over 512 capacities.\n\n'
text+='Counts before -> after: Tracee named 2/3 -> '+('3/3' if landed else '2/3')+'; post-xKDiTz 0/1 -> '+('1/1' if landed else '0/1')+'. Application totals come from the coordinator census. Generation and verification source: '+source+'.\n\n'
text+=('Landed '+(R/'landing.done').read_text().strip()+'.\n' if landed else 'Candidate saved and worktree removed.\n' if dropped else 'Detached generation/comparison/first-verdict pipeline is running.\n')
for key,x in rec.items():text+='Request '+key+': '+x['status']+'; comparison '+str(x.get('comparison'))+'; claim '+str(x.get('claim_rc'))+'; log '+str(x.get('log'))+'.\n'
for n in ('candidate-vlog.txt','static-frame.json','visit-summary.json'):
 if (R/n).exists():text+='\n'+n+': '+(R/n).read_text().strip()+'\n'
text+='\nRecorded '+datetime.datetime.now(datetime.timezone.utc).isoformat()+'. Workspace address '+subprocess.check_output(['hostname','-I'],stdin=subprocess.DEVNULL).decode().split()[0]+'. PIDs '+json.dumps(pids)+'. Only generation has the 6 GiB limit; the guest has 16 GiB.\n'
text+='Expected outputs: '+str(R)+'/generate.done, records.json, static-frame.json, agenerr137-000-result.tar.gz, pipeline.done or pipeline.error. Remote directory /home/yunwei37/kprog-verify/agenerr137.\n'
if (R/'pipeline-start.txt').exists():text+='Pipeline deadline '+datetime.datetime.fromtimestamp(float((R/'pipeline-start.txt').read_text())+1500,datetime.timezone.utc).isoformat()+'. Worktree expires three hours after creation.\n'
if (R/'pipeline.error').exists():text+='Pipeline error: '+(R/'pipeline.error').read_text()[-1800:]+'\n'
nextstep=('Confirm the landed request in the coordinator census; preserve every prior verdict with its B and commit.' if landed else 'Read current-instruction-evidence.json, B-mapping.json.gz and visit-summary.json. Select the next faithful lowering for the measured live interval; restore candidate '+source+' in a fresh task worktree when needed.' if dropped else 'Read pipeline.done or pipeline.error and records.json once. The detached pipeline compares with bsame, claims, loads a changed B once, then lands on acceptance or saves and drops on refusal. If interrupted after upload, run driver.py --collect on the existing archive only. Do not repeat a claim or load. Inspect spark-relay/res/agenerr137-1.out for relay status.')
text+='\nNEXT: '+nextstep+'\nBlockers: '+('none.' if done else 'Generation or remote output pending; resume at the recorded output, without repeating completed steps.')+'\n'
for p in (R/'result.md',S/'README.md',S/'result.md',C/'cx/agenerr137/result.md'):p.write_text(text)
for n in ('check_ranges.py','range-check.json','check_tag_mapping.py','tag-check.json','instruction-evidence.json','records.json','static-frame.json','verdict-summary.json','current-instruction-evidence.json','visit-summary.json','candidate-vlog.txt','source-commit.txt','verify-commit.txt','landing.log','generate.sh','driver.py','dispatch.py','load.py','loadserver.py','pipeline.py','map_current.py','reconstruct_current.py','report.py','summarize_visits.py'):
 if (R/n).exists():shutil.copyfile(R/n,S/n)
for x in rec.values():
 if x.get('log') and Path(x['log']).exists():shutil.copyfile(x['log'],S/Path(x['log']).name)
msg=R/'receipt-message.txt';msg.write_text('Record runtime-destination scalar tag lowering and request verdict progress\n')
paths=[str(p.relative_to('/workspaces/repository')) for p in sorted(S.iterdir()) if p.is_file()]
with (R/'receipt-commit.log').open('a') as f:
 p=subprocess.run(['bash',str(C/'csub/commit.sh'),'agenerr137',str(msg),*paths],cwd='/workspaces/repository',stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
assert p.returncode==0,'Inspect receipt-commit.log'
(R/'receipt-head.txt').write_text(subprocess.check_output(['git','-C','/workspaces/repository','rev-parse','HEAD'],stdin=subprocess.DEVNULL).decode())
