from pathlib import Path
from collections import Counter
import importlib.util, json, re, struct, sys
from elftools.elf.elffile import ELFFile

R = Path('/workspaces/kprog-raw/atetframe360')
W = Path('/var/tmp/kprog-worktrees/kprog-atetframe360')
key = 'arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ'
old = Path('/workspaces/kprog-raw/atetframe350/gen') / key / 'trusted_arm64.bpf.o'
same = (R / 'restored-bsame.txt').read_text().strip()
evidence = json.loads((R / 'frame-object-evidence.json').read_text())
sys.path.insert(0, str(W / 'kprog'))
spec = importlib.util.spec_from_file_location('shaping', W / 'kprog/verifier_shaping.py')
shaping = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shaping)
with old.open('rb') as f:
    elf = ELFFile(f)
    map_bytes = elf.get_section_by_name('.llvm_bb_addr_map').data()
    code = elf.get_section_by_name('kprobe/trusted').data()
cursor = 10
def uleb():
    global cursor
    value, shift = 0, 0
    while True:
        byte = map_bytes[cursor]
        cursor += 1
        value |= (byte & 127) << shift
        if byte < 128:
            return value
        shift += 7
count = uleb()
end, heads = 0, []
for _ in range(count):
    number, delta, size, flags = uleb(), uleb(), uleb(), uleb()
    start = end + delta
    end = start + size
    if start <= 17142 * 8 < end:
        heads.append(dict(block=number, start=start // 8, end=end // 8, flags=flags))
report = dict(request='post-JJoagQ', measured_source_commit='8a2ee35673a7b56c1337fbb1bb629add66feea7c',
              comparison=same, retained_head=heads, objects=[])
original = Path(evidence['mir']).read_text().split('\n---\n')
for obj in evidence['objects']:
    slot = obj['original_slot']
    refs = obj['references']
    summary = {k: obj[k] for k in ('slot', 'original_slot', 'offset', 'size', 'original_declaration',
                                  'existing_size_eligible', 'reference_count', 'existing_lifetime_exclusions',
                                  'address_taken_references', 'mapping_basis')}
    summary['opcode_counts'] = dict(Counter(re.sub(r'^.*?= ', '', r['instruction']).split()[0] for r in refs))
    summary['address_escapes'] = bool(obj['address_taken_references'])
    summary['existing_pass_supports_object'] = obj['existing_size_eligible'] and not obj['existing_lifetime_exclusions']
    if not same.startswith('same '):
        summary['head_analysis'] = 'B differs; retained instruction coordinates are not assigned to this MIR'
        report['objects'].append(summary)
        continue
    document = original[obj['document']]
    blocks = shaping.machine_blocks(document.split('body:             |', 1)[1])
    dense = list(blocks)
    for head in heads:
        root = dense[head['block']]
        summary['head_original_block'] = root
        todo, seen, first, reads, exits = [(root, 0)], set(), [], [], []
        while todo:
            n, initialized = todo.pop()
            if (n, initialized) in seen:
                continue
            seen.add((n, initialized))
            mask = initialized
            for index, line in enumerate(blocks[n]['lines']):
                if not re.search(r'%stack\.' + str(slot) + r'\b', line):
                    continue
                match = re.search(r'\b(STD|STW32|STD_imm|STW_imm|LDD|LDW32)\b.*%stack\.' + str(slot) + r', ([04])', line)
                if not match:
                    reads.append(dict(block=n, index=index, instruction=line, reason='unclassified access'))
                    break
                op, offset = match[1], int(match[2])
                width = 8 if op in ('STD', 'STD_imm', 'LDD') else 4
                accessed = ((1 << width) - 1) << offset
                if op.startswith('LD') and accessed & ~mask:
                    reads.append(dict(block=n, index=index, instruction=line, reason='read before complete write'))
                    break
                if op.startswith('ST'):
                    mask |= accessed
                    if mask == (1 << obj['size']) - 1:
                        first.append(dict(block=n, index=index, instruction=line))
                        break
            else:
                successors = blocks[n]['successors']
                if not successors:
                    exits.append(n)
                todo.extend((successor, mask) for successor in successors)
        summary['head_analysis'] = dict(visited_states=len(seen), full_overwrite_boundaries=first,
                                        read_before_write=reads, exit_without_complete_write=exits,
                                        all_paths_write_before_read=not reads,
                                        call_effect_basis='No address-forming MIR references means helper arguments cannot address this private cell' if not summary['address_escapes'] else 'Address-forming references require call argument analysis')
    report['objects'].append(summary)
(R / 'mapped-lifetime-evidence.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps({k: v for k, v in report.items() if k != 'objects'}))
for obj in report['objects']:
    print(json.dumps({k: v for k, v in obj.items() if k not in ('head_analysis', 'original_declaration', 'existing_lifetime_exclusions', 'address_taken_references')}))
