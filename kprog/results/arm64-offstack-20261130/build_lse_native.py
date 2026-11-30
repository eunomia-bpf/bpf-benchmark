"""Rebuild all six ARM native producers through the existing recipe for Spark."""
from datetime import datetime, timezone
from pathlib import Path
from collections import Counter
import csv,fcntl,hashlib,json,os,re,subprocess,sys,tarfile,traceback
from elftools.elf.elffile import ELFFile
ROOT=Path('/workspaces/repository');RAW=Path(sys.argv[1])
STAGE=ROOT/'vendor/build/native-bpf/arm64/stage'
SCRATCH=Path('/var/tmp/kprog-tmp/perf')/RAW.name;SCRATCH.mkdir(parents=True,exist_ok=False)
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def stage_hashes():
 return {str(p.relative_to(STAGE)):sha(p) for p in STAGE.rglob('*') if p.is_file() and 'kprog-service' not in p.relative_to(STAGE).parts}
def save():(RAW/'result.json').write_text(json.dumps(record,indent=2)+'\n')
def run(command):
 result=subprocess.run([str(v) for v in command],stdout=subprocess.PIPE,stderr=subprocess.PIPE,stdin=subprocess.DEVNULL)
 if result.returncode:raise RuntimeError(dict(command=list(map(str,command)),status=result.returncode,stderr=result.stderr.decode(errors='replace')))
 return result.stdout
record=dict(pid=os.getpid(),started=datetime.now(timezone.utc).isoformat(),status=None,phase='image-arm64-lock',
 order='COORDINATOR2026-11-30T21:17Z',scope='All-six-app ARM native build and offline code inspection; canonical kernel/root/image/export retained. Existing native recipe with already accepted kernel prerequisite; no x86 producer/runtime, guest, workload, B load or timing.')
