#!/usr/bin/env python3
"""Actual packaged ARM post producer miss/hit, through registered user-mode tools."""
from pathlib import Path
import hashlib,json,os,subprocess,sys
from elftools.elf.elffile import ELFFile
ROOT=Path('/workspaces/repository');QROOT=ROOT/'.cache/qemu-arm64-root'
job=Path(sys.argv[1]);job.mkdir(parents=True,exist_ok=False)
bundle=QROOT/'artifacts/user/native-bpf/arm64/kprog-service'
native=QROOT/'artifacts/user/native-bpf/arm64/tracee/tracee.native.o'
linker=QROOT/'usr/local/bin/native-link';loader=QROOT/'usr/local/lib/bpfrejit/libnative_loader.so'
with native.open('rb') as f:
 elf=ELFFile(f);symbols=elf.get_section_by_name('.symtab')
 symbol=next(s for s in symbols.iter_symbols() if s.name=='empty_kprobe')
 assert symbol['st_size']>0
with Path('/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux').open('rb') as f:
 btf=ELFFile(f).get_section_by_name('.BTF').data()
(job/'arm64.btf').write_bytes(btf)
metadata=job/'metadata.json';metadata.write_text(json.dumps(dict(version=1,prog_type=2,maps=[],globals={})))
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',QEMU_LD_PREFIX=str(QROOT),
 QEMU_SET_ENV='LD_LIBRARY_PATH=/usr/lib/llvm-18/lib:/usr/lib/aarch64-linux-gnu',
 CLANG=str(bundle/'kprog/stock-path/bin/clang'),KPROG_REAL_CLANG='/usr/lib/llvm-18/bin/clang',
 KPROG_ARM64_SYSROOT=str(QROOT),KPROG_KERNEL_BTF=str(job/'arm64.btf'),BPFREJIT_NATIVE_LOADER_SO=str(loader))
env.pop('KPROG_TRUSTED_COMPILE_STATE',None)
(job/'real').mkdir();(job/'link').symlink_to(job/'real')  # the guest reaches its cache through /opt/bpf-benchmark -> /artifacts/user
records=[];artifacts=[]
def sha(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
for name in ['miss','hit']:
 output=job/name/'generated';output.parent.mkdir()
 argv=['python3',str(bundle/'kprog/trusted_service.py'),'generate-post','2',str(native),'empty_kprobe',str(metadata),str(output),str(linker),str(job/'link'/'cache')]
 with (job/(name+'.log')).open('wb') as log:
  rc=subprocess.run(argv,env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT).returncode
 assert rc==0,(name,rc)
 record=json.loads((output.parent/'cache.json').read_text());records.append(record)
 assert not record['error'],record['error']
 a=json.loads((output/'artifacts.json').read_text());artifacts.append(a)
 for field in ['simulator_object','native_proof_object']:
  assert Path(a[field]).is_file() and a[field].startswith(str(output)+'/'),field
 with Path(a['simulator_object']).open('rb') as f:assert ELFFile(f)['e_machine']=='EM_BPF'
assert [r['cache'] for r in records]==['miss','hit'] and records[0]['key']==records[1]['key']
pairs={k:sha(Path(artifacts[0][k])) for k in ['simulator_object','native_proof_object']}
assert pairs=={k:sha(Path(artifacts[1][k])) for k in pairs}
# The JSON differs only in materialized per-load path prefixes.
a=(job/'miss/generated/artifacts.json').read_text().replace(str(job/'miss/generated'),'<generated>')
b=(job/'hit/generated/artifacts.json').read_text().replace(str(job/'hit/generated'),'<generated>')
assert a==b
assert sha(job/'miss/generation.log')==sha(job/'hit/generation.log')
result=dict(status=0,entry='empty_kprobe',native=str(native),native_sha256=sha(native),
 linker_sha256=sha(linker),loader_sha256=sha(loader),bundle=str(bundle),cache_key=records[0]['key'],
 cache_states=[r['cache'] for r in records],object_hashes=pairs,artifact_json_equal_after_path_relocation=True,
 generation_logs_equal=True,scope='Actual packaged producer, AArch64 user-mode tools and host BPF compiler with ARM sysroot; no guest or BPF verifier load; offline cache is separate from Spark cache.')
(job/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
