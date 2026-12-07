from pathlib import Path
import subprocess,time,json,runpy,traceback,os,re
R=Path('/workspaces/kprog-raw/atetframe359');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');W=Path('/var/tmp/kprog-worktrees/kprog-atetframe359')
def run(args,name):
 with (R/name).open('w') as log:p=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 if p.returncode:raise RuntimeError(name+' exit '+str(p.returncode))
def await_file(path):
 deadline=time.time()+1800
 while not path.exists():
  if time.time()>deadline:raise TimeoutError('Expected output absent: '+str(path))
  for src in Path('/var/tmp/kprog-tmp/atetframe359/gen').glob('*/cache/.build-*/generated/trusted_arm64.bpf.c'):
   labels=[]
   for n,line in enumerate(src.read_text().splitlines(),1):
    match=re.match(r'arm64_l_([0-9a-f]+):',line)
    if match:labels.append(dict(line=n,P=hex(int(match[1],16))))
   if labels:(R/'next-source-pc-map.json').write_text(json.dumps(dict(source=str(src),labels=labels))+'\n')
  time.sleep(3)
state='pipeline pending';nxt='Read next-error.txt and resume the first incomplete step; preserve claims and existing verdicts.'
try:
 await_file(R/'generate.rc')
 if (R/'generate.rc').read_text().strip()!='0':raise RuntimeError('generation failed; read generate.log')
 run(['python3',str(R/'prepare-next.py')],'prepare-next.log');d=json.loads((R/'next-decision.json').read_text())
 accepted=False
 if d['state']=='reserved':
  with (R/'next-server.log').open('w') as log:p=subprocess.Popen(['setsid','nohup','python3',str(R/'next-server.py')],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
  (R/'next-server.pid').write_text(str(p.pid)+'\n');t=json.loads((R/'next-transfer.json').read_text());base=f"http://{t['ip']}:{t['port']}"
  (C/'spark-relay/req/atetframe359-2.sh').write_text('# host: spark1\nset -e\nr=/home/yunwei37/kprog-verify/atetframe359-next\nmkdir -p "$r"\ncurl -fsS '+base+'/load-next.py -o "$r/load.py" < /dev/null\nsetsid nohup python3 "$r/load.py" 1 > "$r/worker.log" 2>&1 < /dev/null &\necho $! > "$r/worker.pid"\ncat "$r/worker.pid" < /dev/null\n')
  await_file(R/'atetframe359-001-result.tar.gz');run(['python3',str(R/'collect-next.py')],'collect-next.log');e=json.loads((R/'next-instruction-evidence.json').read_text());accepted=e['status']=='accepted';state='new candidate '+e['status']+'; first verdict indexed'
  os.kill(int((R/'next-server.pid').read_text()),15)
 elif d['state']=='retained':accepted=d.get('index',{}).get('verdict')=='accepted';state='retained candidate verdict; zero loads'
 else:state=d['state']+'; zero loads'
 if accepted:
  run(['bash',str(C/'wt.sh'),'land','atetframe359'],'next-land.log');(R/'next-landed.txt').write_text(subprocess.check_output(['git','rev-parse','HEAD'],cwd='/workspaces/repository',stdin=subprocess.DEVNULL,text=True));state+='; landed and worktree removed';nxt='Named request accepted on landed source. Coordinator census records the landed source and application counts; retain this verdict without regeneration or reload.'
 else:
  run(['bash',str(C/'wt.sh'),'drop','atetframe359'],'next-drop.log');state+='; candidate saved and worktree removed';nxt='Read next-instruction-evidence.json and next-decision.json. Continue from the newly measured instruction with native semantics and NZCV kept, and a rounded chain at most 512 B. The new candidate commits are saved under worktrees-saved; issue no repeat load.'
except Exception:
 (R/'next-error.txt').write_text(traceback.format_exc());state='pipeline stopped; preserve current state and resume first incomplete step'
 if W.exists():
  run(['bash',str(C/'wt.sh'),'drop','atetframe359'],'next-error-drop.log')
 nxt='Read next-error.txt; candidate commits are saved after dropping the task worktree. Resume the first incomplete step using existing generated B, claim and load outputs.'
finally:
 runpy.run_path(str(R/'save-final.py'))['save'](state,nxt)
 (R/'next-completion.done').write_text('complete\n')
