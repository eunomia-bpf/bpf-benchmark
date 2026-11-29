"""Measure shared-LPM lowering over every retained OTel cache entry."""
from pathlib import Path
import collections
import datetime
import json
import os
import subprocess
import sys
from elftools.elf.elffile import ELFFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CACHE = ROOT / 'kprog/results/core-header-route-20261128/x86-check-cache-publication-20261129/observations/x86_kvm_corpus_20261129_211610_198824/post_rejit-start/linkcache'
WORK = Path('/var/tmp/kprog-tmp/perf/code-size-lpm-test')


def definitions(path):
    with path.open('rb') as stream:
        elf = ELFFile(stream)
        return [dict(name=s.name, offset=s['st_value'], bytes=s['st_size'])
                for s in elf.get_section_by_name('.symtab').iter_symbols()
                if s['st_info']['type'] == 'STT_FUNC' and s['st_size']]


def main():
    os.sched_setaffinity(0, {16, 18})
    stage, = sys.argv[1:]
    output = HERE / stage
    output.mkdir(exist_ok=False)
    controller = HERE / (stage + '-progress.json')
    stamp = lambda: datetime.datetime.now(datetime.timezone.utc).isoformat()
    state = dict(pid=os.getpid(), status='running', started_utc=stamp(), completed_entries=0,
        source_revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip())
    controller.write_text(json.dumps(state, indent=2) + '\n')
    records = []
    try:
        inputs = sorted(p for p in CACHE.glob('*/*.proof.o')
                        if p.name == p.name.split('.')[0] + '.proof.o')
        for index, proof in enumerate(inputs, 1):
            key = proof.name.split('.')[0]
            plan_path, = proof.parent.glob(key + '.*link-plan.json')
            plan = json.loads(plan_path.read_text())
            entry, = [s for s in definitions(proof) if s['offset'] == 0]
            old = proof.with_name(key + '.blob.bin')
            bindings = {r['name']: dict(type=11, inner_type=0) for r in plan['lookup_maps']
                        if r['kind'] == 'lpm_trie'}
            record = dict(entry=entry['name'], input=str(proof.relative_to(ROOT)),
                plan=str(plan_path.relative_to(ROOT)), old_body=str(old.relative_to(ROOT)),
                old_body_bytes=old.stat().st_size, lpm_bindings=bindings, commands=[])
            if bindings:
                facts = WORK / 'immutable.json'
                facts.write_text(json.dumps({r['name']: r['hex'] for r in plan['const_values']}))
                types = WORK / 'map-types.json'
                types.write_text(json.dumps(bindings))
                helpers = {r['name']: r['addr'] for r in plan['helpers']}
                native = WORK / 'native.o'
                specialized = WORK / 'native.proof.o'
                linked = WORK / 'linked.bin'
                linker = ROOT / 'kprog/x86/native_lab/native_link/target/release/native-link'
                commands = [[str(WORK / 'kprog-perf-context-lto-test'), str(proof),
                    '--x86-cmov-converter-force-all', '--symbol', entry['name'],
                    '--prog-type', str(helpers['__native_prog_type']), '--kernel-btf',
                    str(ROOT.parent / '.agent-state/kprog-ck/build-x86/vmlinux'),
                    '--immutable-globals', str(facts), '--map-types', str(types), '-o', str(native)],
                    [str(linker), '--input', str(native), '--symbol', entry['name'], '--mode', 'proof',
                     '--link-plan', str(plan_path), '--output', str(specialized)],
                    [str(linker), '--input', str(specialized), '--symbol', entry['name'], '--mode', 'kernel',
                     '--link-plan', str(plan_path), '--output', str(linked),
                     '--output-relocs', str(WORK / 'linked.relocs.bin'),
                     '--output-map-patches', str(WORK / 'linked.map-patches.tsv'),
                     '--output-abi', str(WORK / 'linked.abi.tsv')]]
                for step, command in enumerate(commands):
                    started = stamp()
                    run = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                    stem = output / f'entry-{index:02d}-step-{step}'
                    stem.with_suffix('.stdout').write_bytes(run.stdout)
                    stem.with_suffix('.stderr').write_bytes(run.stderr)
                    record['commands'].append(dict(command=command, returncode=run.returncode,
                        started_utc=started, ended_utc=stamp()))
                    if run.returncode:
                        (output / f'entry-{index:02d}-failure.json').write_text(json.dumps(record, indent=2) + '\n')
                        raise RuntimeError((entry['name'], step, run.returncode))
                raw = linked.read_bytes()
                with specialized.open('rb') as stream:
                    elf = ELFFile(stream)
                    counts = collections.Counter()
                    for section in elf.iter_sections():
                        if section['sh_type'] == 'SHT_RELA':
                            table = elf.get_section(section['sh_link'])
                            counts.update(table.get_symbol(r['r_info_sym']).name
                                          for r in section.iter_relocations())
                record.update(status='recompiled', new_body_bytes=len(raw),
                    body_change_bytes=len(raw) - record['old_body_bytes'],
                    kernel_body_hex=raw.hex(), proof_functions=definitions(specialized),
                    proof_relocation_symbols=dict(counts), abi=(WORK / 'linked.abi.tsv').read_text())
            else:
                record.update(status='LPM policy not reached by captured bindings',
                    new_body_bytes=None, body_change_bytes=None)
            (output / f'entry-{index:02d}.json').write_text(json.dumps(record, indent=2) + '\n')
            records.append(record)
            state['completed_entries'] = len(records)
            controller.write_text(json.dumps(state, indent=2) + '\n')
            print(entry['name'], record['old_body_bytes'], record['new_body_bytes'], flush=True)
        measured = [r for r in records if r['new_body_bytes'] is not None]
        unaffected = [r for r in records if r['new_body_bytes'] is None]
        report = dict(entries=len(records), recompiled=len(measured), unaffected=len(unaffected),
            old_captured_body_bytes=sum(r['old_body_bytes'] for r in records),
            new_measured_body_bytes=sum(r['new_body_bytes'] for r in measured),
            untouched_policy_body_bytes=sum(r['old_body_bytes'] for r in unaffected),
            limits=['All retained cache entries are reported, including entries without LPM bindings.',
                'This is an offline cache-body census, not the installed-instance app census or a workload run.',
                'No-LPM entries do not reach the changed import policy; their new size is explicitly unmeasured.',
                'Captured P, frozen values, map types, kernel BTF and compiler flags are retained.',
                'One uninstalled compiler/proof/kernel-body product is replaced per entry; raw code and logs remain.'])
        (output / 'summary.json').write_text(json.dumps(report, indent=2) + '\n')
        state.update(status='complete', ended_utc=stamp())
    except Exception as error:
        state.update(status='failed', ended_utc=stamp(), error=str(error))
        controller.write_text(json.dumps(state, indent=2) + '\n')
        raise
    controller.write_text(json.dumps(state, indent=2) + '\n')


if __name__ == '__main__':
    main()
