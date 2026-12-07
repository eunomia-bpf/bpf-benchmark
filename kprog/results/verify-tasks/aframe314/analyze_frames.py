from pathlib import Path
from collections import Counter, defaultdict
from bisect import bisect_right
import re, json, struct, hashlib
from elftools.elf.elffile import ELFFile
R = Path('/workspaces/kprog-raw/aframe314')
key = (R / 'requests.tsv').read_text().strip().split('\t')
key = key[0] + '-' + key[2]

def frames(path):
    out = []
    objects = []
    for line in path.read_text().splitlines():
        m = re.match('object=(\\d+) (allocation=(.*?)|kind=(\\w+)) bytes=(\\d+) offset=(-?\\d+)', line)
        if m:
            i, _, name, kind, size, off = m.groups()
            objects.append(dict(id=int(i), kind=kind or 'allocation', name=name, bytes=int(size), offset=int(off)))
        m = re.match('function=(\\S+) final_stack_bytes=(\\d+)', line)
        if m:
            name, size = m.groups()
            record = dict(function=name, bytes=int(size), objects=objects)
            for kind in ('allocation', 'spill'):
                record[kind] = sum((x['bytes'] for x in objects if x['kind'] == kind))
            record['padding'] = int(size) - sum((x['bytes'] for x in objects))
            out.append(record)
            objects = []
    pass
    return out

def instructions(path, fs):
    with path.open('rb') as f:
        elf = ELFFile(f)
        data = elf.get_section_by_name('.BTF').data()
        _, _, _, hlen, toff, tlen, soff, slen = struct.unpack_from('<HBBIIIII', data)
        strings = data[hlen + soff:hlen + soff + slen]

        def string(n):
            return strings[n:strings.index(b'\x00', n)].decode(errors='replace')
        ext = elf.get_section_by_name('.BTF.ext').data()
        hdr = struct.unpack_from('<I', ext, 4)[0]
        off, length = struct.unpack_from('<II', ext, 16)
        pos = hdr + off
        end = pos + length
        recsize = struct.unpack_from('<I', ext, pos)[0]
        pos += 4
        lines = {}
        while pos < end:
            sec, n = struct.unpack_from('<II', ext, pos)
            pos += 8
            rows = []
            for _ in range(n):
                insn, file, src, lc = struct.unpack_from('<IIII', ext, pos)
                pos += recsize
                rows.append(dict(byte_offset=insn, file=string(file), source=string(src), line=lc >> 10, column=lc & 1023))
            lines[string(sec)] = sorted(rows, key=lambda x: x['byte_offset'])
        report = []
        for sec in elf.iter_sections():
            if not sec['sh_flags'] & 4 or not sec.data():
                continue
            raw = sec.data()
            ls = lines.get(sec.name, [])
            indices = [x['byte_offset'] for x in ls]
            accesses = []
            for off in range(0, len(raw), 8):
                code, regs, disp, imm = struct.unpack_from('<BBhi', raw, off)
                dst = regs & 15
                src = regs >> 4
                cl = code & 7
                if not (cl == 1 and src == 10 or (cl in (2, 3) and dst == 10)):
                    continue
                a = dict(instruction=off // 8, offset=disp, opcode=hex(code))
                idx = bisect_right(indices, off) - 1
                if idx >= 0:
                    a['line_info'] = ls[idx]
                accesses.append(a)
            beyond = [x for x in accesses if x['offset'] < -512]
            frame = next((x for x in fs if (sec.name == '.text') == ('.native_region' in x['function'])), None)
            if frame:
                for obj in frame['objects']:
                    hits = [x for x in accesses if obj['offset'] <= x['offset'] < obj['offset'] + obj['bytes']]
                    obj['direct_accesses'] = len(hits)
                    obj['first_access'] = hits[0] if hits else None
                    obj['source_signatures'] = sorted(set((x['line_info']['source'] for x in hits if 'line_info' in x)))
            report.append(dict(section=sec.name, instructions=len(raw) // 8, minimum_stack_offset=min((x['offset'] for x in accesses), default=0), frame_accesses_beyond_512=len(beyond), first_frame_access_beyond_512=beyond[0] if beyond else None))
    return dict(object=str(path), sha256=hashlib.sha256(path.read_bytes()).hexdigest(), sections=report)
old = frames(Path('/workspaces/kprog-raw/aframe311/new-frames.log'))
new = frames(Path('/workspaces/kprog-raw/aframe313/new-frames.log'))
old_ins = instructions(Path('/workspaces/kprog-raw/aframe311/generated') / key / 'trusted_arm64.bpf.o', old)
new_ins = instructions(Path('/workspaces/kprog-raw/aframe313/generated') / key / 'trusted_arm64.bpf.o', new)
changes = []
for before, after in zip(old, new):

    def hist(f):
        return dict(Counter((str(x['bytes']) for x in f['objects'] if x['kind'] == 'spill')))

    def signature(x):
        return (x['bytes'], tuple(x['source_signatures']))
    oldslots = [x for x in before['objects'] if x['kind'] == 'spill']
    newslots = [x for x in after['objects'] if x['kind'] == 'spill']
    oldset = Counter((signature(x) for x in oldslots))
    newset = Counter((signature(x) for x in newslots))

    def unmatched(slots, counts):
        counts = counts.copy()
        result = []
        for x in slots:
            sig = signature(x)
            if counts[sig]:
                result.append(x)
                counts[sig] -= 1
        return result
    changes.append(dict(function=before['function'], before={k: before[k] for k in ('bytes', 'allocation', 'spill', 'padding')}, after={k: after[k] for k in ('bytes', 'allocation', 'spill', 'padding')}, spill_sizes_before=hist(before), spill_sizes_after=hist(after), old_slots_without_matching_source_signature=unmatched(oldslots, oldset - newset), new_slots_without_matching_source_signature=unmatched(newslots, newset - oldset)))
for name, value in [('frame-objects-before.json', old), ('frame-objects.json', new), ('frame-instructions-before.json', old_ins), ('frame-instructions.json', new_ins), ('frame-object-comparison.json', changes)]:
    (R / name).write_text(json.dumps(value, indent=2) + '\n')
for change in changes:
    print(change['function'], change['before'], '->', change['after'], 'spill sizes', change['spill_sizes_before'], '->', change['spill_sizes_after'])
