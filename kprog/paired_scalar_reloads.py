"""Recover equal private scalar snapshots using a forward must analysis."""
import re
from collections import deque


def recover_paired_scalar_reloads(document, machine_blocks, *, module_documents):
    """Read a paired full-width spill when every reaching path keeps equality.

    The compiler-owned scalar array must have only canonical direct accesses.
    Its address never escapes. A pair stores one register to an array word and
    then to a private spill; reloading that spill and truncating to low32 has
    exactly the value of the array's LDW32, including all high tag bits.
    """
    head, body = document.split('body:             |', 1)
    symbol = '@__kprog_scalar_spills'
    if symbol not in body:
        return document, []
    if not any(re.search(re.escape(symbol) + r' = internal global ', part.split('body:             |', 1)[0])
               for part in module_documents):
        return document, []
    if any(symbol in other.split('body:             |', 1)[1]
           for other in module_documents
           if other != document and 'body:             |' in other):
        return document, []
    blocks = machine_blocks(body)
    accesses, stack_writes = {}, {}
    root = re.compile(r'    \$r(\d+) = LD_imm64 ' + symbol + r'$')
    access = re.compile(
        r'    (?:(STW32|STD) (?:killed )?\$[rw](\d+), (?:killed )?\$r(\d+), (\d+)'
        r'|\$[rw](\d+) = (LDW32|LDD) killed \$r(\d+), (\d+))'
        r'(?:, debug-location !\d+)?(?: :: .*)?$')
    spill = re.compile(r'    STD (?:killed )?\$r(\d+), %stack\.(\d+), 0$')
    candidates = set()
    for n, block in blocks.items():
        lines = block['lines']
        for i, line in enumerate(lines):
            # Any noncanonical root use prevents reasoning about aliases.
            if symbol in line:
                m = root.fullmatch(line)
                a = access.fullmatch(lines[i+1]) if i+1 < len(lines) else None
                if not m or not a or int(a[3] or a[7]) != int(m[1]):
                    return document, []
                if a[1] and (int(a[2]) == int(m[1]) or
                             'killed $r'+m[1]+',' not in lines[i+1]):
                    return document, []
                if a[5] and int(a[5]) != int(m[1]):
                    return document, []
                offset = int(a[4] or a[8])
                width = 4 if (a[1] or a[6]) in ('STW32', 'LDW32') else 8
                accesses[n, i+1] = (a, offset, width)
                if a[1] == 'STW32' and i+2 < len(lines):
                    s = spill.fullmatch(lines[i+2])
                    if s and int(s[1]) == int(a[2]):
                        candidates.add((offset, int(s[2])))
            slots = set(map(int, re.findall(r'%stack\.(\d+)', line)))
            if slots and not re.match(r'    (?:dead )?\$[rw]\d+ = (?:LDD|LDW32|LDB32|LDH32) %stack\.', line):
                # Includes address materialization and partial/unknown writes.
                stack_writes[n, i] = slots
    if not candidates:
        return document, []
    parents = {n: set() for n in blocks}
    for n, block in blocks.items():
        for successor in block['successors']:
            parents[successor].add(n)
    entry = next(iter(blocks))
    reachable, queue = set(), [entry]
    while queue:
        n = queue.pop()
        if n in reachable:
            continue
        reachable.add(n)
        queue.extend(blocks[n]['successors'])
    # Address-taken spills cannot serve as independent private snapshots.
    for n, block in blocks.items():
        for i, line in enumerate(block['lines']):
            for offset, slot in list(candidates):
                if slot not in stack_writes.get((n, i), ()):
                    continue
                if not re.match(r'    ST\w+ .*%stack\.' + str(slot) + r', \d+', line):
                    candidates.discard((offset, slot))
    def transfer(n, incoming, replacements=None):
        state = set(incoming)
        lines = blocks[n]['lines']
        for i, line in enumerate(lines):
            a = accesses.get((n, i))
            if a:
                match, offset, width = a
                if match[1]:
                    state = {p for p in state if not (p[0] < offset+width and offset < p[0]+4)}
                elif match[6] == 'LDW32' and replacements is not None:
                    slots = sorted(slot for off, slot in state if off == offset)
                    if slots:
                        replacements[n, i] = (int(match[5]), slots[0], offset)
            written = stack_writes.get((n, i), ())
            state = {p for p in state if p[1] not in written}
            s = spill.fullmatch(line)
            previous = accesses.get((n, i-1))
            if s and previous:
                match, offset, _ = previous
                pair = (offset, int(s[2]))
                if pair in candidates and match[1] == 'STW32' and int(match[2]) == int(s[1]):
                    state.add(pair)
        return state
    outgoing = {n: set(candidates) for n in reachable}
    queue = deque(reachable)
    queued = set(queue)
    while queue:
        n = queue.popleft()
        queued.remove(n)
        ps = parents[n] & reachable
        incoming = set.intersection(*(outgoing[p] for p in ps)) if ps and n != entry else set()
        new = transfer(n, incoming)
        if new != outgoing[n]:
            outgoing[n] = new
            for successor in blocks[n]['successors']:
                if successor in reachable and successor not in queued:
                    queue.append(successor)
                    queued.add(successor)
    replacements = {}
    for n in reachable:
        ps = parents[n] & reachable
        incoming = set.intersection(*(outgoing[p] for p in ps)) if ps and n != entry else set()
        transfer(n, incoming, replacements)
    if not replacements:
        return document, []
    rows, output = [], []
    current = None
    pos = -1
    for line in body.splitlines():
        label = re.match(r'  bb\.(\d+)[^:]*:', line)
        if label:
            current, pos = int(label[1]), -1
        else:
            pos += 1
        if (current, pos+1) in replacements:
            continue
        if (current, pos) in replacements:
            reg, slot, offset = replacements[current, pos]
            output.extend([f'    $r{reg} = LDD %stack.{slot}, 0',
                           f'    $w{reg} = MOV_rr_32 $w{reg}'])
            rows.append(dict(block=current, map_offset=offset, spill=slot, register=reg))
        else:
            output.append(line)
    return head + 'body:             |' + '\n'.join(output) + '\n', rows
