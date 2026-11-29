"""Inventory retained same-image Tetragon bindings, without a new guest."""
from pathlib import Path
from elftools.elf.elffile import ELFFile
import datetime
import json
import os
import re
import struct
import subprocess

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent


def details(plan, relocs):
    helpers = {h['name']: h['addr'] for h in plan['helpers']}
    generic = helpers['bpf_map_lookup_elem']
    names = {}
    for helper in plan['helpers']:
        names.setdefault(helper['addr'], []).append(helper['name'])
    calls = []
    for off, kind, target in struct.iter_unpack('<IIQ', relocs):
        if kind == 1:
            calls.append(dict(offset=off, target=target, names=names.get(target, []),
                              generic_lookup=target == generic))
    return dict(plan=plan, calls=calls,
        generic_lookup_calls=[c['offset'] for c in calls if c['generic_lookup']])


def main():
    os.sched_setaffinity(0, {16, 18})
    old_dir = ROOT / 'kprog/results/x86-run28-29-regressions-20261129'
    old_report = json.loads((old_dir / 'captured-code-v3.json').read_text())
    old = []
    for capture in old_report['captures']:
        if not capture['label'].startswith('later'):
            continue
        for item in capture['selected']:
            if 'plan' not in item or 'relocations_hex' not in item:
                continue
            old.append(dict(entry=item['entry'], blob=str(old_dir / (item['output']+'.blob.bin')),
                blob_bytes=item['blob_bytes'], provenance=item,
                **details(item['plan'], bytes.fromhex(item['relocations_hex']))))
    folder = ROOT / 'kprog/results/core-header-route-20261128/x86-check-map-identity-20261129/observations/x86_kvm_corpus_20261129_101345_024828/post_rejit-start/linkcache'
    current = []
    for proof in sorted(folder.glob('*/*.proof.o')):
        if not re.fullmatch(r'[0-9a-f]{16}\.proof\.o', proof.name):
            continue
        with proof.open('rb') as stream:
            elf = ELFFile(stream)
            symbols = elf.get_section_by_name('.symtab')
            entries = [s.name for s in symbols.iter_symbols() if s['st_info']['type'] == 'STT_FUNC'
                       and s['st_value'] == 0 and s['st_info']['bind'] in ['STB_GLOBAL', 'STB_WEAK']]
        key = proof.name.split('.')[0]
        plans = sorted(proof.parent.glob(key+'.*.link-plan.json'))
        blob = proof.parent / (key+'.blob.bin')
        relocs = proof.parent / (key+'.relocs.bin')
        if not blob.exists():
            current.append(dict(proof=str(proof), entries=entries, blob_missing=True))
            continue
        for path in plans:
            plan = json.loads(path.read_text())
            current.append(dict(proof=str(proof), entries=entries, blob=str(blob),
                blob_bytes=blob.stat().st_size, plan_path=str(path),
                **details(plan, relocs.read_bytes())))
    report = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        old=old, current=current,
        scope='Same-image retained functional captures, not installed bindings of the two timed runs; keep that provenance separate.')
    with (HERE / 'bindings.json').open('x') as stream:
        stream.write(json.dumps(report, indent=2)+'\n')
    for label, rows in [('4ac', old), ('d295', current)]:
        for row in rows:
            print(label, json.dumps({k: row[k] for k in ['entry','entries','blob','blob_bytes','generic_lookup_calls'] if k in row}), flush=True)


if __name__ == '__main__':
    main()
