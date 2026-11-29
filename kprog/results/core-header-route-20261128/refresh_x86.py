"""Build the single x86 image after the canonical producer run is accepted."""
from pathlib import Path
import datetime,fcntl,json,os,resource,subprocess,sys,tarfile,traceback
ROOT=Path('/workspaces/repository');OUT=Path(__file__).resolve().parent
BASE=Path('/workspaces/.agent-state/kprog-ck/build-x86');LOCKS=Path('/workspaces/.agent-state/kprog-lanes/locks')
NAME=sys.argv[1] if len(sys.argv)>1 else 'image-refresh';D=OUT/NAME;D.mkdir(exist_ok=False)
os.sched_setaffinity(0,{16,18});resource.setrlimit(resource.RLIMIT_AS,(48*1024**3,48*1024**3))
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
def output(cmd):return subprocess.check_output(cmd,cwd=ROOT,text=True).strip()
def current():return output(['docker','image','inspect','--format','{{.Id}}','bpf-benchmark/kprog:current'])
r=dict(pid=os.getpid(),started_utc=now(),status='running',phase='producer-review',commands=[],scope='15:52Z item3 single x86 image; existing kernel/app/framework, current canonical native P, common linker/loader. No guest or timing.')
def save():(OUT/(NAME+'-controller.json')).write_text(json.dumps(r,indent=2)+'\n')
def run(cmd,stem):
 row=dict(command=cmd,started_utc=now(),log=str(D/(stem+'.log')));r['commands'].append(row);save()
 with Path(row['log']).open('wb') as f:p=subprocess.run(cmd,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,env=dict(os.environ,CARGO_BUILD_JOBS='2',CMAKE_BUILD_PARALLEL_LEVEL='2'))
 row.update(returncode=p.returncode,ended_utc=now());save()
 if p.returncode:raise RuntimeError(row)
def verify_copy(cid,remote,expected,directory=False):
 prefix=Path(remote).name+'/' if directory else ''
 command=['docker','cp',cid+':'+remote,'-'];seen=set();total=0
 with (D/('payload-'+Path(remote).name+'.stderr')).open('wb') as error:
  p=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=error)
  try:
   with tarfile.open(fileobj=p.stdout,mode='r|') as tar:
    for member in tar:
     if member.isdir():continue
     if not member.name.startswith(prefix):raise RuntimeError(('unexpected payload prefix',member.name,prefix))
     name=member.name[len(prefix):];host=expected[name];assert name not in seen
     if member.issym():
      assert host.is_symlink() and os.readlink(host)==member.linkname,(remote,name,'link target')
      seen.add(name);continue
     if not member.isfile():raise RuntimeError(('unexpected payload entry',member.name))
     assert not host.is_symlink(),(remote,name,'file type')
     assert member.size==host.stat().st_size,(remote,name,'size')
     with host.open('rb') as original:
      data=tar.extractfile(member)
      while chunk:=data.read(1024*1024):
       assert original.read(len(chunk))==chunk,(remote,name,'content');total+=len(chunk)
      assert original.read(1)==b'',(remote,name,'trailing bytes')
     seen.add(name)
  finally:p.stdout.close();code=p.wait()
  assert code==0,command
 assert seen==set(expected),(remote,'missing files',set(expected)-seen)
 return dict(command=command,files=len(seen),bytes=total,all_payload_bytes_equal=True)
try:
 save();producer=json.loads((OUT/'producer-regeneration-entry-review.json').read_text())
 assert producer['all_architectures_build']
 r['producer']=dict(pid=producer['controller_pid'],ended_utc=producer['ended_utc'])
 with open(LOCKS/'image','a') as image,open(LOCKS/'build-c','a') as build:
  fcntl.flock(image,fcntl.LOCK_EX);fcntl.flock(build,fcntl.LOCK_EX)
  assert output(['git','branch','--show-current'])=='master'
  r['app_revision']=output(['git','-C','vendor/repos/opentelemetry-ebpf-profiler','rev-parse','HEAD']);assert r['app_revision']=='2689a430a04318cb69f79f76adcba10dd40bb218'
  r.update(source_revision=output(['git','rev-parse','HEAD']),old_image=current(),phase='common-products');save()
  run(['cargo','build','--locked','--release','-j2','--manifest-path',str(ROOT/'kprog/x86/native_lab/native_link/Cargo.toml')],'linker')
  run(['cmake','--build',str(ROOT/'runner/build-llvmbpf'),'--target','native_loader_shared','-j2'],'loader')
  stage=ROOT/'vendor/build/native-bpf/x86/stage'
  release=(BASE/'include/config/kernel.release').read_text().strip()
  run(['make','-C',str(ROOT/'vendor/bpf'),'ARCH=x86','KERNEL_RELEASE='+release,'VMLINUX_BTF='+str(BASE/'vmlinux'),str(stage/'kprog-perf-context-lto'),'JOBS=2'],'context')
  kernel=BASE/'arch/x86/boot/bzImage';cmd=['make','-C',str(ROOT),'-o',str(kernel)]
  for name in ['host-kinsn-x86','host-rust-x86','host-shim-x86','host-source-apps-x86','host-runner-x86','host-micro-programs-x86','host-stage2-programs-x86','host-x86-sim-proofs','host-bpfopt-llvm-x86','host-native-bpf-x86','host-kernel-x86']:cmd+=['-o',name]
  cmd+=['x86-runner-runtime-image-tar','HOST_KERNEL_BUILD_DIR_X86='+str(BASE),'X86_RUNNER_RUNTIME_IMAGE=bpf-benchmark/kprog:current','X86_RUNTIME_KERNEL_IMAGE='+str(kernel),'JOBS=2','IMAGE_BUILD_JOBS=2']
  r['phase']='image';save();run(cmd[:1]+['-n']+cmd[1:],'image-dry-run');run(cmd,'image');r['new_image']=current();r['phase']='payload';save()
  cid=output(['docker','create',r['new_image']]);r['inspection_container']=cid;save()
  try:
   r['payload']=[verify_copy(cid,'/artifacts/user/native-bpf/x86_64',{str(p.relative_to(stage)):p for p in stage.rglob('*') if p.is_file() or p.is_symlink()},True)]
   for remote,host in [('/usr/local/bin/native-link',ROOT/'kprog/x86/native_lab/native_link/target/release/native-link'),('/usr/local/lib/bpfrejit/libnative_loader.so',ROOT/'runner/build-llvmbpf/native_loader/libnative_loader.so'),('/artifacts/kernel/bzImage',kernel),('/artifacts/kinsn/bpf_x86_native_lab.ko',ROOT/'kinsn/module/x86/build/bpf_x86_native_lab.ko')]:
    r['payload'].append(verify_copy(cid,remote,{Path(remote).name:host}))
  finally:run(['docker','rm',cid],'inspection-container-removal')
  if r['old_image']!=r['new_image']:
   if r['old_image'] in output(['docker','image','ls','--no-trunc','-q']).splitlines():run(['docker','image','rm',r['old_image']],'old-image-retirement')
   else:r['old_image_retirement']='already absent'
  tar=ROOT/'.cache/container-images/x86_64-runner-runtime.image.tar';r['runtime_tar']=dict(path=str(tar),bytes=tar.stat().st_size)
 r.update(status='complete',phase='finished',next='Collect image/build/payload records, then frozen make check with read-only evidence. Image build is not guest or same-work acceptance.')
except Exception:r.update(status='failed',exception=traceback.format_exc())
finally:r['ended_utc']=now();save();print(json.dumps(r),flush=True)
raise SystemExit(0 if r['status']=='complete' else 1)
