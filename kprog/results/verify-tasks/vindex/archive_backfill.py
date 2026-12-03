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

D = Path('/workspaces/kprog-raw/vindex')
spec = importlib.util.spec_from_file_location('vindex', '/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py')
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)
S = json.loads((D / 'scout.json').read_text())
I = json.loads((D / 'inventory.json').read_text())
stored = D / 'objects'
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
                art = json.loads(contents[str(Path(b['name']).with_name('artifacts.json'))])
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


archives = [(p, size) for p, size, _ in I if p.endswith('.tar.gz') and 'input' in Path(p).name
            and 'kprog-raw/' in p and '/worktrees-saved/' not in p]
# Do not decode unrelated historical performance input archives.
archives = [(p, s) for p, s in archives if any(x in Path(p).parts[3] for x in ('verify', 'census'))
            or Path(p).parts[3].startswith(('a', 'vf', 'vindex'))]
print('archives', len(archives), 'bytes', sum(s for p, s in archives), flush=True)
records = []
with cf.ThreadPoolExecutor(4) as pool:
    for n, result in enumerate(pool.map(parse_archive, archives)):
        records.append(result)
        if n % 25 == 0:
            print('decoded', n + 1, 'program inputs', sum(len(r['records']) for r in records), flush=True)
(D / 'archive-records.json').write_text(json.dumps(records) + '\n')

direct = collections.defaultdict(set)
for p, identity in S['identities'].items():
    for field in ('input_archive_sha256', 'input_tar_sha256'):
        if identity.get(field):
            direct[str(Path(p).parent)].add(identity[field])

byhash = {a['archive_sha']: a for a in records}
byphase = collections.defaultdict(list)
for a in records:
    p = Path(a['archive'])
    phase = p.name.removesuffix('.tar.gz').removesuffix('-input')
    byphase[(str(p.parent), phase)].append(a)

before = json.loads((D / 'matched.json').read_text())
matched = {r['log']: r for r in before}
unmatched = json.loads((D / 'unmatched.json').read_text())
new = []
left = []
digests = {}
for n, r in enumerate(unmatched):
    lp = Path(r['log'])
    key = r['request']
    options = []
    for ah in direct.get(str(lp.parent), ()):
        if ah in byhash:
            options.append(byhash[ah])
    # Historical census retained an immutable per-phase input-records directory.
    parts = lp.parts
    if 'input-records' in parts:
        pos = parts.index('input-records')
        options.extend(byphase.get((str(Path(*parts[:pos])), parts[pos + 1]), ()))
    if lp.parent.parent.name == 'results':
        options.extend(byphase.get((str(lp.parent.parent.parent), lp.parent.name), ()))
    phase = lp.parent.name.removesuffix('-verdicts')
    options.extend(byphase.get((str(lp.parent.parent), phase), ()))
    if not options:
        left.append(r)
        continue
    js = lp.with_suffix('').with_suffix('.json') if lp.suffix == '.gz' else lp.with_suffix('.json')
    if not js.exists():
        left.append(dict(r, archive_reason='load JSON missing'))
        continue
    load = json.loads(js.read_text())
    if load.get('retained_from'):
        left.append(r)
        continue
    successes = {}
    failures = []
    for a in options:
        for b in a['records']:
            if b['key'] != key:
                continue
            context = dict(b['context'])
            context['globals'] = dict(context['globals'], **load.get('resolved_globals', {}))
            try:
                v.load_inputs(context)
                obj = b['object']
                if obj not in digests:
                    digests[obj] = v.digest(obj)
                k = v.identity(obj, context, digests[obj])[0]
                successes[k] = (a, b, context)
            except (KeyError, ValueError, OSError) as e:
                failures.append(str(e))
    if len(successes) == 1:
        a, b, context = next(iter(successes.values()))
        result = v.add(b['object'], context, load['status'], lp, lp.parts[3], b_digest=digests[b['object']])
        item = dict(log=str(lp), request=key, app=context['app'], verdict=load['status'], object=b['object'],
                    proof=a['archive'], archive_sha=a['archive_sha'], key=result['key'])
        new.append(item)
        matched[str(lp)] = item
    else:
        left.append(dict(r, archive_reason='ambiguous input keys' if successes else '; '.join(failures) or 'archive input unavailable'))
    if n % 100 == 0:
        print('associated', n, 'new', len(new), flush=True)
(D / 'archive-matched.json').write_text(json.dumps(new, indent=2) + '\n')
(D / 'all-matched.json').write_text(json.dumps(list(matched.values()), indent=2) + '\n')
(D / 'all-unmatched.json').write_text(json.dumps(left, indent=2) + '\n')
print('archive added', len(new), 'total matched', len(matched), 'unmatched', len(left), flush=True)
