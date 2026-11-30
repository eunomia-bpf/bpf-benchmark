"""Collect the completed ordinary ARM-only loader/service build without execution."""
from datetime import datetime, timezone
from pathlib import Path
import fcntl, hashlib, json, subprocess, tarfile
ROOT=Path('/workspaces/repository');HERE=ROOT/'kprog/results/arm64-offstack-20261130'
RAW=Path('/workspaces/kprog-raw/perf/arm64-offstack-20261130/entry-headlen-arm-component-20261130T210841Z')
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
launch=json.loads((RAW/'launch.json').read_text())
assert launch['pid']==207770 and not Path('/proc/207770').exists()
assert (RAW/'exit-code').read_text().strip()=='0'
assert "files 297" in (RAW/'build.log').read_text()
with open('/workspaces/.agent-state/kprog-lanes/locks/image-arm64','a') as lock:
 fcntl.flock(lock,fcntl.LOCK_SH)
 inputs={n:sha(ROOT/n) for n in launch['source_sha256_before']}
 assert inputs==launch['source_sha256_before']
 stage=ROOT/'vendor/build/native-bpf/arm64/stage'
 bundle=stage/'kprog-service';names=json.loads((bundle/'files.json').read_text())
 assert len(names)==len(set(names))==297
 products={}
 for key,name in [('loader','libnative_loader.so'),('tool','packet-bounds')]:
  p=ROOT/'runner/build-arm64-llvmbpf/native_loader'/name
  with p.open('rb') as f:h=f.read(20)
  assert h[:4]==b'\x7fELF' and int.from_bytes(h[18:20],'little')==183
  products[key]=dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p),elf_machine='EM_AARCH64')
 assert sha(bundle/'packet-bounds')==products['tool']['sha256']
 resource_hashes={n:sha(bundle/n) for n in names}
 assert resource_hashes['kprog/arm64/micro-prog/generate_micro_sim_proofs.py']==inputs['kprog/arm64/micro-prog/generate_micro_sim_proofs.py']
 qroot=ROOT/'.cache/qemu-arm64-root'
 assert sha(qroot/'usr/local/lib/bpfrejit/libnative_loader.so')==launch['accepted_root_before']['loader_sha256']
 assert sha(qroot/'artifacts/user/native-bpf/arm64/kprog-service/kprog/arm64/micro-prog/generate_micro_sim_proofs.py')==launch['accepted_root_before']['generator_sha256']
 prior=Path('/workspaces/kprog-raw/perf/arm64-offstack-20261130/one-generation-root-20261130T203318Z/result.json')
 p_hashes={str(p.relative_to(stage)):sha(p) for p in stage.rglob('*') if p.is_file() and 'kprog-service' not in p.relative_to(stage).parts}
 assert p_hashes==json.loads(prior.read_text())['native_p_hashes'] and len(p_hashes)==119
 frozen=json.loads(Path('/workspaces/kprog-raw/perf/remove-verification-layer-20261130/frozen-before.json').read_text())
 assert all(sha(ROOT/n)==h for n,h in frozen.items())
 revision=launch['source_commit'];pinned={};wip={}
 for row in subprocess.check_output(['git','ls-tree','-r','-z',revision,'--',*names]).split(b'\0'):
  if not row:continue
  info,name=row.split(b'\t',1)
  if info.split()[1]!=b'blob':continue
  name=name.decode();digest=hashlib.sha256(subprocess.check_output(['git','show',revision+':'+name])).hexdigest()
  pinned[name]=digest
  if resource_hashes[name]!=digest:wip[name]=dict(stage=resource_hashes[name],accepted_source=digest)
 assert len(pinned)==202 and set(wip)=={'kprog/arm64/arm64_sim_direct.h'}
 report=dict(at=datetime.now(timezone.utc).isoformat(),launch=launch,actual_status=0,finished=(RAW/'finished-at').read_text().strip(),
  products=products,manifest_sha256=sha(bundle/'files.json'),resource_files=resource_hashes,tracked_source_files=pinned,component_stage_wip=wip,
  source_after_equal=True,native_p_stage_files_equal=119,frozen_files_equal=len(frozen),canonical_root_loader_and_generator_unchanged=True,
  scope='Actual ARM component packaging accepted. Source5e6c72 guard present in derived ARM service stage; FORMAL direct-header WIP present there and must be excluded by committed-source pinning on root delivery. Canonical094 guest root/image/export unchanged. No P build, x86 build/check, B load, guest, timing or new Spark acceptance.')
 archive=HERE/'entry-headlen-arm-component-evidence.tar.gz'
 paths=[RAW/n for n in ['launch.json','build.log','exit-code','started-at','finished-at']]+[Path(__file__)]+[ROOT/n for n in inputs]
 expected={str(p).lstrip('/'):sha(p) for p in paths}
 with tarfile.open(archive,'w:gz') as t:
  for p in paths:t.add(p,arcname=str(p).lstrip('/'))
 with tarfile.open(archive) as t:assert {m.name:hashlib.sha256(t.extractfile(m).read()).hexdigest() for m in t if m.isfile()}==expected
 report['archive']=dict(path=str(archive.relative_to(ROOT)),bytes=archive.stat().st_size,sha256=sha(archive),members=len(expected),readback_equal=True)
 (HERE/'entry-headlen-arm-component-collected.json').write_text(json.dumps(report,indent=2)+'\n')
 (RAW/'collected.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps({k:report[k] for k in ['actual_status','finished','products','archive','native_p_stage_files_equal','frozen_files_equal']}))