save()
try:
 with open('/workspaces/.agent-state/kprog-lanes/locks/image-arm64','a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX)
  launch=json.loads((RAW/'launch.json').read_text())
  inputs=launch['source_sha256_before']
  assert all(sha(ROOT/n)==h for n,h in inputs.items())
  assert sha(ROOT/'vendor/bpf/Makefile')==hashlib.sha256(run(['git','show','f94376e8ed:vendor/bpf/Makefile'])).hexdigest()
  record['source_before']=inputs
  frozen=json.loads(Path('/workspaces/kprog-raw/perf/remove-verification-layer-20261130/frozen-before.json').read_text())
  assert all(sha(ROOT/n)==h for n,h in frozen.items())
  before=stage_hashes();assert len(before)==119
  record['native_before']=before
  keep=[ROOT/'.cache/qemu-arm64-root/usr/local/lib/bpfrejit/libnative_loader.so',
        ROOT/'.cache/qemu-arm64-root/artifacts/user/native-bpf/arm64/kprog-service/kprog/arm64/micro-prog/generate_micro_sim_proofs.py',
        Path('/workspaces/.agent-state/kprog-ck/build-arm64/arch/arm64/boot/Image'),
        Path('/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux'),
        ROOT/'kprog/results/arm64-offstack-20261130/post-loader-refresh-payloads.json',
        ROOT/'.cache/container-images/arm64-runner-runtime.image.tar']
  keep_hashes={str(p):sha(p) for p in keep};record['canonical_before']=keep_hashes
  image_before=run(['docker','image','inspect','--format','{{.Id}}','bpf-benchmark/runner-runtime:arm64']).decode().strip()
  assert image_before=='sha256:53888c44fa736c3e1562489cbfd847c68062ddcce6fa31f8ce3f1157a6141ab0'
  record['canonical_image_before']=image_before
  archive=RAW/'native-before.tar.gz'
  with tarfile.open(archive,'w:gz') as t:
   for n in before:t.add(STAGE/n,arcname=n)
  with tarfile.open(archive) as t:assert {m.name:hashlib.sha256(t.extractfile(m).read()).hexdigest() for m in t if m.isfile()}==before
  record['native_before_archive']=dict(path=str(archive),bytes=archive.stat().st_size,sha256=sha(archive),members=len(before),readback_equal=True)
  with (ROOT/'kprog/results/arm64-perf-analysis-20261130/lse-hot-functions.tsv').open() as f:hot=list(csv.DictReader(f,delimiter='\t'))
  hot += [dict(app='cilium',object='bpf_lxc.native.o',function=n) for n in ['__ct_lookup','__policy_account']]
  def inspect(label):
   rows=[]
   for r in hot:
    obj=STAGE/r['app']/r['object'];function=r['function']
    name=r['app']+'-'+r['object']+'-'+function
    dis=run(['aarch64-linux-gnu-objdump','-dr','--disassemble='+function,obj])
    destination=RAW/(label+'-'+name+'.disassembly');destination.write_bytes(dis)
    mnemonics=re.findall(rb'^\s*[0-9a-f]+:\s+[0-9a-f]{8}\s+\t([a-z0-9.]+)',dis,re.M)
    atomic=Counter(m.decode() for m in mnemonics if m.startswith((b'ldadd',b'stadd',b'ldset',b'stset',b'ldclr',b'stclr',b'ldxr',b'ldaxr',b'stxr',b'stlxr',b'cas',b'swp',b'ldeor',b'steor')))
    with obj.open('rb') as f:
     elf=ELFFile(f);assert elf['e_machine']=='EM_AARCH64'
     section=elf.get_section_by_name('.llvmbc');bitcode=section.data() if section else None
    features=[]
    if bitcode is not None:
     bc=SCRATCH/(label+'-'+r['app']+'-'+r['object']+'.bc');bc.write_bytes(bitcode)
     ir=SCRATCH/(label+'-'+r['app']+'-'+r['object']+'.ll')
     run(['llvm-dis-18',bc,'-o',ir])
     with ir.open() as f:features=sorted({line.strip() for line in f if line.startswith('attributes #') and '"target-features"' in line})
    rows.append(dict(app=r['app'],object=r['object'],function=function,object_sha256=sha(obj),instruction_count=len(mnemonics),atomic_mnemonics=dict(atomic),disassembly_sha256=sha(destination),bitcode_sha256=hashlib.sha256(bitcode).hexdigest() if bitcode else None,target_attributes=features))
   (RAW/(label+'-hot.json')).write_text(json.dumps(rows,indent=2)+'\n')
   return rows
  record['phase']='before-hot-inspection';save();record['hot_before']=inspect('before')
  # "native" supplies the existing canonical vmlinux and release to all apps.
  # Its kernel prerequisite is already accepted; leave that immutable product in place.
  command=['make','-f','kprog/perf/one-image-arm64/Makefile','native','-o','kernel']
  record.update(phase='native-build',command=command);save()
  with (RAW/'build.log').open('w') as f:record['build_status']=subprocess.run(command,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT).returncode
  assert record['build_status']==0,'ARM native producer recipe failed'
  record['phase']='after-hot-inspection';save();record['hot_after']=inspect('after')
  record['phase']='headlen-admission';save()
  checked=run(['python3',ROOT/'kprog/results/arm64-offstack-20261130/check_entry_skb_guard.py','--matcher-only'])
  (RAW/'headlen-check.stdout').write_bytes(checked)
  review=ROOT/'kprog/results/arm64-offstack-20261130/entry-headlen-source-review.json'
  (RAW/'headlen-check.json').write_bytes(review.read_bytes())
  review_data=json.loads(review.read_text())
  record['headlen_check']=dict(checks=len(review_data['matcher_checks']),report_sha256=sha(review),
   actual_new_native_matches=[r for r in review_data['corpus'] if r['matched'] is not None])
  assert any(r['object']=='bpf_lxc.native.o' and r['symbol']=='tail_handle_arp' for r in record['headlen_check']['actual_new_native_matches'])
  after=stage_hashes();record['native_after']=after
  assert {n.split('/')[0] for n in after if n.endswith('manifest.json')}=={'bcc','cilium','katran','otelcol-ebpf-profiler','tetragon','tracee'}
  record['manifests']={n:json.loads((STAGE/n).read_text()) for n in after if n.endswith('manifest.json')}
  for n in after:
   if n.endswith('.native.o'):
    with (STAGE/n).open('rb') as f:assert ELFFile(f)['e_machine']=='EM_AARCH64',n
  record['source_after']={n:sha(ROOT/n) for n in inputs};assert record['source_after']==inputs
  record['canonical_after']={str(p):sha(p) for p in keep};assert record['canonical_after']==keep_hashes
  assert run(['docker','image','inspect','--format','{{.Id}}','bpf-benchmark/runner-runtime:arm64']).decode().strip()==image_before
  assert all(sha(ROOT/n)==h for n,h in frozen.items())
  record.update(status=0,frozen_files_equal=len(frozen),phase='native-built-offline-inspected',changed_native_files=sum(before.get(n)!=h for n,h in after.items()),canonical_artifacts_unchanged=True)
except Exception:
 record.update(status=1,error=traceback.format_exc())
record['finished']=datetime.now(timezone.utc).isoformat();save();(RAW/'exit-code').write_text(str(record['status'])+'\n')
raise SystemExit(record['status'])
