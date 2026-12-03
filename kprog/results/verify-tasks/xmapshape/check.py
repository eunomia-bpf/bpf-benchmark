from pathlib import Path
import json,os,shutil,subprocess,sys,runpy,contextlib,io
R=Path('/workspaces/kprog-raw/xmapshape');W=Path(os.environ.get('VERIFY_ROOT','/workspaces/repository'));V=W/'kprog/verify'
def run(argv,**kw):
 p=subprocess.run([str(a) for a in argv],stdin=subprocess.DEVNULL,capture_output=True,text=True,**kw)
 if p.returncode:raise AssertionError((argv,p.returncode,p.stdout,p.stderr))
 return p
for p in (V/'inner_shapes.py',V/'verify_guest.py'):
 compile(p.read_text(),str(p),'exec')
for n in ('run_guest.sh','run_guest_arm64.sh'):run(['sh','-n',V/n])
d=json.loads((R/'retained.json').read_text());r=(R/'requests.tsv').read_text().strip().split('\t');k=r[0]+'-'+r[2]
g=R/'gen'/k;g.mkdir(parents=True,exist_ok=True)
a=json.loads((Path(d['current_gen_json']).parent/'artifacts.json').read_text())
old=Path(a['simulator_object']);new=g/old.name;shutil.copyfile(old,new);a['simulator_object']=str(new)
(g/'artifacts.json').write_text(json.dumps(a));(g/'gen.json').write_text(json.dumps(dict(status='generated',source='census-control',retained=d)))
p=run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',old,new]);(R/'bsame.txt').write_text(p.stdout);assert 'same' in p.stdout,p.stdout
mock=R/'mock-bin';mock.mkdir(exist_ok=True)
(mock/'taskset').write_text('#!/bin/sh\nprintf "%s\\n" "$@" > "$CAPTURE"\n');(mock/'taskset').chmod(0o755)
for arch,name,req,baseline in (
 ('x86','run_guest.sh',R/'requests.tsv',Path('/workspaces/kprog-raw/verify-baseline-20261202/inner')),
 ('arm64','run_guest_arm64.sh',R/'arm64-requests.tsv',Path('/workspaces/kprog-raw/verify-arm64-20261202/inner'))):
 out=R/(arch+'-wiring');env=dict(os.environ,REQ=str(req),PATH=str(mock)+':'+os.environ['PATH'],CAPTURE=str(R/(arch+'-argv.txt')))
 env.pop('INNER',None)
 p=run(['sh',V/name,'1',R/'gen',out],env=env);(R/(arch+'-wiring.log')).write_text(p.stdout+p.stderr)
 row=req.read_text().strip().split('\t');key=row[0]+'-'+row[2]
 shape=out/'inner'/(key+'.json')
 assert json.loads(shape.read_text())==json.loads((baseline/(key+'.json')).read_text())
 assert str(out/'inner') in (R/(arch+'-argv.txt')).read_text() if arch=='x86' else str(out/'inner') in next(R.glob('arm64-wiring.*.job.sh')).read_text()
 print(arch,'default shapes match retained maps; launcher passes default INNER')
# All x86 templates used in the retained baseline remain byte-for-byte equivalent as JSON.
p=run(['python3',V/'inner_shapes.py','/workspaces/kprog-raw/verify-baseline-20261202/requests.tsv',R/'all-x86-inner'])
shapes=list((R/'all-x86-inner').glob('*.json'))
for s in shapes:assert json.loads(s.read_text())==json.loads((Path('/workspaces/kprog-raw/verify-baseline-20261202/inner')/s.name).read_text())
print(len(shapes),'x86 per-request template sets match retained baseline')
# Missing recorded template: both launchers must stop before their guest launch.
fixture=R/'missing-record';fixture.mkdir(exist_ok=True)
bad=r[:];bad[4]=str(fixture/'details/shim-logs/kprog-verdicts'/r[2]/'generated/request.native.o')
(R/'missing-record.tsv').write_text('\t'.join(bad)+'\n')
for arch,name in (('x86','run_guest.sh'),('arm64','run_guest_arm64.sh')):
 env=dict(os.environ,REQ=str(R/'missing-record.tsv'),PATH=str(mock)+':'+os.environ['PATH'],CAPTURE=str(R/(arch+'-missing-argv.txt')));env.pop('INNER',None)
 p=subprocess.run(['sh',str(V/name),'1',str(R/'gen'),str(R/(arch+'-missing'))],env=env,stdin=subprocess.DEVNULL,capture_output=True,text=True)
 msg=p.stdout+p.stderr;(R/(arch+'-missing.log')).write_text(msg)
 assert p.returncode!=0 and len(msg.splitlines())==1 and r[2] in msg and next(m['name'] for m in json.loads(Path(r[5]).read_text())['maps'] if m['map_type'] in (12,13)) in msg,msg
 assert not Path(env['CAPTURE']).exists()
 print(arch,'missing recorded shape stops before guest:',msg.strip())
# Explicit INNER missing the requested template: the guest worker stops before map syscalls.
f=runpy.run_path(str(V/'verify_guest.py'))
try:f['one'](r,R/'gen',R/'missing-verdicts',R/'absent-inner')
except SystemExit as e:
 msg=str(e);assert r[2] in msg and next(m['name'] for m in json.loads(Path(r[5]).read_text())['maps'] if m['map_type'] in (12,13)) in msg
 (R/'guest-missing.log').write_text(msg+'\n');print('guest missing shape:',msg)
else:raise AssertionError('missing shape accepted')
print('all checks passed; guest launches = 0; B loads = 0')
