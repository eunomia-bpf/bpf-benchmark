from pathlib import Path
p=Path('/var/tmp/kprog-worktrees/kprog-atetframe27/kprog/verifier_shaping.py')
s=p.read_text();a=s.index('def recompute_frame_values');b=s.index('\ndef reuse_frame_storage',a)
f=r'''def recompute_frame_values(document):
    """Rematerialize private spill reads using width-preserving dataflow facts."""
    head, body = document.split('body:             |', 1)
    body = re.sub(r'(%stack\.\d+)\.[-\w.]+', r'\1', body)
    declarations = {int(m[1]): m[0] for m in re.finditer(
        r'^  - \{ id: (\d+),[^\n]*type: (?:default|spill-slot), offset: 0, size: 8, alignment: 8,[^\n]*\n(?:[^\n]*\n)*?[^\n]*\}\n', head, re.M)}
    access = re.compile(r'\s*(?:(STD|STW32) (?:killed )?\$([rw]\d+), %stack\.(\d+), 0|(STD_imm|STW_imm) (-?\d+), %stack\.(\d+), 0|(?:dead )?\$([rw]\d+) = (LDD|LDW32) %stack\.(\d+), 0)(?:, implicit-def \$r\d+)?(?:, debug-location !\d+)?(?: :: .*)?')
    def parse(line):
        m = access.fullmatch(line)
        if not m:
            return None
        if m[1]:
            return 'store', int(m[3]), m[2], 8 if m[1] == 'STD' else 4, None
        if m[4]:
            return 'store', int(m[6]), None, 8 if m[4] == 'STD_imm' else 4, int(m[5])
        return 'load', int(m[9]), m[7], 8 if m[8] == 'LDD' else 4, None
    eligible = set(declarations)
    for line in body.splitlines():
        refs = set(map(int, re.findall(r'%stack\.(\d+)', line)))
        if refs and (not parse(line) or 'volatile' in line):
            eligible -= refs
    blocks = machine_blocks(body)
    parents = {n: set() for n in blocks}
    for n, block in blocks.items():
        for target in block['successors']:
            parents[target].add(n)
    def narrow(value, width):
        if value is None or value[2] < width:
            return None
        root, delta, _ = value
        if root is None:
            delta &= (1 << (8 * width)) - 1
            if width == 8 and delta >= 1 << 63:
                delta -= 1 << 64
        return root, delta, width
    def transfer(number, incoming, replacements=None):
        state, registers = map(dict, incoming)
        for index, line in enumerate(blocks[number]['lines']):
            item = parse(line)
            if item:
                kind, slot, reg, width, immediate = item
                key = 'r' + reg[1:] if reg else None
                if kind == 'load':
                    value = narrow(state.get(slot), width) if slot in eligible else None
                    if value is None and slot in eligible:
                        value = (slot, 0, width)
                    if value and value[0] != slot and replacements is not None:
                        replacements[number, index] = value
                    registers.pop(key, None)
                    if value:
                        registers[key] = value
                else:
                    value = narrow(registers.get(key), width) if reg else (None, immediate, width)
                    state = {k: v for k, v in state.items() if k != slot and v[0] != slot}
                    registers = {k: v for k, v in registers.items() if v[0] != slot}
                    if slot in eligible and value and value[0] != slot:
                        state[slot] = value
                continue
            move = re.match(r'\s*\$([rw]\d+) = MOV_rr(?:_32)? (?:killed )?\$([rw]\d+)(?:,|$)', line)
            constant = re.match(r'\s*\$([rw]\d+) = MOV_ri(?:_32)? (-?\d+)(?:,|$)', line)
            affine = re.match(r'\s*\$([rw]\d+) = (ADD|SUB)_ri(?:_32)? (?:killed )?\$([rw]\d+), (-?\d+)(?:,|$)', line)
            m = move or constant or affine
            value = None
            if m:
                width = 4 if m[1][0] == 'w' else 8
                if move:
                    value = narrow(registers.get('r' + move[2][1:]), width)
                elif constant:
                    value = narrow((None, int(constant[2]), width), width)
                else:
                    value = narrow(registers.get('r' + affine[3][1:]), width)
                    if value:
                        root, delta, _ = value
                        delta += int(affine[4]) * (1 if affine[2] == 'ADD' else -1)
                        value = (root, delta, width) if -(1 << 31) <= delta < (1 << 31) else None
            _, defined = register_effects(line)
            for reg in defined:
                registers.pop('r' + str(reg), None)
            if m and value:
                registers['r' + m[1][1:]] = value
            if re.search(r'\b(?:CALL|JAL|INLINEASM)\b', line):
                registers.clear()
        return state, registers
    after = {n: None for n in blocks}
    queue, queued = deque(blocks), set(blocks)
    entry = next(iter(blocks))
    def incoming(n):
        states = [after[p] for p in parents[n] if after[p] is not None]
        if n == entry or not states:
            return {}, {}
        return tuple({k: v for k, v in states[0][i].items()
                      if all(t[i].get(k) == v for t in states[1:])} for i in (0, 1))
    while queue:
        number = queue.popleft(); queued.remove(number)
        result = transfer(number, incoming(number))
        if result != after[number]:
            after[number] = result
            for target in set(blocks[number]['successors']) - queued:
                queue.append(target); queued.add(target)
    replacements = {}
    for number in blocks:
        transfer(number, incoming(number), replacements)
    if not replacements:
        return document, []
    for number, block in blocks.items():
        lines = []
        for index, line in enumerate(block['lines']):
            value = replacements.get((number, index))
            if value:
                _, slot, dest, width, _ = parse(line)
                source, delta, _ = value
                if source is None:
                    if width == 4:
                        delta &= (1 << 32) - 1
                        if delta >= 1 << 31:
                            delta -= 1 << 32
                    if not -(1 << 31) <= delta < (1 << 31):
                        lines.append(line); continue
                    line = f'    ${dest} = MOV_ri' + ('_32' if width == 4 else '') + f' {delta}'
                else:
                    line = re.sub(r'%stack\.' + str(slot) + r'\b', '%stack.' + str(source), line).replace('dead ', '', 1)
                    lines.append(line)
                    if delta:
                        lines.append(f'    ${dest} = ADD_ri' + ('_32' if width == 4 else '') + f' killed ${dest}, {delta}')
                    continue
            lines.append(line)
        block['lines'] = lines
    uses, kills = {}, {}
    for number, block in blocks.items():
        read, written = set(), set()
        for line in block['lines']:
            item = parse(line)
            if not item:
                read |= set(map(int, re.findall(r'%stack\.(\d+)', line))) - written
                continue
            kind, slot, _, width, _ = item
            if kind == 'load' and slot not in written:
                read.add(slot)
            elif kind == 'store' and width == 8:
                written.add(slot)
        uses[number], kills[number] = read, written
    live = {n: set() for n in blocks}
    queue, queued = deque(blocks), set(blocks)
    while queue:
        number = queue.popleft(); queued.remove(number)
        outgoing = set().union(*(live[t] for t in blocks[number]['successors']))
        value = uses[number] | (outgoing - kills[number])
        if value != live[number]:
            live[number] = value
            for parent in parents[number] - queued:
                queue.append(parent); queued.add(parent)
    removed = []
    for number, block in blocks.items():
        current = set().union(*(live[t] for t in block['successors']))
        lines = []
        for line in reversed(block['lines']):
            item = parse(line)
            if item:
                kind, slot, _, width, _ = item
                
                if kind == 'load':
                    current.add(slot)
                else:
                    if slot in eligible and slot not in current:
                        removed.append(slot); continue
                    if width == 8:
                        current.discard(slot)
            else:
                current |= set(map(int, re.findall(r'%stack\.(\d+)', line)))
            lines.append(line)
        block['lines'] = list(reversed(lines))
    body = '\n'.join(b['label'] + '\n' + '\n'.join(b['lines']) for b in blocks.values()) + '\n'
    remaining = set(map(int, re.findall(r'%stack\.(\d+)', body)))
    deleted = sorted(set(removed) - remaining)
    for slot in deleted:
        head = head.replace(declarations[slot], '', 1)
    return head + 'body:             |\n' + body, [dict(reads=len(replacements), stores=len(removed), slots=deleted)]

'''
p.write_text(s[:a]+f+s[b:])
print('width and join candidate installed',len(f.splitlines()),'lines')
