"""Collect the interrupted x86 verification queue without executing its programs."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import tarfile

HERE = Path(__file__).resolve().parent
RAW = Path('/workspaces/kprog-raw/perf/verification-queue-20261130')
OUT = HERE / 'fault-evidence'
OUT.mkdir(exist_ok=True)
SCRATCH = Path('/var/tmp/kprog-tmp/perf/verification-queue-20261130')
SCRATCH.mkdir(parents=True, exist_ok=True)

def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()

def preserve(source, destination):
    shutil.copy2(source, destination)
    a, b = digest(source), digest(destination)
    if a != b:
        raise RuntimeError('Evidence copy differs: ' + str(source))
    return dict(source=str(source), copy=str(destination.relative_to(HERE)),
                bytes=source.stat().st_size, sha256=a)

copies = []
for name in ['tetragon.log', 'tracee.log', 'run-codes.tsv']:
    copies.append(preserve(RAW / name, OUT / name))
requests = RAW / 'tetragon/state/session-ihjxr2c9/requests'
copies.append(preserve(requests / 'requests.jsonl', OUT / 'requests.jsonl'))
records = [json.loads(line) for line in (requests / 'requests.jsonl').read_text().splitlines()]
rows = []
for record in records:
    archive = Path(record['artifact_archive'])
    copies.append(preserve(archive, OUT / archive.name))
    with tarfile.open(archive) as source:
        def read(name):
            return source.extractfile('request/' + name).read()
        plan_name = next(n for n in source.getnames() if n.endswith('.link-plan.json'))
        plan = json.load(source.extractfile(plan_name))
        patches_name = next(n for n in source.getnames() if n.endswith('.map-patches.tsv'))
        patches = source.extractfile(patches_name).read().decode().splitlines()
        helper_zeros = [h for h in plan['helpers'] if h['addr'] == 0]
        target_zeros = [h for h in plan['lookup_sites'] + plan['lookup_maps'] if h['target_addr'] == 0]
        percpu_zeros = [h for h in plan['lookup_maps'] if h['kind'].startswith('percpu_') and h['percpu_base_addr'] == 0]
        op_zeros = [h for h in plan['map_ops'] if h['update'] == 0 or h['remove'] == 0]
        blob_name = next(n for n in source.getnames() if n.endswith('.blob.bin'))
        blob = SCRATCH / (str(record['request_id']) + '.blob.bin')
        blob.write_bytes(source.extractfile(blob_name).read())
        disassembly = OUT / (str(record['request_id']) + '.disassembly.txt')
        with disassembly.open('w') as stream:
            subprocess.run(['objdump', '-D', '-b', 'binary', '-m', 'i386:x86-64', str(blob)],
                           stdout=stream, stderr=subprocess.STDOUT, check=True)
        rows.append(dict(request_id=record['request_id'], entry=read('kernel.entry').decode(),
            source_prog_id=record['source_prog_id'], native_prog_id=record['prog_id'],
            b_generated=record['b_generated'], b_stock_passed=record['b_stock_passed'],
            phase=record['phase'], execution_path=record['execution_path'],
            started=record['started'], finished=record['finished'],
            plan_member=plan_name, helper_count=len(plan['helpers']),
            zero_helpers=helper_zeros, zero_lookup_targets=target_zeros,
            zero_required_percpu_bases=percpu_zeros, zero_map_operations=op_zeros,
            neutral_map_placeholders=plan['maps'], map_patches=patches,
            lookup_maps=plan['lookup_maps'], helpers=plan['helpers'],
            disassembly=str(disassembly.relative_to(HERE))))
partial = []
for directory in requests.iterdir():
    if directory.is_dir():
        partial.append(dict(path=str(directory), entry=(directory / 'kernel.entry').read_text(),
            files=[dict(path=str(p.relative_to(directory)), bytes=p.stat().st_size)
                   for p in sorted(directory.rglob('*')) if p.is_file()]))
result = dict(source_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
    collected_at=subprocess.check_output(['date', '-u', '+%FT%TZ'], text=True).strip(),
    completed_requests=len(rows), stock_passed=sum(r['b_stock_passed'] for r in rows),
    native_installed=len(rows), requests=rows, incomplete_requests=partial, copies=copies,
    fault=dict(rip='0x0', stage='application post-start while request 6 generation was incomplete',
        faulting_program=None, verified_p_faulted=None,
        limits='Guest console stops before registers/call trace; no crashing-PC caller or installed-memory dump was retained. Map addresses in these cache plans are intentionally neutral and patched in memory. Zero required helper/lookup/percpu targets are checked separately. This does not identify a faulting program or exclude later relocation/lifetime defects.'))
(OUT / 'outcome.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({k:result[k] for k in ['collected_at','completed_requests','stock_passed','native_installed','incomplete_requests']}, indent=2))
