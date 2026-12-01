"""Rebuild verification components through the retained x86 image recipe."""
from pathlib import Path
from datetime import datetime,timezone
import fcntl,gzip,hashlib,io,json,os,shutil,subprocess,tarfile,traceback
ROOT=Path('/workspaces/repository');OUT=ROOT/'kprog/results/x86-verify-20261201';RAW=Path('/var/tmp/kprog-tmp/x86verify/build');STAGE=ROOT/'vendor/build/native-bpf/x86/stage';EXPORT=ROOT/'.cache/container-images/x86_64-runner-runtime.image.tar';TAG='bpf-benchmark/kprog:current';cid=None
r=dict(pid=os.getpid(),started=datetime.now(timezone.utc).isoformat(),status=None,source_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip())
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save():(RAW/'controller.json').write_text(json.dumps(r,indent=2)+'\n')
def call(args):return subprocess.check_output(args,stdin=subprocess.DEVNULL,stderr=subprocess.STDOUT)
def pfiles():return {str(p.relative_to(ROOT)):dict(bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(STAGE.rglob('*')) if p.is_file() and 'kprog-service' not in p.relative_to(STAGE).parts}
def imagefiles(prefix):
 data=call(['docker','cp',cid+':'+prefix,'-'])
 with tarfile.open(fileobj=io.BytesIO(data)) as t:return {m.name.removeprefix('./'):hashlib.sha256(t.extractfile(m).read()).hexdigest() for m in t if m.isfile()}
try:
 r['phase']='preflight';before=pfiles();baseline=json.loads(gzip.decompress((ROOT/'kprog/results/post-verdict-20261130/x86-image-native-p-before.json.gz').read_bytes()));assert before==baseline and len(before)==119
 r['native_p_before']=before;r['p_baseline']='kprog/results/post-verdict-20261130/x86-image-native-p-before.json.gz';r['d295_receipt']='kprog/results/core-header-route-20261128/image-x86-map-identity-20261129-controller.json'
 frozen=json.loads(Path('/workspaces/kprog-raw/perf/remove-verification-layer-20261130/frozen-before.json').read_text());assert all(sha(ROOT/p)==h for p,h in frozen.items())
 producers=set(p for p in (ROOT/'vendor/bpf').glob('*') if p.is_file())
 producers.update(p for p in (ROOT/'kprog/x86/native_lab/native_link').rglob('*') if p.is_file() and 'target' not in p.parts and '.git' not in p.parts)
 for p in [STAGE/'native-link',STAGE/'kprog-perf-context-lto',ROOT/'kprog/x86/native_lab/native_link/target/release/native-link']:
  if p.is_file():producers.add(p)
 r['producer_sha256_before']={str(p.relative_to(ROOT)):sha(p) for p in sorted(producers)}
 r['verification_history']=call(['git','log','--oneline','a7cecb664b39251335f3119d63e4a4de4d992a53..HEAD','--','kprog/libnativeloader','kprog/trusted_generation.py','kprog/trusted_service.py','kprog/x86/trusted_specializer.py','kprog/x86/packet_bounds_ir.cpp']).decode()
 r['phase']='component-build';save()
 with (RAW/'component-build.log').open('w') as log:r['component_build_status']=subprocess.run(['make','-f','kprog/results/post-verdict-20261130/Makefile','build-x86'],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT).returncode
 assert r['component_build_status']==0
 with open('/workspaces/.agent-state/kprog-lanes/locks/image','a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX);assert before==pfiles();r['phase']='image-build';old=json.loads(call(['docker','image','inspect',TAG]))[0];r['previous_image']=old['Id'];assert old['Id'].startswith('sha256:9c3a8c7fbf6e');assert EXPORT.is_file() and not EXPORT.is_symlink();shutil.copy2(EXPORT,RAW/'previous-export.image.tar')
  service=STAGE/'kprog-service';names=json.loads((service/'files.json').read_text());r['service_sha256']={n:sha(service/n) for n in names+['files.json']};r['loader_sha256']=sha(ROOT/'runner/build-llvmbpf/native_loader/libnative_loader.so')
  command=json.loads((ROOT/'kprog/results/post-verdict-20261130/x86-image-completed.json').read_text())['command'];command=[('ARTIFACT_ROOT='+str(RAW)) if a.startswith('ARTIFACT_ROOT=') else a for a in command];command+=['-ohost-kernel-x86','-o/workspaces/.agent-state/kprog-ck/build-x86/arch/x86/boot/bzImage'];r['command']=command;save()
  with (RAW/'image-build.log').open('w') as log:r['recipe_status']=subprocess.run(command,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT).returncode
  assert r['recipe_status']==0
  image=json.loads(call(['docker','image','inspect',TAG]))[0];assert image['Architecture']=='amd64' and image['Config']==old['Config'];r['image']=image['Id'];cid=call(['docker','create',TAG]).decode().strip()
  actual=imagefiles('/artifacts/user/native-bpf/x86_64/.');expected={str(p.relative_to(STAGE)):sha(p) for p in STAGE.rglob('*') if p.is_file() and ('kprog-service' not in p.relative_to(STAGE).parts or str(p.relative_to(service)) in r['service_sha256'])};assert all(actual[n]==h for n,h in expected.items());r['image_payload_files_equal']=len(expected)
  loader=imagefiles('/usr/local/lib/bpfrejit/libnative_loader.so');assert list(loader.values())==[r['loader_sha256']]
  artifact=RAW/'container-images/x86_64-runner-runtime.image.tar';assert artifact.is_file() and not artifact.is_symlink();newsha=sha(artifact);tmp=EXPORT.with_name(EXPORT.name+'.x86verify-new');assert not tmp.exists();shutil.copyfile(artifact,tmp);assert sha(tmp)==newsha;os.replace(tmp,EXPORT);assert not EXPORT.is_symlink();r['export']=dict(path=str(EXPORT),bytes=EXPORT.stat().st_size,sha256=sha(EXPORT),regular=True);assert r['export']['sha256']==newsha
  assert before==pfiles();assert all(sha(ROOT/p)==h for p,h in r['producer_sha256_before'].items());assert all(sha(ROOT/p)==h for p,h in frozen.items());r.update(native_p_files_equal=len(before),producer_files_equal=len(producers),frozen_files_equal=len(frozen),status=0,phase='image-ready')
except Exception:r.update(status=1,error=traceback.format_exc())
finally:
 if cid:
  try:call(['docker','rm',cid])
  except Exception:r.update(status=1,cleanup_error=traceback.format_exc())
 r['finished']=datetime.now(timezone.utc).isoformat();save();(RAW/'exit-code').write_text(str(r['status'])+'\n');shutil.copy2(RAW/'controller.json',OUT/'image-receipt.json');print(json.dumps({k:r.get(k) for k in ['status','phase','image','native_p_files_equal','error']}),flush=True)
raise SystemExit(r['status'])
