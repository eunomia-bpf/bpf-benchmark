from pathlib import Path
import subprocess,json,time,traceback,importlib.util,re,os
R=Path('/workspaces/kprog-raw/atetframe179')
OLD=Path('/workspaces/kprog-raw/atetframe177')
RELAY=Path('/workspaces/.agent-state/kprog-lanes/coordinator/spark-relay')
def state(name,**kw):
 p=R/'recovery-state.json';tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(dict(state=name,**kw),indent=2)+'\n');tmp.replace(p)
def run(args):return subprocess.run([str(x) for x in args],capture_output=True,text=True,stdin=subprocess.DEVNULL)
try:
 deadline=time.time()+1500
 state('relay_pending',source_commit='3b9a341dddc268ead07b0f213b6ef3adf4cee411',claim_owner='atetframe177',relay_request='atetframe179-1.sh')
 while not (R/'atetframe177-001-result.tar.gz').exists():
  rc=RELAY/'res/atetframe179-1.rc'
  if rc.exists():
   assert rc.read_text().strip()=='0','relay launch failed: '+rc.read_text().strip()
   pid=(RELAY/'res/atetframe179-1.out').read_text().strip()
   state('load',spark_worker_pid=pid,claim_owner='atetframe177')
  assert time.time()<deadline,'collection deadline; preserve reservation and remote outputs'
  time.sleep(5)
 r=run(['python3',R/'collect.py']);(R/'collect.log').write_text(r.stdout+r.stderr);assert r.returncode==0,r.stdout+r.stderr
 rows=json.loads((R/'load-results.json').read_text());assert len(rows)==1
 v=rows[0];summary=(R/'vlog.txt').read_text();m=re.search(r'\tB(\d+)\t',summary)
 evidence=dict(source_commit=v['source_commit'],verify_commit=v['verify_commit'],verdict=v['status'],log=v['log'],summary=summary.strip(),loads=1,generated=0)
 if m:
  b=int(m.group(1));spec=importlib.util.spec_from_file_location('map_btf',OLD/'map_btf.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
  source=mod.source_line(v['B'],b);evidence['first_instruction']=b;evidence['source']=source
  if source:
   anchors=json.loads((OLD/'generated-line-map.json').read_text())['anchors'];valid=[int(n) for n in anchors if int(n)<=source['line']]
   if valid:source['native_pc']='0x'+anchors[str(max(valid))]
 (R/'candidate-instruction-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
 state('complete',verdict=v['status'],source_commit=v['source_commit'],verify_commit=v['verify_commit'],instruction=evidence.get('first_instruction'),native_pc=evidence.get('source',{}).get('native_pc'))
 (R/'recovery.done').write_text(v['status']+'\n')
except BaseException as e:
 state('error',detail=str(e));(R/'recovery.error').write_text(traceback.format_exc());raise
