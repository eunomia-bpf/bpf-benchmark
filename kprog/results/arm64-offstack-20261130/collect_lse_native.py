"""Collect actual all-six ARM producer outputs and static LSE evidence."""
from datetime import datetime,timezone
from pathlib import Path
import csv,fcntl,hashlib,json,subprocess,tarfile
from elftools.elf.elffile import ELFFile
ROOT=Path('/workspaces/repository');HERE=ROOT/'kprog/results/arm64-offstack-20261130'
RAW=Path('/workspaces/kprog-raw/perf/arm64-offstack-20261130/lse-native-20261130T222058Z')
STAGE=ROOT/'vendor/build/native-bpf/arm64/stage'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
d=json.loads((RAW/'result.json').read_text());launch=json.loads((RAW/'launch.json').read_text())
assert d['pid']==launch['pid']==220117 and not Path('/proc/220117').exists()
assert d['status']==d['build_status']==0 and (RAW/'exit-code').read_text().strip()=='0'
assert d['source_before']==d['source_after']==launch['source_sha256_before']
assert hashlib.sha256(subprocess.check_output(['git','show',launch['worker_commit']+':kprog/results/arm64-offstack-20261130/build_lse_native.py'])).hexdigest()==launch['worker_sha256']
with open('/workspaces/.agent-state/kprog-lanes/locks/image-arm64','a') as lock:
 fcntl.flock(lock,fcntl.LOCK_SH)
 actual={str(p.relative_to(STAGE)):sha(p) for p in STAGE.rglob('*') if p.is_file() and 'kprog-service' not in p.relative_to(STAGE).parts}
 assert actual==d['native_after'] and len(actual)==119
 assert all(sha(ROOT/n)==h for n,h in d['source_after'].items())
 assert all(sha(Path(n))==h for n,h in d['canonical_after'].items()) and d['canonical_after']==d['canonical_before']
 assert subprocess.check_output(['docker','image','inspect','--format','{{.Id}}','bpf-benchmark/runner-runtime:arm64'],text=True).strip()==d['canonical_image_before']
 archive_before=d['native_before_archive'];assert sha(Path(archive_before['path']))==archive_before['sha256']
 with tarfile.open(archive_before['path']) as t:
  assert {m.name:hashlib.sha256(t.extractfile(m).read()).hexdigest() for m in t if m.isfile()}==d['native_before']
 elf_files=0;native_objects=0
 for n in actual:
  p=STAGE/n
  with p.open('rb') as f:
   if f.read(4)!=b'\x7fELF':continue
   f.seek(0);assert ELFFile(f)['e_machine']=='EM_AARCH64',n;elf_files+=1
  native_objects+=n.endswith('.native.o')
 assert native_objects==112 and elf_files==113
 assert set(d['manifests'])=={n for n in actual if n.endswith('/manifest.json')} and len(d['manifests'])==6
 for n,m in d['manifests'].items():assert json.loads((STAGE/n).read_text())==m,n
 hot=[]
 for old,new in zip(d['hot_before'],d['hot_after'],strict=True):
  assert (old['app'],old['object'],old['function'])==(new['app'],new['object'],new['function'])
  name=old['app']+'/'+old['object']
  assert d['native_before'][name]==old['object_sha256'] and actual[name]==new['object_sha256']
  for label,row in [('before',old),('after',new)]:
   p=RAW/(label+'-'+row['app']+'-'+row['object']+'-'+row['function']+'.disassembly')
   assert sha(p)==row['disassembly_sha256']
  features=[line.split('"target-features"="',1)[1].split('"',1)[0].split(',') for line in new['target_attributes']]
  assert features and all('+lse' in f and '+reserve-x26' in f and '-outline-atomics' in f for f in features)
  hot.append(dict(app=new['app'],object=new['object'],function=new['function'],before_instructions=old['instruction_count'],after_instructions=new['instruction_count'],before_atomics=json.dumps(old['atomic_mnemonics'],sort_keys=True),after_atomics=json.dumps(new['atomic_mnemonics'],sort_keys=True),after_lse_attributes=True,symbol_emitted=bool(new['instruction_count']),before_object_sha256=old['object_sha256'],after_object_sha256=new['object_sha256']))
 assert {r['app'] for r in hot}=={'bcc','cilium','katran','otelcol-ebpf-profiler','tracee','tetragon'}
 check=json.loads((RAW/'headlen-check.json').read_text());assert sha(RAW/'headlen-check.json')==d['headlen_check']['report_sha256']
 assert len(check['matcher_checks'])==39 and d['headlen_check']['actual_new_native_matches']
 assert all(actual['cilium/'+r['object']]==r['input_sha256'] for r in check['corpus'])
 table=HERE/'lse-native-hot-code.tsv'
 with table.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(hot[0]),delimiter='\t');w.writeheader();w.writerows(hot)
 paths=[RAW/n for n in ['launch.json','result.json','exit-code','worker.log','build.log','before-hot.json','after-hot.json','headlen-check.json','headlen-check.stdout']]
 paths+=list(RAW.glob('*.disassembly'))+[Path(__file__)]+[ROOT/n for n in d['source_after']]
 paths=list(dict.fromkeys(paths))
 evidence=HERE/'lse-native-evidence.tar.gz';expected={str(p).lstrip('/'):sha(p) for p in paths}
 with tarfile.open(evidence,'w:gz') as t:
  for p in paths:t.add(p,arcname=str(p).lstrip('/'))
 with tarfile.open(evidence) as t:assert {m.name:hashlib.sha256(t.extractfile(m).read()).hexdigest() for m in t if m.isfile()}==expected
 report=dict(at=datetime.now(timezone.utc).isoformat(),controller=d,actual_status=0,native_payload_files_verified=len(actual),native_elf_objects_verified=native_objects,all_elf_files_verified=elf_files,app_manifests_verified=6,hot_rows_verified=len(hot),hot_lse_abi_attributes_verified=True,canonical_artifacts_unchanged=True,
  before_native_archive=archive_before,table=dict(path=str(table.relative_to(ROOT)),sha256=sha(table)),archive=dict(path=str(evidence.relative_to(ROOT)),bytes=evidence.stat().st_size,sha256=sha(evidence),members=len(expected),readback_equal=True),
  scope='Actual completed six-app ARM producer outputs accepted offline. Hot LDADD/LDSET replacement and common +lse/reserve-x26/no-outline target attributes are static template/IR evidence, not installed runtime P, stock-verifier acceptance or speedup. Cilium helper names with zero disassembled instructions are recorded as missing standalone symbols; their atomic work is not assigned to those entries.')
 (HERE/'lse-native-collected.json').write_text(json.dumps(report,indent=2)+'\n')
 (RAW/'collected.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps({k:report[k] for k in ['actual_status','native_payload_files_verified','native_elf_objects_verified','all_elf_files_verified','app_manifests_verified','hot_rows_verified','archive']}))
