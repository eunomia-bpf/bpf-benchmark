"""Independently collect completed loader/tool products, without executing them."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib, json, subprocess, tarfile
ROOT=Path('/workspaces/repository');HERE=Path(__file__).resolve().parent
RAW=Path('/workspaces/kprog-raw/perf/post-verdict-20261130/one-generation-path-20261130')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
d=json.loads((RAW/'build-controller.json').read_text());assert d['pid']==190208 and d['status']==0
assert not Path('/proc/190208').exists() and (RAW/'build-exit-code').read_text().strip()=='0'
assert d['source_sha256']==d['source_sha256_after']
root_loader=ROOT/'.cache/qemu-arm64-root/usr/local/lib/bpfrejit/libnative_loader.so'
assert sha(root_loader)==d['accepted_arm_root_loader_before']==d['accepted_arm_root_loader_after']
assert sha(Path(d['log']['path']))==d['log']['sha256']
products={}
for arch,machine in [('x86',62),('arm64',183)]:
 product=d['products'][arch];stage=ROOT/'vendor/build/native-bpf'/arch/'stage/kprog-service'
 names=json.loads((stage/'files.json').read_text());assert set(names)==set(product['service_files'])
 for name,digest in product['service_files'].items():assert sha(stage/name)==digest,name
 for key in ['tool','loader']:
  p=Path(product[key]['path']);assert p.stat().st_size==product[key]['bytes'] and sha(p)==product[key]['sha256']
  with p.open('rb') as f:header=f.read(20)
  assert header[:4]==b'\x7fELF' and int.from_bytes(header[18:20],'little')==machine
 dynamic=subprocess.check_output(['readelf','-d',product['tool']['path']],text=True)
 products[arch]=dict(tool=product['tool'],loader=product['loader'],service_files_verified=len(names),manifest_sha256=sha(stage/'files.json'),tool_dynamic_section=dynamic)
archive=HERE/'one-generation-build-evidence.tar.gz'
paths=[RAW/n for n in ['build-controller.json','build-exit-code','build-launch.json','source-before.json','cmake-x86.log','cmake-arm64.log','cmake-x86-first-failure.log','cmake-arm64-first-failure.log']]+[Path(d['log']['path']),Path(__file__)]
expected={str(p).lstrip('/'):sha(p) for p in paths}
with tarfile.open(archive,'w:gz') as t:
 for p in paths:t.add(p,arcname=str(p).lstrip('/'))
with tarfile.open(archive) as t:
 actual={m.name:hashlib.sha256(t.extractfile(m).read()).hexdigest() for m in t if m.isfile()}
assert actual==expected
receipt=dict(collected_at=datetime.now(timezone.utc).isoformat(),controller=d,products=products,all_product_and_bundle_hashes_verified=True,archive=dict(path=str(archive.relative_to(ROOT)),bytes=archive.stat().st_size,sha256=sha(archive),members=len(actual),readback_equal=True),scope='Actual completed offline component build. Tool/library ELF machines and all manifested service files verified; accepted ARM root unchanged. No B generation/replay, BPF load, native execution, guest, new root/image or Spark acceptance.')
(HERE/'one-generation-build-collected.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(dict(status=d['status'],finished=d['finished'],products=products,archive=receipt['archive'])))
