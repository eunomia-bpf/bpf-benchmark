"""Remove only the byte-equal catalog copy authorized by the coordinator."""
from pathlib import Path
import hashlib
import json
import subprocess

root = Path('/workspaces/kprog-raw/perf/five-step-selftests-20261130/oversized-preserved')
original = root / 'programs-build-original.json'
copy = root / 'programs-published-copy.json'

def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()

record = dict(original=str(original), duplicate=str(copy), original_sha256=sha(original),
              duplicate_sha256=sha(copy), bytes=copy.stat().st_size,
              authority='COORDINATOR 2026-11-30T04:18Z: compare sha256 and remove the copy, keeping the original')
if record['original_sha256'] != record['duplicate_sha256']:
    raise RuntimeError('Catalogs differ; both retained')
copy.unlink()
record['removed_at'] = subprocess.check_output(['date', '-u', '+%FT%TZ'], text=True).strip()
record['original_retained'] = original.is_file()
output = Path(__file__).resolve().parent / 'catalog-duplicate-removal.json'
output.write_text(json.dumps(record, indent=2) + '\n')
with Path('kprog/docs/cleanup-log.md').open('a') as log:
    log.write('\n- ' + record['removed_at'] + ' PERF: coordinator04:18Z authorized removal of the byte-equal '
              '`programs-published-copy.json` (' + str(record['bytes']) + ' bytes), original retained at `' +
              str(original) + '`. Both SHA256 ' + record['original_sha256'] +
              '; receipt five-step-selftests-20261130/catalog-duplicate-removal.json. No original raw data removed.\n')
print(json.dumps(record, indent=2))
