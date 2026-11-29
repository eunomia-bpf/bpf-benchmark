"""Resolve the exact captured hot tracepoint's code and binding differences."""
from pathlib import Path
from elftools.elf.elffile import ELFFile
import datetime
import hashlib
import json
import os
import re
import struct
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = ROOT/'kprog/results/x86-run28-29-regressions-20261129/live-tracepoint-518'
NEW = HERE/'late-d295-hot/capture'


def symbols(path):
    return {int(words[0], 16): words[2] for line in path.read_text().splitlines()
            if len(words := line.split()) >= 3}


def record(folder, key, kallsyms):
    paths = sorted(folder.glob(key+'.*link-plan.json'))
    assert len(paths) == 1, paths
    plan = json.loads(paths[0].read_text())
    base = next(x['percpu_base_addr'] for x in plan['lookup_maps'] if x['percpu_base_addr'])
    assert kallsyms[base] == 'this_cpu_off'
    assert kallsyms[base-16] == 'current_task'
    blob = folder/(key+'.blob.bin')
    raw = blob.read_bytes()
    normalized = bytearray(raw)
    operands = []
    for delta in [0, -16]:
        needle = struct.pack('<I', (base+delta) & 0xffffffff)
        offsets = [i for i in range(len(raw)-3) if raw[i:i+4] == needle]
        for offset in offsets:
            normalized[offset:offset+4] = struct.pack('<I', 0x70000000+delta)
        operands.append(dict(symbol=kallsyms[base+delta], address=base+delta, offsets=offsets))
    relocations = [dict(offset=off, kind=kind, target=target,
                       symbol=kallsyms[target] if kind == 1 else None)
                   for off, kind, target in struct.iter_unpack('<IIQ', (folder/(key+'.relocs.bin')).read_bytes())]
    return dict(folder=str(folder), key=key, plan_path=str(paths[0]), plan=plan,
        blob=str(blob), blob_bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        normalized_sha256=hashlib.sha256(normalized).hexdigest(), operands=operands,
        relocations=relocations, patches=(folder/(key+'.map-patches.tsv')).read_text().splitlines())


def main():
    os.sched_setaffinity(0, {16, 18})
    controller = json.loads((HERE/'hot-capture-controller.json').read_text())
    assert controller['status'] == 'complete' and controller['guest']['status'] == 'complete'
    old = record(OLD/'cache/831d2695ac92/7a88a1c55248ad2d', '7a88a1c55248ad2d', symbols(OLD/'kallsyms.txt'))
    selected = []
    inventory = []
    for proof in sorted(NEW.glob('cache/*/*.proof.o')):
        with proof.open('rb') as stream:
            elf = ELFFile(stream)
            names = [s.name for s in elf.get_section_by_name('.symtab').iter_symbols()
                     if s['st_info']['type'] == 'STT_FUNC' and s['st_value'] == 0
                     and s['st_info']['bind'] in ['STB_GLOBAL', 'STB_WEAK']]
        key = proof.name.split('.')[0]
        inventory.append(dict(proof=str(proof), entries=names,
            blob_bytes=(proof.parent/(key+'.blob.bin')).stat().st_size))
        if 'generic_tracepoint_event' in names:
            selected.append(record(proof.parent, key, symbols(NEW/'kallsyms.txt')))
    assert len(selected) == 1, len(selected)
    new = selected[0]
    raw = [Path(x['blob']).read_bytes() for x in [old, new]]
    call = lambda row: [dict(offset=x['offset'], kind=x['kind'], symbol=x['symbol']) for x in row['relocations']]
    def shape(row):
        return [{k:v for k,v in item.items() if not k.endswith('_addr')}
                for item in row['plan']['lookup_sites']]
    commands = []
    for label, row in [('518', old), ('d295', new)]:
        command = ['objdump', '-D', '-b', 'binary', '-m', 'i386:x86-64', row['blob']]
        with (HERE/('hot-'+label+'.dis')).open('x') as out, (HERE/('hot-'+label+'.stderr')).open('x') as err:
            result = subprocess.run(command, stdout=out, stderr=err)
        commands.append(dict(command=command, returncode=result.returncode))
        result.check_returncode()
    result = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        controller=controller, inventory=inventory, before=old, after=new,
        raw_changed_offsets=[i for i,(a,b) in enumerate(zip(*raw)) if a != b],
        equal_bytes_after_two_recorded_symbol_rebindings=old['normalized_sha256'] == new['normalized_sha256'],
        equal_relocation_offsets_kinds_and_kernel_function_names=call(old) == call(new),
        equal_patch_names_and_offsets=old['patches'] == new['patches'],
        equal_lookup_site_shapes=shape(old) == shape(new),
        equal_constants=old['plan']['const_values'] == new['plan']['const_values'],
        commands=commands,
        scope=[
            'Before is retained image518 diagnostic, not image4ac or its timed run. Its source is between4ac andd295; image/root provenance stays separate.',
            'After is exact d960/13643B installation in unchanged d295 functional check155140_665650, not its timing rotate.',
            'Only this_cpu_off/current_task address operands are rebound; branch destinations and call relocation symbols stay explicit.',
            'Equal entry code/binding classes do not prove equal map contents, tail-target code/work, or timing causality.'])
    with (HERE/'hot-code-review.json').open('x') as out:
        out.write(json.dumps(result, indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ['equal_bytes_after_two_recorded_symbol_rebindings',
        'equal_relocation_offsets_kinds_and_kernel_function_names','equal_patch_names_and_offsets',
        'equal_lookup_site_shapes','equal_constants','raw_changed_offsets']}))


if __name__ == '__main__':
    main()
