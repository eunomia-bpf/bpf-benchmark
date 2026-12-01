#!/usr/bin/env python3
"""B (simulator object) from the packaged post producer, with arm64_sim_direct.h of
d8f43a7998 (before) and of HEAD (after), on real P entries that contain ADRP."""
from pathlib import Path
import hashlib,json,os,shutil,subprocess,sys
ROOT=Path('/workspaces/repository');QROOT=ROOT/'.cache/qemu-arm64-root'
NB=QROOT/'artifacts/user/native-bpf/arm64'
work=Path(sys.argv[1]);work.mkdir(parents=True,exist_ok=False)
before_h=Path(sys.argv[2]);after_h=ROOT/'kprog/arm64/arm64_sim_direct.h'
entries=[('tracee/tracee.native.o','tracepoint__exec_test'),('tracee/tracee.native.o','tracepoint__sched__sched_process_fork'),
 ('tracee/tracee.native.o','syscall_checker'),('tetragon/bpf_execve_event.native.o','event_execve'),
 ('tetragon/bpf_generic_kprobe.native.o','generic_kprobe_actions'),('tetragon/bpf_generic_kprobe.native.o','generic_kprobe_process_filter')]
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
btf=work/'arm64.btf'
from elftools.elf.elffile import ELFFile
with Path('/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux').open('rb') as f:btf.write_bytes(ELFFile(f).get_section_by_name('.BTF').data())
metadata=work/'metadata.json';metadata.write_text(json.dumps(dict(version=1,prog_type=2,maps=[],globals={})))
linker=QROOT/'usr/local/bin/native-link';loader=QROOT/'usr/local/lib/bpfrejit/libnative_loader.so'
result={}
for variant,header in [('before',before_h),('after',after_h)]:
 bundle=work/variant/'kprog-service';shutil.copytree(NB/'kprog-service',bundle,symlinks=True)
 shutil.copyfile(header,bundle/'kprog/arm64/arm64_sim_direct.h')
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',QEMU_LD_PREFIX=str(QROOT),
  QEMU_SET_ENV='LD_LIBRARY_PATH=/usr/lib/llvm-18/lib:/usr/lib/aarch64-linux-gnu',
  CLANG=str(bundle/'kprog/stock-path/bin/clang'),KPROG_REAL_CLANG='/usr/lib/llvm-18/bin/clang',
  KPROG_ARM64_SYSROOT=str(QROOT),KPROG_KERNEL_BTF=str(btf),BPFREJIT_NATIVE_LOADER_SO=str(loader))
 env.pop('KPROG_TRUSTED_COMPILE_STATE',None)
 (work/variant/'real').mkdir();(work/variant/'link').symlink_to(work/variant/'real')
 for rel,entry in entries:
  mapnames=[]
  for attempt in range(2):
   md=work/variant/(entry+'.metadata.json')
   md.write_text(json.dumps(dict(version=1,prog_type=2,globals={},maps=[dict(name=n,map_type=1,key_size=4,value_size=64,max_entries=1024,map_flags=0,value_offset=None) for n in mapnames])))
   out=work/variant/(entry+str(attempt))/'generated';out.parent.mkdir()
   argv=['taskset','-c','12-19','python3',str(bundle/'kprog/trusted_service.py'),'generate-post','2',str(NB/rel),entry,str(md),str(out),str(linker),str(work/variant/'link'/'cache')]
   with (work/variant/(entry+'.log')).open('wb') as log:rc=subprocess.run(argv,env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT).returncode
   rec=dict(rc=rc,maps=len(mapnames))
   if rc==0 and (out/'artifacts.json').exists():
    a=json.loads((out/'artifacts.json').read_text())
    rec.update(B=sha(a['simulator_object']),proof=sha(a['native_proof_object']));break
   import re
   m=re.search(r"original map declaration: \[(.*?)\]",(out.parent/'cache.json').read_text())
   if not m:rec['error']=(out.parent/'cache.json').read_text()[-300:];break
   mapnames=[x.strip("' ") for x in m.group(1).split(',')]
  result.setdefault(entry,{})[variant]=rec
  print(variant,entry,rec,flush=True)
summary={e:dict(v,identical=(v['before']==v['after'] and v['before']['rc']==0)) for e,v in result.items()}
(work/'result.json').write_text(json.dumps(dict(before_header_sha256=sha(before_h),after_header_sha256=sha(after_h),entries=summary),indent=1))
print(json.dumps({e:s['identical'] for e,s in summary.items()}))
