from pathlib import Path
import json,shutil,subprocess,sys
R=Path('/workspaces/kprog-raw/agenerr160');D=Path('/workspaces/repository/kprog/results/verify-tasks/agenerr160');D.mkdir(parents=True,exist_ok=True)
state=json.loads((R/'pipeline-state.json').read_text());records=json.loads((R/'records.json').read_text()) if (R/'records.json').exists() else {}
accepted=state['stage']=='landed' and bool(records) and all(v['status']=='accepted' for v in records.values())
after='3/3' if accepted else '2/3';one='1/1' if accepted else '0/1'
body='''Tracee post-xKDiTz: fixed native stack-coordinate lowering

Candidate production commits:
5de4185e9b Retain arm64 copy and comparison interval prerequisites (91 additions, 50 deletions).
b34d05a420 Preserve constant arm64 stack coordinates through immediate arithmetic (26 production lines; 52 test lines; one authorization row).
These restore bfdb28e6ee and f32a8cd8d1 and add exact-coordinate lowering on current master. Full-width non-flag-setting immediate add/sub from a proven constant stack alias writes the corresponding STACK coordinate directly. Native bits and NZCV are preserved; unknown, narrow, flag-setting, relocated and SP-destination operations retain their handlers. Three focused tests pass. The rendered post-xKDiTz source contains 87 direct coordinate operations.

The completed f32a8cd8d1 capture retains 567,781 instruction records over 13,654 instructions. Its hottest recorded B53075-B53077 have 321 visits near the native copy region P0x4934-P0x496c. Live copy-exit operands at B53080/B53081 include map offsets 0..16383 (bufs value size 32768) and copied scalar length 0 or 0..4094. Shared helper entry B64859 has 29 captured visits: R1 selects the numeric-SP storage at fp-16 or tag storage at fp-184; R2 includes 0 and tag 11; R3 selects numeric read mode 0 or fixed tag slots. P0x4d28 (add x1, sp, #0x50) calls the helper nine times in this capture. The new lowering resolves its coordinate to entry_SP-208. Fixed native stp sites P0x4df4 onward account for tag-update calls. These are captured rotating-buffer observations, not a full-run histogram or independent whole-program liveness proof. Instruction/BTF evidence, operand samples and capture identity are retained.

Prior B at f32a8cd8d1 remains refused at B41179 / P0x3780 after 16,777,217 processed instructions, with 392-byte checker stack. Earlier accepted requests are retained without generation or load. The previous diagnostic server 1425641 and collector 1425642 have exited; the prior collection stopped its server.

'''
body+='Counts before -> currently recorded after: Tracee named 2/3 -> '+after+'; post-xKDiTz 0/1 -> '+one+'. No other application was generated or loaded.\n\n'
body+='Pipeline stage: '+state['stage']+'. Source and verification-tool commit: b34d05a420b5233515d7fe0bbb2236f8a7f9e05c.\n'
if not records:
 body+='Generation is detached. Generator PID '+(R/'generator.pid').read_text().strip()+'; HTTP transfer server PID '+(R/'loadserver.pid').read_text().strip()+'; collector/dispatch PID '+(R/'resume.pid').read_text().strip()+'. Raw output: /workspaces/kprog-raw/agenerr160/. Generation began about 10:41Z; estimated generation/load completion about 10:56Z, based on the previous 697-second generation. The session ends under the no-wait rule.\n\nNEXT: the detached resume.py finishes generation, dispatch.py compares using bsame.py and claims using vindex.py, and loads only a changed B with a newly reserved claim. It collects and indexes that single result, lands the worktree on named acceptance, otherwise saves and drops it, stops its server, and updates this receipt. Read pipeline-state.json, records.json and verdict-summary.txt after completion; if pipeline-error, resume only the missing step, preserving existing claims and verdicts. No external blocker is established.\n'
else:
 body+='Verdict records: '+json.dumps({k:{f:v.get(f) for f in ['status','mode','comparison','claim_rc','B','log','index']} for k,v in records.items()},sort_keys=True)+'\n'
 if (R/'verdict-summary.txt').exists():body+='Checker summary: '+(R/'verdict-summary.txt').read_text()+'\n'
 if state['stage']=='landed':body+='NEXT: coordinator census incorporates the named acceptance at the landed source. No blocker.\n'
 elif state['stage']=='saved-and-dropped':body+='NEXT: read this candidate verdict and its first stopping instruction; choose the next lowering from that result. Candidate commits are saved in worktrees-saved and remain in the object store. No retained verdict is repeated.\n'
 else:body+='NEXT: inspect pipeline-error.txt and finish only the missing pipeline step; preserve the claim and do not repeat any recorded verdict.\n'
for name in ['README.md','result.md']:(D/name).write_text(body)
(R/'result.md').write_text(body);Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/agenerr160/result.md').write_text(body)
names=['instruction-evidence.json','capture-evidence.json','capture-identity.json','before-index.json','render-check.json','unit-tests.txt','map_capture.py','generate.sh','driver.py','load.py','loadserver.py','dispatch.py','resume.py','finalize.py','capture-clang.py','measure.py','pipeline-state.json','source-commit.txt','verify-commit.txt','records.json','static-frame.json','generate-time.json','verdict-summary.txt','worktree-land.log','worktree-drop.log','loadserver-stopped.json','pipeline-error.txt']
for name in names:
 if (R/name).exists():shutil.copyfile(R/name,D/name)
for v in records.values():
 if v.get('log') and Path(v['log']).is_file():shutil.copyfile(v['log'],D/Path(v['log']).name)
message=R/'receipt-message.txt';message.write_text('Record arm64 fixed stack-coordinate candidate and '+state['stage']+' evidence\n')
cmd=['/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh','agenerr160',str(message),*['kprog/results/verify-tasks/agenerr160/'+p.name for p in sorted(D.iterdir()) if p.is_file()]]
result=subprocess.run(cmd,stdin=subprocess.DEVNULL,text=True,capture_output=True)
(R/('receipt-commit-'+state['stage']+'.log')).write_text(result.stdout+result.stderr)
print('\n'.join((result.stdout+result.stderr).splitlines()[-6:]),flush=True)
if result.returncode:sys.exit(result.returncode)
commit=subprocess.check_output(['git','-C','/workspaces/repository','rev-parse','HEAD'],stdin=subprocess.DEVNULL).decode().strip()
with (R/'result.md').open('a') as f:f.write('\nReceipt commit: '+commit+' (pushed).\n')
Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/agenerr160/result.md').write_text((R/'result.md').read_text())
