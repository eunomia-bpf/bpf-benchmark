"""Inspect retained native cache blobs from earlier/later functional captures."""
from pathlib import Path
from elftools.elf.elffile import ELFFile
from elftools.common.exceptions import ELFError
import datetime
import difflib
import io
import json
import os
import re
import subprocess
import tarfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ENTRIES = {'native_tracer_entry', 'generic_tracepoint_event', 'generic_kprobe_event'}


def archive(label, parts, predicate):
    cache, selected, origins, errors, inventory = {}, {}, [], [], []
    cat = subprocess.Popen(['cat', *map(str, parts)], stdout=subprocess.PIPE)
    with (HERE / (label+'-archive.stderr')).open('wb') as error:
        decode = subprocess.Popen(['zstd', '-dc'], stdin=cat.stdout, stdout=subprocess.PIPE, stderr=error)
        cat.stdout.close()
        with tarfile.open(fileobj=decode.stdout, mode='r|') as stream:
            for member in stream:
                if not member.isfile() or not predicate(member.name):
                    continue
                path = Path(member.name)
                match = re.match(r'([0-9a-f]{16})\.(proof\.o|blob\.bin|map-patches\.tsv|relocs\.bin|.*link-plan\.json)$', path.name)
                if not match:
                    continue
                key, kind = match.groups()
                identity = str(path.parent), key
                raw = stream.extractfile(member).read()
                if kind == 'proof.o':
                    try:
                        elf = ELFFile(io.BytesIO(raw))
                        symbols = elf.get_section_by_name('.symtab')
                        inventory.append(dict(member=member.name, entries=[dict(name=s.name, bytes=s['st_size'])
                            for s in symbols.iter_symbols() if s['st_info']['type'] == 'STT_FUNC'
                            and s['st_value'] == 0 and s['st_info']['bind'] in ('STB_GLOBAL', 'STB_WEAK')]))
                        entries = [s for s in symbols.iter_symbols() if s.name in ENTRIES
                            and s['st_info']['type'] == 'STT_FUNC' and s['st_value'] == 0
                            and s['st_info']['bind'] in ('STB_GLOBAL', 'STB_WEAK')]
                    except ELFError as error:
                        errors.append(dict(member=member.name, bytes=len(raw), error=str(error)))
                        continue
                    if entries:
                        selected[identity] = dict(entry=entries[0].name, proof_member=member.name,
                                                  proof_entry_bytes=entries[0]['st_size'])
                elif kind in ('blob.bin', 'map-patches.tsv', 'relocs.bin'):
                    cache.setdefault(identity, {})[kind] = (member.name, raw)
                else:
                    cache.setdefault(identity, {})['plan'] = (member.name, raw)
        decode.stdout.close()
        codes = [cat.wait(), decode.wait()]
        if any(codes):
            raise RuntimeError((label, codes))
    for identity, record in sorted(selected.items()):
        captured = cache.get(identity, {})
        if 'blob.bin' not in captured:
            origins.append(dict(**record, cache_identity=list(identity), blob_capture='absent'))
            continue
        member, raw = captured['blob.bin']
        stem = label+'-'+str(len(origins))+'-'+identity[1]+'-'+record['entry']
        blob = HERE / (stem+'.blob.bin')
        blob.write_bytes(raw)
        command = ['objdump', '-D', '-b', 'binary', '-m', 'i386:x86-64', str(blob)]
        with (HERE / (stem+'.dis')).open('w') as out, (HERE / (stem+'.stderr')).open('w') as err:
            result = subprocess.run(command, stdout=out, stderr=err)
        result.check_returncode()
        item = dict(**record, cache_identity=list(identity), blob_member=member,
                    blob_bytes=len(raw), output=stem, disassembly_command=command, returncode=result.returncode)
        if 'map-patches.tsv' in captured:
            item['map_patches'] = captured['map-patches.tsv'][1].decode().splitlines()
        if 'relocs.bin' in captured:
            item['relocations_hex'] = captured['relocs.bin'][1].hex()
        if 'plan' in captured:
            item['plan_member'] = captured['plan'][0]
            item['plan'] = json.loads(captured['plan'][1])
        origins.append(item)
    return dict(label=label, archive_parts=list(map(str, parts)), selected=origins,
                proof_capture_parse_errors=errors, proof_entry_inventory=inventory)


def main():
    os.sched_setaffinity(0, {16, 18})
    previous = json.loads((HERE / 'captured-code.json').read_text())
    earlier = [c for c in previous['captures'] if c['label'].startswith('earlier')]
    folder = ROOT / 'kprog/results/native-local-data-20261128/retry-closed'
    runs = [Path(line).parts[2] for line in (folder / 'archive-files.txt').read_text().splitlines()
            if line.endswith(('/details/apps/tetragon__observer.json',
                              '/details/apps/otelcol-ebpf-profiler__profiling.json'))]
    parts = sorted(folder.glob('check.tar.zst.part-*'))
    later = archive('later-inventory-4ac', parts, lambda name: '/linkcache/' in name
                    and any('/'+run+'/' in name for run in runs))
    comparisons = []
    for entry in sorted(ENTRIES):
        old = next(r for c in earlier for r in c['selected'] if r['entry'] == entry)
        new = next((r for r in later['selected'] if r['entry'] == entry), None)
        if new is None:
            comparisons.append(dict(entry=entry, earlier=old['output'], later_capture='absent'))
            continue
        texts = []
        for record in (old, new):
            command = ['objdump', '-D', '--no-show-raw-insn', '-b', 'binary', '-m', 'i386:x86-64',
                       str(HERE / (record['output']+'.blob.bin'))]
            text = subprocess.check_output(command, text=True)
            lines = [line.split('\t', 1)[-1] for line in text.splitlines()
                     if re.match(r'^\s*[0-9a-f]+:\t', line)]
            lines = [re.sub(r'0xffffffff[0-9a-f]{8}', '<kernel>', line) for line in lines]
            lines = [re.sub(r'^(j\w+|call)\s+0x[0-9a-f]+', r'\1 <target>', line) for line in lines]
            texts.append(lines)
        diff = '\n'.join(difflib.unified_diff(*texts))+'\n'
        (HERE / (entry+'-instruction-shape.diff')).write_text(diff)
        comparisons.append(dict(entry=entry, earlier=old['output'], later=new['output'],
            blob_bytes=[old['blob_bytes'], new['blob_bytes']],
            instruction_text_equal_after_address_normalization=texts[0] == texts[1],
            decoded_line_counts=list(map(len, texts)),
            captured_constants_equal=old['plan']['const_values'] == new['plan']['const_values']))
    result = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        captures=[*earlier, later], instruction_shape_comparisons=comparisons, limits=[
            'Functional-check native caches are separate executions from the timing rotates; exact binding/context identity remains separate.',
            'Blob bytes precede runtime map-patch application and final installation; disassembly includes literal pools.',
            'Plans and relocation/map-patch records retain the address/context differences.',
            'Earlier image association must follow its source receipt; later retry is image4ac11a36f634.',
            'Instruction-shape comparison masks kernel address literals and direct branch/call destinations; it is not byte equality or a control-flow equivalence proof.'])
    (HERE / 'captured-code-v3.json').write_text(json.dumps(result, indent=2)+'\n')
    for capture in result['captures']:
        print(capture['label'], [(r['entry'], r.get('blob_bytes')) for r in capture['selected']], flush=True)


if __name__ == '__main__':
    main()
