"""Collect completed packet diagnostics without rerunning or publishing a generator."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, io, json, shutil, tarfile
ROOT=Path('/workspaces/repository')
HERE=ROOT/'kprog/results/arm64-offstack-20261130'
RAW=Path('/workspaces/kprog-raw/perf/arm64-offstack-20261130/check4-entry-headlen-20261130')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
controller=json.loads((RAW/'guest-controller.json').read_text())
result=json.loads((RAW/'result.json').read_text())
assert controller['pid']==156766 and controller['status']==0
assert controller['inputs_unchanged'] and (RAW/'guest-exit-code').read_text().strip()=='0'
assert all(sha(Path(p))==digest for p,digest in controller['input_sha256'].items())
assert result['generator_sha256']==sha(ROOT/'kprog/arm64/micro-prog/generate_micro_sim_proofs.py')
assert all(result['matcher_checks'].values())
assert [r['load_return'] for r in result['results']]==[1,0]
assert [r['compile_returncode'] for r in result['results']]==[0,0]
a=RAW/'entry-headlen-replay.tar.gz'
assert sha(a)==result['archive']['sha256'] and a.stat().st_size==result['archive']['bytes']
with tarfile.open(a) as t:
    members={m.name:t.extractfile(m).read() for m in t if m.isfile()}
for row in result['results']:
    for suffix,key in [('c','source_sha256'),('o','object_sha256')]:
        assert hashlib.sha256(members[row['mode']+'/trusted_arm64.bpf.'+suffix]).hexdigest()==row[key]
for name,data in members.items():
    if name.startswith('workspaces/'):
        path=Path('/'+name)
        assert path.is_file() and path.read_bytes()==data,name
attempts=[]
for name in ['attempt1-collected.json','attempt2-collected.json']:
    r=json.loads((RAW/name).read_text());p=Path(r['archive']['path'])
    assert sha(p)==r['archive']['sha256'] and p.stat().st_size==r['archive']['bytes']
    with tarfile.open(p) as t:
        files=[m for m in t if m.isfile()]
        assert len(files)==r['archive']['members']
        for m in files:assert len(t.extractfile(m).read())==m.size
    attempts.append(r)
paths=[RAW/n for n in ['guest-controller.json','guest-exit-code','guest.log','guest-outer.log','guest-launch.json','result.json','attempt1-collected.json','attempt2-collected.json','candidate-provenance-review.json','entry-headlen-replay.tar.gz','attempt1-entry-name-mismatch.tar.gz','attempt2-pointer-range-reload.tar.gz']]
paths += [HERE/n for n in ['Makefile','check_entry_skb_guard.py','run_entry_skb_guard.py','verify_generated_slice.cpp','collect_entry_skb_guard.py']]
archive=HERE/'entry-headlen-collected-evidence.tar.gz'
expected={str(p).lstrip('/'):dict(bytes=p.stat().st_size,sha256=sha(p)) for p in paths}
with tarfile.open(archive,'w:gz') as t:
    for p in paths:t.add(p,arcname=str(p).lstrip('/'))
with tarfile.open(archive) as t:
    actual={m.name:dict(bytes=m.size,sha256=hashlib.sha256(t.extractfile(m).read()).hexdigest()) for m in t if m.isfile()}
assert actual==expected
report=dict(collected_at=datetime.now(timezone.utc).isoformat(),controller=controller,result=result,prior_attempts=attempts,
    archive=dict(path=str(archive.relative_to(ROOT)),bytes=archive.stat().st_size,sha256=sha(archive),members=len(actual),readback_equal=True),
    current_generator_is_uncommitted_candidate=True,production_publication=False,arm_payload_refreshed=False,
    scope='Recorded ARM native packet diagnostic slice through production verify_generated_b on the canonical x86 kernel. No attach or native execution. No complete source239 replay, Spark acceptance, 39-program acceptance, safety or performance claim.',
    next='Obtain original source239/post-zz3hVR inputs, complete full-input replay and semantic review before production generator publication and new ARM root acceptance.')
(HERE/'entry-headlen-collected.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(dict(pid=controller['pid'],status=controller['status'],matcher_checks=len(result['matcher_checks']),archive=report['archive'],production_publication=False)))
