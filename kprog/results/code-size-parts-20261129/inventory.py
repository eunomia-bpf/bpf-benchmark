"""Inventory retained code for the coordinator's 12:17Z size decomposition."""
from pathlib import Path
import datetime
import hashlib
import importlib.util
import io
import json
import os
import re
import subprocess
import tarfile
from elftools.elf.elffile import ELFFile

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
DATA = ROOT / 'kprog/results/native-local-data-20261128/retry-closed'
OUT = HERE / 'inventory'


def main():
    os.sched_setaffinity(0, {16, 18})
    OUT.mkdir(exist_ok=False)
    sizes = json.loads((ROOT / 'kprog/results/code-size-20261129/sizes.json').read_text())
    targets = {}
    for row in sizes['rows']:
        if row['architecture'] != 'x86_64':
            continue
        run = Path(row['log_member']).parts[2]
        # log_member begins corpus/results/RUN; keep the paired-load ledger.
        targets[run] = dict(app=row['app'], image=row['image'], pairs=row['pairs'])
    proofs, blobs, companions, dumps = {}, {}, {}, []
    parts = sorted(DATA.glob('check.tar.zst.part-*'))
    cat = subprocess.Popen(['cat', *map(str, parts)], stdout=subprocess.PIPE)
    with (OUT / 'archive.stderr').open('xb') as error:
        decoder = subprocess.Popen(['zstd', '-dc'], stdin=cat.stdout,
                                   stdout=subprocess.PIPE, stderr=error)
        cat.stdout.close()
        with tarfile.open(fileobj=decoder.stdout, mode='r|') as archive:
            for member in archive:
                if not member.isfile():
                    continue
                runs = [run for run in targets if '/' + run + '/' in member.name]
                if not runs:
                    continue
                assert len(runs) == 1
                run = runs[0]
                target = targets[run]
                name = Path(member.name).name
                if '/details/apps/' in member.name and name.endswith('.json'):
                    app = json.loads(archive.extractfile(member).read())
                    rows = list(app['post_rejit']['bpf'].values())
                    target['post_rows'] = rows
                    hottest = max(rows, key=lambda row: row['run_time_ns_delta'])
                    pairs = [p for p in target['pairs'] if p['native']['id'] == hottest['id']]
                    assert len(pairs) == 1, (run, hottest, pairs)
                    target['hot'] = dict(row=hottest, pair=pairs[0],
                                         selection='Maximum recorded post-phase run_time_ns_delta',
                                         app_member=member.name)
                    continue
                if '/linkcache/' in member.name:
                    match = re.fullmatch(r'([0-9a-f]{16})\.(.*)', name)
                    if not match:
                        continue
                    key, kind = match.groups()
                    identity = (run, str(Path(member.name).parent), key)
                    raw = archive.extractfile(member).read()
                    if kind == 'blob.bin':
                        blobs[identity] = (member.name, raw)
                    elif kind == 'proof.o' or kind.endswith('blob.frozen.proof.o'):
                        elf = ELFFile(io.BytesIO(raw))
                        table = elf.get_section_by_name('.symtab')
                        functions = [dict(name=s.name, address=s['st_value'], bytes=s['st_size'],
                                          section=s['st_shndx'], binding=s['st_info']['bind'])
                                     for s in table.iter_symbols() if s['st_info']['type'] == 'STT_FUNC']
                        record = dict(member=member.name, bytes=len(raw),
                                      sha256=hashlib.sha256(raw).hexdigest(), functions=functions,
                                      sections=[dict(name=s.name, bytes=s['sh_size'], flags=s['sh_flags'])
                                                for s in elf.iter_sections()])
                        proofs.setdefault(identity, []).append((record, raw))
                    elif kind in ('relocs.bin', 'map-patches.tsv', 'abi.tsv') or kind.endswith('link-plan.json'):
                        companions.setdefault(identity, []).append((member.name, raw))
                    continue
                match = re.fullmatch(r'prog-(\d+)-(.*)\.(jited\.bin|xlated\.bin|funcs\.txt)', name)
                if match and '/post_rejit-start/' in member.name:
                    # IDs come from exactly this startup's original/native pair.
                    hot = target['hot']['pair']
                    if int(match[1]) not in (hot['original']['id'], hot['native']['id']):
                        continue
                    raw = archive.extractfile(member).read()
                    output = OUT / (run + '-' + name)
                    with output.open('xb') as stream:
                        stream.write(raw)
                    dumps.append(dict(run=run, member=member.name, output=str(output.relative_to(ROOT)),
                                      bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()))
        decoder.stdout.close()
        statuses = [decoder.wait(), cat.wait()]
        assert statuses == [0, 0], statuses
    caches = []
    for identity, (member, blob) in sorted(blobs.items()):
        run, folder, key = identity
        hot = targets[run]['hot']['pair']
        entries = [f['name'] for record, raw in proofs.get(identity, [])
                   for f in record['functions'] if f['address'] == 0 and f['binding'] != 'STB_LOCAL']
        # Wrapper size depends on saved-register ABI; retain all size candidates
        # for later actual-byte matching instead of choosing a name collision.
        size_candidate = 0 <= hot['native']['jited_bytes'] - len(blob) <= 256
        name_candidate = any(name.startswith(hot['native']['name']) for name in entries)
        record = dict(run=run, cache_key=key, folder=folder, blob_member=member,
                      blob_bytes=len(blob), entries=entries,
                      proofs=[r for r, raw in proofs.get(identity, [])],
                      size_candidate=size_candidate, name_candidate=name_candidate)
        if size_candidate or name_candidate:
            prefix = run + '-' + key + '-'
            selected = [(member, blob), *companions.get(identity, []),
                        *[(r['member'], raw) for r, raw in proofs.get(identity, [])]]
            record['retained'] = []
            for original, raw in selected:
                output = OUT / (prefix + Path(original).name)
                with output.open('xb') as stream:
                    stream.write(raw)
                record['retained'].append(dict(member=original, output=str(output.relative_to(ROOT)),
                                               bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()))
        caches.append(record)
    spec = importlib.util.spec_from_file_location('arm_counter_reader', ROOT /
        'kprog/results/arm64-run8-9-regressions-20261129/compare.py')
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    arm = []
    for host, app in [('spark-9773', 'otelcol-ebpf-profiler__profiling'),
                      ('spark-9773', 'bcc__set'), ('spark-9773', 'cilium__agent'),
                      ('spark-d5fe', 'tetragon__observer'), ('spark-d5fe', 'tracee__monitor'),
                      ('spark-d5fe', 'katran')]:
        case = reader.case(9, host, app)
        hot = max(case['phases']['post_rejit']['rows'], key=lambda r: r['run_time_ns_delta'])
        arm.append(dict(app=app, source=case['source'], hot=hot,
                        selection='Maximum Spark run9 stats-on post run_time_ns_delta',
                        installed_instruction_capture='Absent in the six ARM archives used by57f4600c0; no installed bytes inferred from static P.'))
    report = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                  archive_parts=list(map(str, parts)), x86=list(targets.values()),
                  x86_runs=list(targets), cache_inventory=caches, installed_dumps=dumps, arm=arm,
                  scope='Retained captures only; original/native IDs from same startup. Candidate cache selection is not final byte attribution. No build, runtime, production edit or tuning.')
    with (HERE / 'inventory.json').open('x') as stream:
        stream.write(json.dumps(report, indent=2) + '\n')
    print(json.dumps(dict(x86_hot=[(r, t['app'], t['hot']['row']['name']) for r, t in targets.items()],
                          arm_hot=[(t['app'], t['hot']['name']) for t in arm],
                          cache_records=len(caches), installed_dumps=len(dumps))), flush=True)


if __name__ == '__main__':
    main()
