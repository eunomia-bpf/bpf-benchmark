"""Archive the closed six-app check directly into bounded parts; verify before cleanup."""
from pathlib import Path
import datetime, json, os, resource, subprocess, sys, tarfile, threading

ROOT = Path('/workspaces/repository')
OUT = Path(__file__).resolve().parent
arguments = sys.argv[1:]
CHAIN = 'x86-check'
if arguments[:1] == ['--chain']:
    assert len(arguments) >= 2
    CHAIN = arguments[1]
    arguments = arguments[2:]
MANIFEST = OUT / (CHAIN + '-archive.json')
os.sched_setaffinity(0, {16, 18})
resource.setrlimit(resource.RLIMIT_AS, (48 * 1024**3, 48 * 1024**3))
now = lambda: datetime.datetime.now(datetime.timezone.utc).isoformat()

def compare_streams(packed, original, label):
    while chunk := packed.read(1024 * 1024):
        assert original.read(len(chunk)) == chunk, label
    assert original.read(1) == b'', label

def verify(record):
    parts = [OUT / x['name'] for x in record['parts']]
    for p, x in zip(parts, record['parts']):
        assert p.stat().st_size == x['bytes'], p
    cat = subprocess.Popen(['cat', *map(str, parts)], stdout=subprocess.PIPE)
    decoder = subprocess.Popen(['zstd', '-dc'], stdin=cat.stdout, stdout=subprocess.PIPE)
    cat.stdout.close()
    rows = {x['name']: x for x in record['members']}
    seen = set()
    with tarfile.open(fileobj=decoder.stdout, mode='r|') as archive:
        for item in archive:
            row = rows[item.name]
            assert item.name not in seen
            original = ROOT / item.name
            if row['kind'] == 'symlink':
                assert item.issym() and item.linkname == row['target'] and original.is_symlink() and os.readlink(original) == row['target'], item.name
            else:
                assert item.isfile() and item.size == row['bytes'] and not original.is_symlink(), item.name
                assert original.stat().st_size == row['bytes'], item.name
                with archive.extractfile(item) as data, original.open('rb') as source:
                    compare_streams(data, source, item.name)
            seen.add(item.name)
    decoder.stdout.close()
    assert decoder.wait() == 0 and cat.wait() == 0 and seen == set(rows)

if arguments:
    assert len(arguments) == 2 and arguments[0] == '--cleanup'
    commit = arguments[1]
    record = json.loads(MANIFEST.read_text())
    for p in [MANIFEST, *[OUT / x['name'] for x in record['parts']]]:
        process = subprocess.Popen(['git', 'cat-file', 'blob', commit + ':' + str(p.relative_to(ROOT))], cwd=ROOT, stdout=subprocess.PIPE)
        with p.open('rb') as original:
            compare_streams(process.stdout, original, str(p))
        process.stdout.close()
        assert process.wait() == 0, p
    verify(record)
    removed = []
    for row in record['members']:
        p = ROOT / row['name']
        removed.append(dict(path=row['name'], bytes=row['bytes'], kind=row['kind'], allocated_bytes=p.lstat().st_blocks * 512))
    for row in removed:
        (ROOT / row['path']).unlink()
    receipt = dict(utc=now(), archive_commit=commit, every_archive_member_and_original_verified=True, deleted_count=len(removed), logical_bytes=sum(x['bytes'] for x in removed), allocated_file_bytes=sum(x['allocated_bytes'] for x in removed), members=removed)
    (OUT / (CHAIN + '-cleanup.json')).write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({k: v for k, v in receipt.items() if k != 'members'}), flush=True)
    raise SystemExit

assert not MANIFEST.exists() and not list(OUT.glob(CHAIN + '-records.tar.zst.part-*'))
controller = json.loads((OUT / (CHAIN + '-controller.json')).read_text())
assert controller['status'] in ('complete', 'failed'), controller['status']
pid = controller['pid']
status = Path('/proc') / str(pid) / 'stat'
assert not status.exists() or status.read_text().split(') ', 1)[1].startswith('Z '), 'Check writer is still active'
paths = [OUT / (CHAIN + '-controller.json'), OUT / (CHAIN + '-job.log'), *list((OUT / CHAIN).rglob('*'))]
run_names = {case['run'] for case in controller['checks'] if case['run']}
run_names.update(observer['run'] for observer in controller['observers'])
for name in run_names:
    run = Path(name)
    assert run.is_relative_to(ROOT / 'corpus/results'), run
    paths.extend(run.rglob('*'))
paths = sorted(set(p for p in paths if p.is_file() or p.is_symlink()))
assert all(p.is_relative_to(ROOT) for p in paths)
record = dict(utc=now(), chain=CHAIN, controller_pid=pid, image=controller['image'], parts=[], members=[])
for p in paths:
    if p.is_symlink():
        target = os.readlink(p)
        row = dict(name=str(p.relative_to(ROOT)), kind='symlink', target=target, bytes=len(os.fsencode(target)))
    else:
        row = dict(name=str(p.relative_to(ROOT)), kind='file', bytes=p.stat().st_size)
    record['members'].append(row)
encoder = subprocess.Popen(['zstd', '-q', '-T2', '-c'], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
errors = []
def produce():
    try:
        with tarfile.open(fileobj=encoder.stdin, mode='w|') as archive:
            for p in paths:
                archive.add(p, arcname=str(p.relative_to(ROOT)), recursive=False)
    except BaseException as error:
        errors.append(error)
    finally:
        encoder.stdin.close()
writer = threading.Thread(target=produce)
writer.start()
index = 0
while True:
    first = encoder.stdout.read(1024 * 1024)
    if not first:
        break
    part = OUT / (CHAIN + '-records.tar.zst.part-%03d' % index)
    with part.open('xb') as stream:
        stream.write(first)
        remaining = 45 * 1024 * 1024 - len(first)
        while remaining:
            block = encoder.stdout.read(min(1024 * 1024, remaining))
            if not block:
                break
            stream.write(block)
            remaining -= len(block)
    record['parts'].append(dict(name=part.name, bytes=part.stat().st_size))
    index += 1
encoder.stdout.close()
writer.join()
assert encoder.wait() == 0 and not errors, errors
verify(record)
record.update(every_archive_member_and_original_verified=True, raw_bytes=sum(x['bytes'] for x in record['members']))
MANIFEST.write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps(dict(parts=len(record['parts']), members=len(record['members']), raw_bytes=record['raw_bytes'], compressed_bytes=sum(x['bytes'] for x in record['parts']))), flush=True)
