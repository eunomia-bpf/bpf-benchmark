import csv,hashlib,json,os,pathlib,re,subprocess,sys,time,shutil,datetime
raw=pathlib.Path('/workspaces/kprog-raw/cxa-retevent32');work=pathlib.Path('/var/tmp/kprog-worktrees/kprog-cxa-cpp26');repo=pathlib.Path('/workspaces/repository');scratch=pathlib.Path('/var/tmp/kprog-tmp/cxa-retevent32')
state=raw/'verification.json';index='/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py';sys.path.insert(0,str(pathlib.Path(index).parent));from vindex import request_context,load_inputs

def record(**values):state.write_text(json.dumps(dict(workers=1,kernel_release=pathlib.Path('/workspaces/.agent-state/kprog-ck/build-arm64/include/config/kernel.release').read_text().strip(),requested_kernel_check='Linux 6.19.6 unperformed',**values),indent=2))
def active(pid,script):
 try:return str(script).encode()in pathlib.Path('/proc/'+str(pid)+'/cmdline').read_bytes()
 except FileNotFoundError:return False
def combined_frame(text, entry):
 functions = {}
 for document in text.split('\n---\n'):
  size = re.search(r'^  stackSize: +(\d+)$', document, re.M)
  name = re.search(r'^name: +(\S+)', document, re.M)
  if size and name:
   called = set(re.findall(r'\b(?:JAL|CALL) +@([A-Za-z0-9_$.-]+)', document.split('body:             |',1)[-1]))
   functions[name[1].strip("\"'")] = (int(size[1]), called)
 if entry not in functions:raise ValueError('entry frame absent from measured MIR')
 visiting = set();depths = {}
 def depth(name):
  if name in depths:return depths[name]
  if name in visiting:raise ValueError('recursive frame graph needs checker observation')
  visiting.add(name);size,called = functions[name]
  value = ((size+31)//32)*32 + max((depth(x) for x in called if x in functions),default=0)
  visiting.remove(name);depths[name] = value;return value
 return [v[0]for v in functions.values()], depth(entry)

record(status='queued',after='generation-state.json')
while True:
 generation=json.loads((raw/'generation-state.json').read_text())
 if generation['status']=='generated':break
 if generation['status']in('unit-failure','generation-error','source-changed','preceding-step-error'):record(status='preceding-step-error',step=generation);raise SystemExit(1)
 time.sleep(5)
candidate=generation['candidate'];rows=list(csv.reader((raw/'requests.tsv').open(),delimiter='\t'));measurements=[];ready=[]
for row in rows:
 key=row[0]+'-'+row[2];directory=raw/'gen'/key
 if not(directory/'gen.json').exists()or json.loads((directory/'gen.json').read_text()).get('status')!='generated':measurements.append(dict(request=key,status='generation-error'));continue
 ordered=scratch/'cache'/key/'trusted_arm64.bpf.ordered.mir';frame=scratch/(row[2]+'.measured-frame.mir')
 command=['llc-18','-O2','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-basic-block-sections=labels','-non-global-value-max-name-size=4294967295','-start-before=prologepilog','-stop-after=prologepilog',str(ordered),'-o',str(frame)]
 with(raw/(row[2]+'.tag32-frame.log')).open('x')as log:rc=subprocess.run(['bash','-c','ulimit -v 6291456; exec taskset -c 14 "$@"','frame',*command],stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL).returncode
 if rc:measurements.append(dict(request=key,status='frame-measurement-error',exit=rc));continue
 artifact=json.loads((directory/'artifacts.json').read_text())
 sizes,combined=combined_frame(frame.read_text(),artifact['simulator_program']);frame.unlink()
 measurements.append(dict(request=key,status='measured',stack_sizes=sizes,combined_call_chain_bytes=combined,source_commit=candidate))
 if sizes and combined<=512:ready.append(row)
record(status='measured',candidate=candidate,frames=measurements)
(raw/'tag32-frames.json').write_text(json.dumps(measurements,indent=2))
if not ready:record(status='frame-remaining',candidate=candidate,frames=measurements);raise SystemExit(0)
while active(89389, '/workspaces/kprog-raw/cxa-frame17/tag-live-once/driver.py') or active(110730, '/workspaces/kprog-raw/cxa-copy23/driver.py') or active(119247, '/workspaces/kprog-raw/cxa-tagpack24/driver.py') or active(131120, '/workspaces/kprog-raw/cxa-cpp26/packed/driver.py') or active(138370, '/workspaces/kprog-raw/cxa-send31/driver.py'):time.sleep(5)
binary=pathlib.Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b');binary_hash=hashlib.sha256(binary.read_bytes()).hexdigest()
reference=json.loads(pathlib.Path('/workspaces/kprog-raw/cxa-counted4/arm64_qemu_corpus_19700101_000003_665543-post-5sOQk2.two-latch3.context.json').read_text())
if binary_hash!=reference['verify_b_sha256']:raise SystemExit('retained verification binary changed')
inner=pathlib.Path('/workspaces/kprog-raw/cxa-retevent32/inner');selected=[];retained=[]
with pathlib.Path('/workspaces/kprog-raw/coordinator/vindex.tsv').open()as stream:accepted={r['request']for r in csv.DictReader(stream,delimiter='\t')if r['verdict']=='accepted'}
for row in ready:
 key=row[0]+'-'+row[2]
 if key in accepted:retained.append(dict(request=key,verdict='accepted',status='retained request'));continue
 directory=raw/'gen'/key;artifact=json.loads((directory/'artifacts.json').read_text());shape=json.loads((inner/(key+'.json')).read_text());context=request_context(row,artifact,binary_hash,shape);context_path=raw/(key+'.tag32.context.json');context_path.write_text(json.dumps(context,indent=2))
 with pathlib.Path('/workspaces/kprog-raw/coordinator/vindex.tsv').open()as stream:previous=[x for x in csv.DictReader(stream,delimiter='\t')if x['request']==key]
 if previous and pathlib.Path(previous[-1]['object']).is_file():
  prior=previous[-1];comparison=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',prior['object'],str(directory/'trusted_arm64.bpf.o')],capture_output=True,text=True,check=True)
  (raw/(row[2]+'.bsame.log')).write_text(comparison.stdout+comparison.stderr)
  if comparison.stdout.split()[0]=='same'and load_inputs(json.loads(prior['context']))==load_inputs(context):
   with(raw/(row[2]+'.same-add.log')).open('x')as log:subprocess.run(['python3',index,'add',str(directory/'trusted_arm64.bpf.o'),str(context_path),prior['verdict'],prior['log'],'cxa-retevent32'],stdout=log,stderr=subprocess.STDOUT,check=True)
   retained.append(dict(request=key,verdict=prior['verdict'],status='retained identical B',log=prior['log']));continue
 p=subprocess.run(['python3',index,'claim',str(directory/'trusted_arm64.bpf.o'),str(context_path),'cxa-retevent32'],capture_output=True,text=True)
 (raw/(row[2]+'.tag32-claim.log')).write_text(p.stdout+p.stderr)
 if p.returncode==1:selected.append(row)
 elif p.returncode==0:retained.append(json.loads(p.stdout))
 elif p.returncode==3:retained.append(dict(request=key,status='reserved',output=p.stdout))
 else:record(status='claim-error',exit=p.returncode,output=p.stdout+p.stderr,frames=measurements);raise SystemExit(p.returncode)
if selected:
 req=raw/'tag32-load.tsv';req.write_text(''.join('\t'.join(r)+'\n'for r in selected));out=raw/'verdicts-tag32';env=dict(os.environ,REQ=str(req),INNER=str(inner),VERIFY_B=str(binary),CPUS='12-13',VCPUS='2',MEM='16G')
 record(status='loading',candidate=candidate,verify_source_commit=subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip(),frames=measurements,requests=[r[0]+'-'+r[2]for r in selected])
 with(raw/'tag32-guest.log').open('x')as log:rc=subprocess.run(['bash',str(repo/'kprog/verify/run_guest_arm64.sh'),'1',str(raw/'gen'),str(out)],env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT).returncode
 for row in selected:
  key=row[0]+'-'+row[2];p=out/(key+'.json')
  if not p.exists():retained.append(dict(request=key,status='no-verdict',guest_exit=rc));continue
  verdict=json.loads(p.read_text());retained.append(dict(request=key,verdict=verdict.get('status'),log=str(out/(key+'.log.gz'))))
  if verdict.get('status')in('accepted','refused'):
   with(raw/(row[2]+'.tag32-add.log')).open('x')as log:subprocess.run(['python3',index,'add',str(raw/'gen'/key/'trusted_arm64.bpf.o'),str(raw/(key+'.tag32.context.json')),verdict['status'],str(out/(key+'.log.gz')),'cxa-retevent32'],stdout=log,stderr=subprocess.STDOUT,check=True)
record(status='observed',candidate=candidate,frames=measurements,observations=retained)
gains=[x for x in retained if x.get('verdict')=='accepted'and x.get('status')!='retained request']
if not gains:raise SystemExit(0)
if not work.exists():record(status='accepted-source-saved',candidate=candidate,frames=measurements,observations=retained);raise SystemExit(0)
head=subprocess.check_output(['git','-C',str(work),'rev-parse','HEAD'],text=True).strip()
if head!=candidate:record(status='accepted-source-changed',candidate=candidate,current=head,observations=retained);raise SystemExit(0)
with(raw/'tag32-land.log').open('x')as log:rc=subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh','land','cxa-cpp26'],stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL).returncode
if rc:record(status='landing-incomplete',exit=rc,candidate=candidate,observations=retained);raise SystemExit(rc)
landed=subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip();all_rows=list(csv.reader(pathlib.Path('/workspaces/kprog-raw/verify-arm64-20261202/requests.tsv').open(),delimiter='\t'));twins=[]
for gain in gains:
 row=next(r for r in ready if r[0]+'-'+r[2]==gain['request']);directory=raw/'gen'/gain['request'];artifact=json.loads((directory/'artifacts.json').read_text());context=json.loads((raw/(gain['request']+'.tag32.context.json')).read_text());native=pathlib.Path(row[4]).read_bytes()
 for twin in all_rows:
  if twin[3]!=row[3]or pathlib.Path(twin[4]).read_bytes()!=native:continue
  key=twin[0]+'-'+twin[2];shape_path=pathlib.Path('/workspaces/kprog-raw/verify-arm64-20261202/inner')/(key+'.json')
  if shape_path.exists():other_shape=json.loads(shape_path.read_text())
  else:
   with pathlib.Path('/workspaces/kprog-raw/coordinator/vindex.tsv').open()as stream:contexts=[x for x in csv.DictReader(stream,delimiter='\t')if x['request']==key]
   if not contexts:twins.append(dict(request=key,status='recorded shape absent'));continue
   other_shape=json.loads(contexts[-1]['context'])['inner_shapes']
  other=request_context(twin,artifact,binary_hash,other_shape)
  if load_inputs(other)!=load_inputs(context):twins.append(dict(request=key,status='different context'));continue
  path=raw/(key+'.tag32-twin.context.json');path.write_text(json.dumps(other,indent=2))
  with(raw/(key+'.tag32-twin-add.log')).open('x')as log:subprocess.run(['python3',index,'add',str(directory/'trusted_arm64.bpf.o'),str(path),'accepted',gain['log'],'cxa-retevent32'],stdout=log,stderr=subprocess.STDOUT,check=True)
  twins.append(dict(request=key,status='accepted'))
cleanup_root=pathlib.Path('/var/tmp/kprog-tmp/cxa-retevent32')
removed=[dict(path=str(p),bytes=p.stat().st_size)for p in cleanup_root.rglob('*')if p.is_file()and not p.is_symlink()]
cleanup=dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),removed=removed,bytes=sum(p['bytes']for p in removed),raw_captures=str(raw/'compiler-captures'))
shutil.rmtree(cleanup_root);(raw/'tag32-cleanup.json').write_text(json.dumps(cleanup,indent=2))
cleanup_doc=repo/'kprog/docs/cleanup-log.md';doc_changed=False
if subprocess.run(['git','-C',str(repo),'diff','--quiet','--','kprog/docs/cleanup-log.md']).returncode==0:
 with cleanup_doc.open('a')as stream:stream.write('\n'+cleanup['time']+' — cxa-retevent32: removed '+str(cleanup['bytes'])+' bytes of completed frame, test and generation intermediates from /var/tmp/kprog-tmp/cxa-retevent32 after acceptance and landing. Exact paths are retained in kprog/results/verify-tasks/cxa-retevent32-land/cleanup.json; raw captures, B and checker logs remain.\n')
 doc_changed=True
record(status='landed',candidate=candidate,landed=landed,frames=measurements,observations=retained,twins=twins,cleanup_bytes=cleanup['bytes'])
receipt=repo/'kprog/results/verify-tasks/cxa-retevent32-land';receipt.mkdir(parents=True,exist_ok=True);(receipt/'result.json').write_bytes(state.read_bytes());(receipt/'cleanup.json').write_bytes((raw/'tag32-cleanup.json').read_bytes())
message=raw/'tag32-land-message.txt';message.write_text('Record AArch64 compact-frame acceptance and exact twin associations\n\nRetain per-program frames and first checker observations, landed source and exact native-byte/context twin associations.\n')
with(raw/'tag32-land-receipt.log').open('x')as log:subprocess.run(['/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh','cxa-retevent32-land',str(message),str(receipt/'result.json'),str(receipt/'cleanup.json'),*([str(cleanup_doc)]if doc_changed else[])],stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,check=True)
