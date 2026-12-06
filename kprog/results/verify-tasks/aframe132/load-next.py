from pathlib import Path
import subprocess,json,hashlib,re
R=Path('/workspaces/kprog-raw/aframe132')
req='arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY'
assert (R/'generation.rc').read_text().strip()=='0'
obj=R/'gen-specialized'/req/'trusted_arm64.bpf.o'
old=Path('/workspaces/kprog-raw/aframe129/gen-specialized')/req/'trusted_arm64.bpf.o'
p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',str(old),str(obj)],capture_output=True,text=True)
(R/'bsame.txt').write_text(p.stdout+p.stderr)
assert p.returncode in (0,1),p.stderr
text=p.stdout
if text.startswith('same'):
 print('same; retained refusal, no claim or load');subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh','drop','aframe132'],check=True);subprocess.run(['python3',str(R/'finalize.py')],check=True);raise SystemExit(0)
assert text.startswith('different:'),text
q=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','lookup',str(obj),str(R/'context.json')],capture_output=True,text=True)
(R/'lookup.json').write_text(q.stdout);(R/'lookup.stderr').write_text(q.stderr)
p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','claim',str(obj),str(R/'context.json'),'aframe132'],capture_output=True,text=True)
(R/'claim.json').write_text(p.stdout);(R/'claim.stderr').write_text(p.stderr);(R/'claim.rc').write_text(str(p.returncode)+'\n')
if p.returncode in (0,3):
 print('retained' if p.returncode==0 else 'busy')
 (R/'needs-finalize').write_text('retained or busy; inspect claim before worktree action\n')
 action = 'land' if p.returncode == 0 and json.loads(p.stdout).get('verdict') == 'accepted' else 'drop'
 with (R/('worktree-'+action+'.log')).open('w') as f:
  a=subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh',action,'aframe132'],stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL)
 (R/('worktree-'+action+'.rc')).write_text(str(a.returncode)+'\n')
 subprocess.run(['python3',str(R/'finalize.py')],check=True)
 raise SystemExit(0)
assert p.returncode==1,(p.returncode,p.stderr)
subprocess.run(['python3',str(R/'package.py'),'specialized','132'],check=True)
s=(R/'load-driver.template.py').read_text();s=re.sub(r'^EXPECTED_SHA=.*$', 'EXPECTED_SHA='+repr(hashlib.sha256(obj.read_bytes()).hexdigest()), s, count=1, flags=re.M)
(R/'load-driver.py').write_text(s)
with (R/'load-server.log').open('xb') as f:
 p=subprocess.Popen(['setsid','nohup','python3',str(R/'load-server.py')],stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,start_new_session=True)
(R/'load-server.pid').write_text(str(p.pid)+'\n')
relay=Path('/workspaces/.agent-state/kprog-lanes/coordinator/spark-relay/req/aframe132-1.sh')
assert not relay.exists()
relay.write_text("""# host: spark1
set -e
r=/home/yunwei37/kprog-verify/aframe132-load
mkdir -p "$r/ws"
curl -fsS http://10.42.1.21:19732/batch-132.tar.gz -o "$r/batch-132.tar.gz" < /dev/null
tar -xzf "$r/batch-132.tar.gz" -C "$r/ws" < /dev/null
curl -fsS http://10.42.1.21:19732/load-driver.py -o "$r/load-driver.py" < /dev/null
setsid nohup python3 "$r/load-driver.py" > "$r/driver.log" 2>&1 < /dev/null &
echo $! > "$r/driver.pid"
cat "$r/driver.pid" < /dev/null
""")
print('reserved; first load queued, server',p.pid)
