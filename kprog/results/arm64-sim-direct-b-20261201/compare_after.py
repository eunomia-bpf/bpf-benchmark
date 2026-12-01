#!/usr/bin/env python3
"""Second half of compare_b.py: build B with HEAD's arm64_sim_direct.h inside a copy of the exact
service bundle snapshot used for 'before' (the live root bundle changed between the two halves),
entries in parallel, metadata reused from the 'before' run."""
from pathlib import Path
import hashlib,json,os,shutil,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
ROOT=Path('/workspaces/repository');QROOT=ROOT/'.cache/qemu-arm64-root';NB=QROOT/'artifacts/user/native-bpf/arm64'
work=Path(sys.argv[1])
entries=[('tracee/tracee.native.o','tracepoint__exec_test'),('tracee/tracee.native.o','tracepoint__sched__sched_process_fork'),
 ('tracee/tracee.native.o','syscall_checker'),('tetragon/bpf_execve_event.native.o','event_execve'),
 ('tetragon/bpf_generic_kprobe.native.o','generic_kprobe_actions'),('tetragon/bpf_generic_kprobe.native.o','generic_kprobe_process_filter')]
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
variant='after2';bundle=work/variant/'kprog-service'
shutil.copytree(work/'before/kprog-service',bundle,symlinks=True)
shutil.copyfile(ROOT/'kprog/arm64/arm64_sim_direct.h',bundle/'kprog/arm64/arm64_sim_direct.h')
btf=work/'arm64.btf';linker=QROOT/'usr/local/bin/native-link';loader=QROOT/'usr/local/lib/bpfrejit/libnative_loader.so'
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',QEMU_LD_PREFIX=str(QROOT),
 QEMU_SET_ENV='LD_LIBRARY_PATH=/usr/lib/llvm-18/lib:/usr/lib/aarch64-linux-gnu',
 CLANG=str(bundle/'kprog/stock-path/bin/clang'),KPROG_REAL_CLANG='/usr/lib/llvm-18/bin/clang',
 KPROG_ARM64_SYSROOT=str(QROOT),KPROG_KERNEL_BTF=str(btf),BPFREJIT_NATIVE_LOADER_SO=str(loader))
env.pop('KPROG_TRUSTED_COMPILE_STATE',None)
(work/variant/'real').mkdir();(work/variant/'link').symlink_to(work/variant/'real')
def run(item):
 rel,entry=item
 md=work/'before'/(entry+'.metadata.json')
 b=json.loads((work/'result_before.json').read_text())[entry] if (work/'result_before.json').exists() else None
 out=work/variant/entry/'generated';out.parent.mkdir()
 argv=['taskset','-c','12-19','python3',str(bundle/'kprog/trusted_service.py'),'generate-post','2',str(NB/rel),entry,str(md),str(out),str(linker),str(work/variant/'link'/'cache')]
 with (work/variant/(entry+'.log')).open('wb') as log:rc=subprocess.run(argv,env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT).returncode
 a=json.loads((out/'artifacts.json').read_text())
 return entry,dict(rc=rc,B=sha(a['simulator_object']),proof=sha(a['native_proof_object']))
with ThreadPoolExecutor(3) as ex:
 res=dict(ex.map(run,entries))
json.dump(res,open(work/'result_after2.json','w'),indent=1);print(json.dumps(res,indent=1))
