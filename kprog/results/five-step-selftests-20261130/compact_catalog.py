"""Preserve full producer diagnostics and give the runner a compact catalog."""
import gzip
import json
from pathlib import Path
import shutil
import sys
source = Path(sys.argv[1])
raw = Path(sys.argv[2])
output = Path(sys.argv[3])
raw.mkdir(parents=True, exist_ok=False)
data = json.loads(source.read_text())
for index, row in enumerate(data['programs']):
    for field in ('compile_error', 'bpf_error'):
        message = row.pop(field, '')
        if message:
            log = raw / f'{index}-{row["program"]}-{field}.stderr.gz'
            with gzip.open(log, 'wt', compresslevel=1) as stream:
                stream.write(message)
            row[field + '_log'] = str(log)
output.write_text(json.dumps(data, indent=1) + '\n')
print(json.dumps(dict(rows=len(data['programs']), catalog_bytes=output.stat().st_size,
    scope='Only diagnostic storage changes; enumeration, native entries and submission fields stay identical.')))
