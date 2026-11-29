"""Bind cached native bytes to installed captures and retain x86 instruction ranges."""
from pathlib import Path
import datetime
import json
import os
import re
import struct
import subprocess

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent


def instructions(path, stem):
    command = ['objdump', '-D', '-b', 'binary', '-m', 'i386:x86-64',
               '-M', 'intel', '--insn-width=15', str(path)]
    result = subprocess.run(command, text=True, capture_output=True)
    (HERE / 'decoded' / (stem + '.dis')).write_text(result.stdout)
    (HERE / 'decoded' / (stem + '.stderr')).write_text(result.stderr)
    result.check_returncode()
    rows = []
    for line in result.stdout.splitlines():
        match = re.match(r'^\s*([0-9a-f]+):\s*\t((?:[0-9a-f]{2} ?)+)\s*\t(.*)$', line)
        if match:
            raw = bytes.fromhex(match[2])
            rows.append(dict(offset=int(match[1], 16), bytes=len(raw), hex=raw.hex(),
                             text=match[3].strip()))
    if sum(row['bytes'] for row in rows) != path.stat().st_size:
        raise ValueError(('Disassembly did not cover every input byte', path))
    return rows


def read_artifact(cache, suffix):
    records = [r for r in cache['retained'] if r['output'].endswith(suffix)]
    if len(records) != 1:
        raise ValueError((cache['cache_key'], suffix, records))
    return (ROOT / records[0]['output']).read_bytes()


def masked_matches(cache, installed):
    blob = read_artifact(cache, '.blob.bin')
    mask = bytearray(b'\1' * len(blob))
    relocations = []
    for offset, kind, target in struct.iter_unpack('<IIQ', read_artifact(cache, '.relocs.bin')):
        relocations.append(dict(offset=offset, kind=kind, target=target))
        if kind == 1:
            start, width = offset + 1, 4
        elif kind in (5, 6, 7, 12):
            start, width = offset, 8
        elif kind in (10, 11):
            start, width = offset, 4
        elif kind == 8:
            continue
        else:
            raise ValueError(('Unexpected x86 relocation', kind))
        assert start + width <= len(blob)
        mask[start:start + width] = b'\0' * width
    for line in read_artifact(cache, '.map-patches.tsv').decode().splitlines():
        name, offset = line.split('\t')
        offset = int(offset)
        assert offset + 8 <= len(blob)
        mask[offset:offset + 8] = b'\0' * 8
    matches = []
    for start in range(len(installed) - len(blob) + 1):
        if all(not mask[index] or byte == installed[start + index]
               for index, byte in enumerate(blob)):
            matches.append(start)
    return dict(cache_key=cache['cache_key'], offsets=matches, blob_bytes=len(blob),
                masked_bytes=mask.count(0), relocations=relocations)


def main():
    os.sched_setaffinity(0, {16, 18})
    (HERE / 'decoded').mkdir(exist_ok=False)
    inventory = json.loads((HERE / 'inventory.json').read_text())
    report = []
    for run, target in zip(inventory['x86_runs'], inventory['x86']):
        hot = target['hot']['pair']
        captures = [row for row in inventory['installed_dumps'] if row['run'] == run]
        record = dict(app=target['app'], run=run, original=hot['original'], native=hot['native'])
        if not captures:
            record['instruction_evidence'] = 'Absent in this snapshot; lengths are still retained.'
            report.append(record)
            continue
        for side in ('original', 'native'):
            ident = hot[side]['id']
            items = [c for c in captures if f'-prog-{ident}-' in c['output']]
            binary = next(c for c in items if c['output'].endswith('.jited.bin'))
            functions = next(c for c in items if c['output'].endswith('.funcs.txt'))
            rows = instructions(ROOT / binary['output'], f'{run}-{side}')
            function_rows = []
            offset = 0
            for line in (ROOT / functions['output']).read_text().splitlines():
                address, length = line.split()
                length = int(length)
                function_rows.append(dict(address=int(address, 16), offset=offset, bytes=length))
                offset += length
            assert offset == binary['bytes'] == hot[side]['jited_bytes']
            record[side + '_code'] = dict(path=binary['output'], functions=function_rows, instructions=rows)
        installed = (ROOT / record['native_code']['path']).read_bytes()
        candidates = [cache for cache in inventory['cache_inventory']
                      if cache['run'] == run and 'retained' in cache and cache['size_candidate']]
        record['cache_matches'] = [masked_matches(cache, installed) for cache in candidates]
        record['cache_matches'] = [match for match in record['cache_matches'] if match['offsets']]
        assert record['cache_matches'], ('No retained cache matches installed code', target['app'])
        report.append(record)
    result = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                  programs=report,
                  scope='All installed bytes decoded; cache matching masks only documented map/kernel relocation fields. Multiple equivalent candidates remain explicit. No code-category or runtime-equivalence claim from decoding alone.')
    with (HERE / 'decoded.json').open('x') as stream:
        stream.write(json.dumps(result, indent=2) + '\n')
    print(json.dumps([dict(app=r['app'], matches=r.get('cache_matches')) for r in report]), flush=True)


if __name__ == '__main__':
    main()
