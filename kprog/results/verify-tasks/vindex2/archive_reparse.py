#!/usr/bin/env python3
"""Backfill from exact archived load inputs; no programs are loaded."""
import collections
import concurrent.futures as cf
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import tarfile
import time

D = Path('/workspaces/kprog-raw/vindex2')
OLD = Path('/workspaces/kprog-raw/vindex')
spec = importlib.util.spec_from_file_location('vindex', '/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py')
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)
S = json.loads((OLD / 'scout.json').read_text())
I = json.loads((OLD / 'inventory.json').read_text())
stored = OLD / 'objects'
stored.mkdir(exist_ok=True)


def normal(path):
    return path.removeprefix('/workspaces/').removeprefix('./')


def parse_archive(item):
    path, size = item
    archive = Path(path)
    ah = hashlib.sha256(archive.read_bytes()).hexdigest()
    contents = {}
    bs = {}
    binaries = set()
    errors = []
    records = []
    try:
        with tarfile.open(archive, 'r|gz') as tar:
            for member in tar:
                name = normal(member.name)
                if not member.isfile():
                    continue
                if name.endswith('/verify-b'):
                    binaries.add(hashlib.sha256(tar.extractfile(member).read()).hexdigest())
                elif name.endswith(('.bpf.o', '.sim.o')) and '-post-' in name:
                    data = tar.extractfile(member).read()
                    h = hashlib.sha256(data).hexdigest()
                    original = Path('/workspaces') / name
                    if original.is_file() and hashlib.sha256(original.read_bytes()).hexdigest() == h:
                        obj = original
                    elif Path(str(original) + '.zst').exists() and hashlib.sha256(subprocess.check_output(
                            ['zstd', '-dcq', str(original) + '.zst'], stdin=subprocess.DEVNULL)).hexdigest() == h:
                        obj = original
                    else:
                        obj = stored / (h + '.o')
                        if not Path(str(obj) + '.zst').exists():
                            # Distinct archives can carry the same B. Atomic install of identical bytes.
                            compressed = subprocess.run(['zstd', '-q', '-c'], input=data,
                                                        capture_output=True, check=True).stdout
                            temp = stored / (h + '.' + ah + '.tmp')
                            temp.write_bytes(compressed)
                            temp.replace(str(obj) + '.zst')
                    key = name.split('/')[-2]
                    bs.setdefault(key, []).append(dict(name=name, object=str(obj), B_raw_sha=h))
                elif (name.endswith('.tsv') or name.endswith('/metadata.json') or
                      name.endswith('/artifacts.json') or ('inner' in name and name.endswith('.json'))):
                    if member.size < 2000000:
                        contents[name] = tar.extractfile(member).read()
        if len(binaries) != 1:
            return dict(archive=path, archive_sha=ah, records=[], errors=['verify-b binary missing or ambiguous'])
        binary = next(iter(binaries))
        rows = {}
        for name, data in contents.items():
            if not name.endswith('.tsv'):
                continue
            for line in data.decode().splitlines():
                row = line.split('\t')
                if len(row) >= 9 and row[2].startswith('post-') and row[5].endswith('metadata.json'):
                    rows[row[0] + '-' + row[2]] = row
        for key, choices in bs.items():
            try:
                if len(choices) != 1 or key not in rows:
                    raise ValueError('B selection or request row missing/ambiguous')
                b = choices[0]
                row = rows[key]
                mdname = normal(row[5])
                md = json.loads(contents[mdname]) if mdname in contents else json.loads(Path(row[5]).read_text())
                artname = str(Path(b['name']).with_name('artifacts.json'))
                if artname in contents:
                    art = json.loads(contents[artname])
                else:
                    # The same complete B bytes identify the selected program in another archive.
                    programs = PROGRAMS.get(b['B_raw_sha'], [])
                    if len(programs) != 1:
                        raise ValueError('byte-identical archived program selection missing/ambiguous')
                    art = dict(simulator_program=programs[0])
                inner = [json.loads(data) for n, data in contents.items()
                         if 'inner' in n and n.endswith('/' + key + '.json')]
                needs_inner = any(m['map_type'] in (12, 13) for m in md['maps'])
                if needs_inner and len(inner) != 1:
                    raise ValueError('archived inner-map shape missing/ambiguous')
                context = dict(request=key, app=row[1], prog_type=md['prog_type'], maps=md['maps'],
                               globals=md.get('globals', {}), inner_shapes=inner[0] if needs_inner else {},
                               expected_attach_type=int(row[7] or 0), attach_btf_id=int(row[8] or 0),
                               simulator_program=art['simulator_program'], verify_b_sha256=binary)
                records.append(dict(b, context=context, key=key))
            except (KeyError, ValueError, OSError) as e:
                errors.append(key + ': ' + str(e))
    except (tarfile.TarError, OSError, ValueError) as e:
        errors.append(str(e))
    return dict(archive=path, archive_sha=ah, records=records, errors=errors)


PROGRAMS=json.loads((D/'archived-program-selections.json').read_text())
A=json.loads((OLD/'archive-records.json').read_text())
targets=[a for a in A if a['errors'] and a['errors'] != ['verify-b binary missing or ambiguous']]
recovered={}
with cf.ThreadPoolExecutor(4) as pool:
    for result in pool.map(parse_archive,[(a['archive'],Path(a['archive']).stat().st_size) for a in targets]):
        recovered[result['archive']]=result
combined=[recovered.get(a['archive'],a) for a in A]
(D/'archive-records-expanded.json').write_text(json.dumps(combined)+chr(10))
print('reparsed',len(targets),'old records',sum(len(a['records']) for a in A),'new records',sum(len(a['records']) for a in combined),flush=True)
