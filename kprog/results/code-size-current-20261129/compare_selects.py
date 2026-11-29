"""Re-emit the captured largest OTel body with one LLVM flag changed."""
from pathlib import Path
import collections
import datetime
import io
import json
import os
import re
import subprocess
import sys
from elftools.elf.elffile import ELFFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CAPTURE = ROOT / 'kprog/results/core-header-route-20261128/x86-check-cache-publication-20261129/observations/x86_kvm_corpus_20261129_211610_198824/post_rejit-start/linkcache/96527143b54c'
KEY = '293c8178008f054d'
SYMBOL = 'perf_unwind_hotspot'
WORK = Path('/var/tmp/kprog-tmp/perf/code-size-selects')


def function(path):
    elf = ELFFile(io.BytesIO(path.read_bytes()))
    sym, = [s for s in elf.get_section_by_name('.symtab').iter_symbols()
            if s.name == SYMBOL and s['st_info']['type'] == 'STT_FUNC']
    section = elf.get_section(sym['st_shndx'])
    raw = section.data()[sym['st_value']:sym['st_value'] + sym['st_size']]
    relocs = []
    for reloc_section in elf.iter_sections():
        if reloc_section['sh_type'] != 'SHT_RELA' or reloc_section['sh_info'] != sym['st_shndx']:
            continue
        table = elf.get_section(reloc_section['sh_link'])
        for reloc in reloc_section.iter_relocations():
            if sym['st_value'] <= reloc['r_offset'] < sym['st_value'] + sym['st_size']:
                relocs.append(dict(offset=reloc['r_offset'] - sym['st_value'],
                    symbol=table.get_symbol(reloc['r_info_sym']).name,
                    kind=reloc['r_info_type'], addend=reloc['r_addend']))
    functions = [dict(name=s.name, bytes=s['st_size'], address=s['st_value'])
                 for s in elf.get_section_by_name('.symtab').iter_symbols()
                 if s['st_info']['type'] == 'STT_FUNC' and s['st_shndx'] != 'SHN_UNDEF']
    return dict(bytes=len(raw), machine_hex=raw.hex(), relocations=relocs, functions=functions,
                total_function_bytes=sum(s['bytes'] for s in functions),
                relocation_symbols=dict(collections.Counter(r['symbol'] for r in relocs)))


def main():
    os.sched_setaffinity(0, {16, 18})
    stage, = sys.argv[1:]
    WORK.mkdir(exist_ok=True)
    facts = WORK / 'immutable.json'
    plan, = CAPTURE.glob(KEY + '.*link-plan.json')
    document = json.loads(plan.read_text())
    facts.write_text(json.dumps({r['name']: r['hex'] for r in document['const_values']}))
    map_types = WORK / 'map-types.json'
    bindings = {r['name']: dict(type=11, inner_type=0) for r in document['lookup_maps']
                if r['kind'] == 'lpm_trie'}
    map_types.write_text(json.dumps(bindings))
    compiler = ROOT / 'vendor/build/native-bpf/x86/stage/kprog-perf-context-lto'
    linker = ROOT / 'kprog/x86/native_lab/native_link/target/release/native-link'
    kernel = ROOT.parent / '.agent-state/kprog-ck/build-x86/vmlinux'
    native = WORK / 'native.o'
    proof = WORK / 'native.proof.o'
    report = dict(order='Coordinator2026-11-29T22:29Z; largest captured Remaining excess',
        input=str((CAPTURE / (KEY + '.proof.o')).relative_to(ROOT)), symbol=SYMBOL,
        link_plan=str(plan.relative_to(ROOT)), kernel_btf=str(kernel),
        source_revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        captured=function(next(CAPTURE.glob(KEY + '.*blob.frozen.proof.o'))),
        map_types=bindings, trials=[])
    for label, flags in [('forced', ['--x86-cmov-converter-force-all']), ('cost-model', [])]:
        commands = [[str(compiler), *flags, str(CAPTURE / (KEY + '.proof.o')),
            '--symbol', SYMBOL, '--kernel-btf', str(kernel), '--prog-type', '7',
            '--immutable-globals', str(facts), '--map-types', str(map_types), '-o', str(native)],
            [str(linker), '--input', str(native), '--symbol', SYMBOL, '--mode', 'proof',
             '--output', str(proof), '--link-plan', str(plan)]]
        records = []
        for index, command in enumerate(commands):
            start = datetime.datetime.now(datetime.timezone.utc).isoformat()
            run = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            stem = HERE / (stage + '-' + label + '-' + str(index))
            stem.with_suffix('.stdout').write_bytes(run.stdout)
            stem.with_suffix('.stderr').write_bytes(run.stderr)
            records.append(dict(command=command, started_utc=start,
                ended_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), returncode=run.returncode))
            if run.returncode:
                (HERE / (stage + '-failure.json')).write_text(json.dumps(dict(label=label, commands=records), indent=2) + '\n')
                raise RuntimeError((label, index, run.returncode, run.stderr.decode()))
        decoded = subprocess.run(['objdump', '-d', '-M', 'intel', '--insn-width=15', str(proof)],
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        (HERE / (stage + '-' + label + '.dis')).write_bytes(decoded.stdout)
        (HERE / (stage + '-' + label + '.stderr')).write_bytes(decoded.stderr)
        decoded.check_returncode()
        rows = []
        for line in decoded.stdout.decode().splitlines():
            match = re.match(r'^\s*([0-9a-f]+):\s*\t((?:[0-9a-f]{2} ?)+)\s*\t(.*)$', line)
            if match:
                rows.append(dict(offset=int(match[1], 16), bytes=len(bytes.fromhex(match[2])), text=match[3]))
        info = function(proof)
        report['trials'].append(dict(label=label, commands=records, function=info,
            mnemonic_counts=dict(collections.Counter(r['text'].split()[0] for r in rows)),
            conditional_move_bytes=sum(r['bytes'] for r in rows if r['text'].startswith('cmov')),
            branch_bytes=sum(r['bytes'] for r in rows if r['text'].startswith('j'))))
        print(label, info['bytes'], 'entry bytes,', info['total_function_bytes'], 'all function bytes')
    report['limits'] = ['Captured input/frozen values and canonical kernel BTF are identical in both trials.',
        'Only the standard LLVM force-all conditional-move flag differs. No source/P/image/benchmark change.',
        'This offline compiler comparison measures code generation, not workload speed or equivalence by execution.',
        'One uninstalled object/proof product is replaced in place; its code/relocations are retained as raw records.']
    (HERE / (stage + '.json')).write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
