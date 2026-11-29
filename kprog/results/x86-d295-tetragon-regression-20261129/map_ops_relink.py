"""Relink two captured P programs with bindings emitted by the production schema."""
from collections import Counter
from pathlib import Path
import datetime
import json
import os
import struct
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CAPTURE = HERE / 'late-d295-hot/capture'
CACHE = CAPTURE / 'cache/713a1e996e16'


def main():
    os.sched_setaffinity(0, {16, 18})
    output = HERE / 'map-ops-relink'
    output.mkdir(exist_ok=False)
    bindings = {}
    for line in (HERE / 'map-op-schema.stdout').read_text().splitlines():
        if line.startswith(('bpf_map_update_elem@', 'bpf_map_delete_elem@')):
            name, address = line.split('\t')
            bindings[name] = int(address, 16)
    assert len(bindings) == 6
    symbols = {int(w[0], 16): w[2] for line in (CAPTURE / 'kallsyms.txt').read_text().splitlines()
               if len(w := line.split()) >= 3}
    hot = json.loads((HERE / 'hot-code-review.json').read_text())['after']
    rows = []
    for label, key, entry, generic, direct, count in [
        ('root', hot['key'], 'generic_tracepoint_event', 'bpf_map_update_elem', 'htab_lru_percpu_map_update_elem', 40),
        ('arg', 'b65a50cc17fe42df', 'generic_tracepoint_arg', 'bpf_map_delete_elem', 'htab_map_delete_elem', 1),
    ]:
        original_plan, = CACHE.glob(key + '.*link-plan.json')
        original = json.loads(original_plan.read_text())
        changed = dict(original)
        helpers = {h['name']: h['addr'] for h in original['helpers']}
        helpers.update(bindings)
        changed['helpers'] = [dict(name=name, addr=address) for name, address in helpers.items()]
        plans = [('before', original), ('after', changed)]
        records = []
        for phase, plan in plans:
            base = output / f'{label}-{phase}'
            plan_path = base.with_suffix('.plan.json')
            plan_path.write_text(json.dumps(plan, indent=2) + '\n')
            command = [str(ROOT / 'kprog/x86/native_lab/native_link/target/release/native-link'),
                '--input', str(CACHE / (key + '.proof.o')), '--symbol', entry, '--mode', 'kernel',
                '--link-plan', str(plan_path), '--output', str(base.with_suffix('.blob.bin')),
                '--output-relocs', str(base.with_suffix('.relocs.bin')),
                '--output-map-patches', str(base.with_suffix('.map-patches.tsv'))]
            proc = subprocess.run(command, capture_output=True)
            base.with_suffix('.stdout').write_bytes(proc.stdout)
            base.with_suffix('.stderr').write_bytes(proc.stderr)
            proc.check_returncode()
            relocs = [dict(offset=off, kind=kind, target=hex(target), symbol=symbols.get(target))
                      for off, kind, target in struct.iter_unpack('<IIQ', base.with_suffix('.relocs.bin').read_bytes())]
            records.append(dict(phase=phase, command=command, returncode=proc.returncode,
                blob_bytes=base.with_suffix('.blob.bin').stat().st_size, relocations=relocs,
                call_sites=dict(Counter(r['symbol'] for r in relocs))))
        before, after = records
        assert before['call_sites'].get(generic, 0) == count
        assert after['call_sites'].get(generic, 0) == 0
        assert after['call_sites'].get(direct, 0) == count
        rows.append(dict(label=label, entry=entry, key=key, records=records,
            blob_bytes_equal=(output / f'{label}-before.blob.bin').read_bytes() == (output / f'{label}-after.blob.bin').read_bytes()))
    report = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), cases=rows,
        source_bindings='map-op-schema.stdout: actual loader cache and build_native_link_args',
        scope='Same canonical linker, captured P proof objects and original plans; only existing map-op helpers added.',
        limits=['No guest, image rebuild, timing result or claim of dynamic call counts.',
                'Both relinks use the current linker; before is not claimed byte-identical to the older installed image.'])
    with (HERE / 'map-ops-relink.json').open('x') as out:
        out.write(json.dumps(report, indent=2) + '\n')
    for row in rows:
        print(row['label'], row['blob_bytes_equal'], [(r['phase'], r['blob_bytes'], r['call_sites']) for r in row['records']])


if __name__ == '__main__':
    main()
