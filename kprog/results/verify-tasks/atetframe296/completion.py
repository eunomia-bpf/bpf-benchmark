from pathlib import Path
import json,subprocess,time,traceback,os,signal,re,hashlib
R=Path('/workspaces/kprog-raw/atetframe296');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');W=Path('/var/tmp/kprog-worktrees/kprog-atetframe296')
(R/'completion-started').open('x').close();deadline=time.monotonic()+1500
state='pending';accepted=False;error=None
def run(name,args):
 with (R/name).open('w') as log:q=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 (R/(name+'.rc')).write_text(str(q.returncode)+'\n')
 if q.returncode:raise RuntimeError(name+' exit '+str(q.returncode))
def wait_for(p):
 while not p.exists():
  if time.monotonic()>deadline:raise TimeoutError('Expected output pending: '+str(p))
  if not (R/'source-pc-map.json').exists():
   for source in Path('/var/tmp/kprog-tmp/atetframe296/gen').glob('*/cache/.build-*/generated/trusted_arm64.bpf.c'):
    data=source.read_bytes();labels=[]
    for n,line in enumerate(data.decode().splitlines(),1):
     match=re.match(r'arm64_l_([0-9a-f]+):',line)
     if match:labels.append(dict(line=n,P='0x'+match[1]))
    if labels:(R/'source-pc-map.json').write_text(json.dumps(dict(source_file=str(source),source_sha256=hashlib.sha256(data).hexdigest(),labels=labels)))
  time.sleep(3)
try:
 wait_for(R/'generate.rc');assert (R/'generate.rc').read_text().strip()=='0','generation failed'
 run('frame.log',['python3',str(R/'frame.py')]);run('prepare.log',['python3',str(R/'prepare-candidate.py')])
 comparisons=json.loads((R/'candidate-comparisons.json').read_text())
 if any(x['claim_exit']==1 for x in comparisons):
  wait_for(R/'atetframe296-001-result.tar.gz');run('collect.log',['python3',str(R/'collect.py')]);run('map-verdict.log',['python3',str(R/'map-verdict.py')]);run('loop-evidence.log',['python3',str(R/'loop-evidence.py')]);loads=json.loads((R/'load-results.json').read_text());accepted=any(x['status']=='accepted' for x in loads)
 elif any(x['claim_exit']==3 for x in comparisons):state='busy';raise RuntimeError('B already reserved; no load dispatched')
 else:accepted=any(x.get('retained',{}).get('verdict')=='accepted' for x in comparisons)
 run('land.log' if accepted else 'drop.log',['bash',str(C/'wt.sh'),'land' if accepted else 'drop','atetframe296']);state='landed' if accepted else 'saved-and-dropped'
except Exception as exc:
 error=str(exc);(R/'completion-error.txt').write_text(traceback.format_exc())
 if W.exists():
  try:run('blocked-drop.log',['bash',str(C/'wt.sh'),'drop','atetframe296']);state='saved-and-dropped-pending-step'
  except Exception:state='worktree-removal-error'
(R/'complete.json').write_text(json.dumps(dict(state=state,accepted=accepted,error=error),indent=2)+'\n')
run('completion-receipt.log',['python3',str(R/'report.py')])
if (R/'load-results.json').exists() and (R/'load-server.pid').exists():
 pid=int((R/'load-server.pid').read_text());p=Path('/proc')/str(pid)/'cmdline'
 if p.exists() and str(R/'load-server.py').encode() in p.read_bytes():os.kill(pid,signal.SIGTERM)
