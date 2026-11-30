from pathlib import Path
from datetime import datetime,timezone
import json,subprocess,os,hashlib,fcntl,shutil,traceback
out=Path(__file__).resolve().parent;r=json.loads((out/'controller.json').read_text());r.update(pid=os.getpid(),started=datetime.now(timezone.utc).isoformat(),status=None,phase='image-lock');scratch=Path(r['scratch']);canonical=Path('.cache/container-images/x86_64-runner-runtime.image.tar');tag='bpf-benchmark/kprog:current';container=None;committed=False
ROOT=Path('/workspaces/repository');stage=ROOT/'vendor/build/native-bpf/x86/stage';built=ROOT/'runner/build-llvmbpf/native_loader/libnative_loader.so'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save():(out/'controller.json').write_text(json.dumps(r,indent=2)+'\n')
def call(argv):return subprocess.check_output(argv,text=True,stderr=subprocess.STDOUT).strip()
def producers():return {str(p):sha(p) for p in stage.rglob('*') if p.is_file() and 'kprog-service' not in p.relative_to(stage).parts}
try:
 r['phase']='waiting-existing-build-x86-image-lock';save()
 with (out/'component-build.log').open('w') as log:r['component_build_status']=subprocess.run(['make','-f','kprog/results/post-verdict-20261130/Makefile','build-x86'],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT).returncode
 assert r['component_build_status']==0
 r['expected_loader_sha256']=sha(built);r['loader_sha256_bound_after_build']=True;save()
 with Path('/workspaces/.agent-state/kprog-lanes/locks/image').open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX);frozen=json.loads(Path('/workspaces/kprog-raw/perf/remove-verification-layer-20261130/frozen-before.json').read_text());assert all(sha(p)==h for p,h in frozen.items());assert all(sha(p)==h for p,h in r['source_sha256'].items());assert sha(built)==r['expected_loader_sha256'];p_before=producers();assert len(p_before)==119
  oldimage=json.loads(call(['docker','image','inspect',tag]))[0];r['previous_image']=oldimage['Id'];assert oldimage['Id']=='sha256:b5f3cec829a15c823c89102a24835b81dbca95c401e7f791273e44003e290cc5';assert canonical.is_file() and not canonical.is_symlink();r['previous_export']=dict(bytes=canonical.stat().st_size,sha256=sha(canonical));assert r['previous_export']['sha256']=='4581b84dfa88af90486d9bd2455b4db5e61b242ee08851f51d4a98afb2a8c597';backup=scratch/'previous-export.image.tar';shutil.copy2(canonical,backup);assert sha(backup)==r['previous_export']['sha256'];r['previous_export']['backup']=str(backup)
  kernel=Path('/workspaces/.agent-state/kprog-ck/build-x86/arch/x86/boot/bzImage');kernel_sha=sha(kernel);r.update(phase='image-build',native_p_before=p_before,kernel_before_sha256=kernel_sha);save()
  with (out/'image-build.log').open('w') as log:r['recipe_status']=subprocess.run(r['command'],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT).returncode
  assert r['recipe_status']==0;image=json.loads(call(['docker','image','inspect',tag]))[0];assert image['Architecture']=='amd64';r['image']=image['Id'];r['config_equal']=image['Config']==oldimage['Config'];assert r['config_equal']
  container=call(['docker','create',tag]);loader_hashes={}
  for i,name in enumerate(['/usr/local/lib/bpfrejit/libnative_loader.so']):
   p=scratch/('installed-loader-'+str(i)+'.so');call(['docker','cp',container+':'+name,str(p)]);b=p.read_bytes();assert sha(p)==r['expected_loader_sha256'] and b'open post native proof' in b and b'kprog-verdict ' in b and b'invalid immutable-map metadata' not in b;loader_hashes[name]=sha(p)
  bundle=scratch/'installed-service';call(['docker','cp',container+':/artifacts/user/native-bpf/x86_64/kprog-service',str(bundle)]);names=json.loads((stage/'kprog-service/files.json').read_text());assert len(names)==296
  for name in names+['files.json']:assert sha(bundle/name)==sha(stage/'kprog-service'/name),name
  r['installed_loader_hashes']=loader_hashes;r['installed_service_resource_files_equal']=296;assert sha(bundle/'llc-18')==r['expected_llc_sha256'];r['installed_llc_sha256']=sha(bundle/'llc-18');assert p_before==producers() and all(sha(p)==h for p,h in frozen.items()) and all(sha(p)==h for p,h in r['source_sha256'].items()) and sha(kernel)==kernel_sha
  artifact=scratch/'container-images/x86_64-runner-runtime.image.tar';assert artifact.is_file() and not artifact.is_symlink();newsha=sha(artifact);tmp=canonical.with_name(canonical.name+'.new-'+str(os.getpid()));assert not tmp.exists();shutil.copyfile(artifact,tmp);assert sha(tmp)==newsha
  with tmp.open('rb') as f:os.fsync(f.fileno())
  os.replace(tmp,canonical);committed=True;assert not canonical.is_symlink() and sha(canonical)==newsha;r.update(status=0,phase='image-ready-frozen-check-pending',export=dict(path=str(canonical.resolve()),bytes=canonical.stat().st_size,sha256=newsha,regular=True),native_p_files_equal=119,frozen_files_equal=len(frozen),kernel_unchanged=True)
except Exception:
 r.update(status=1,error=traceback.format_exc())
 if r.get('previous_image') and not committed:
  try:call(['docker','tag',r['previous_image'],tag])
  except Exception:r['restore_tag_error']=traceback.format_exc()
finally:
 if container:
  try:call(['docker','rm',container])
  except Exception:r.update(status=1,cleanup_error=traceback.format_exc())
 r['finished']=datetime.now(timezone.utc).isoformat();save();(out/'exit-code').write_text(str(r['status'])+'\n');print(json.dumps({k:r.get(k) for k in ['pid','status','phase','image','export','error','cleanup_error']}),flush=True)
