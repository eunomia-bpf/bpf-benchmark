"""Place direct private machine-frame value webs by byte interference."""
from collections import deque
import re

from verifier_shaping import machine_blocks


def pack_frame_webs(document):
    original_document = document
    widened = []
    head, body = document.split('body:             |', 1)
    declarations = {int(m[1]): m[0] for m in re.finditer(
        r'^  - \{ id: (\d+),[^\n]*type: (?:default|spill-slot), offset: 0, size: [1248], alignment: [1248],[^\n]*\n(?:[^\n]*\n)*?[^\n]*\}\n', head, re.M)}
    sizes = {s: int(re.search(r'size: (\d+)', d)[1]) for s, d in declarations.items()}
    blocks = machine_blocks(body)
    parents = {n: set() for n in blocks}
    events = {s: {} for s in declarations}
    eligible = set(declarations)
    # Frame addresses and aliases remain in their original cells.
    load = re.compile(r'= (LDD|LDW32|LDH32|LDB32) %stack\.(\d+), (\d+)(?:,|$)')
    store = re.compile(r'\b(STD|STW32|STH32|STB32|STD_imm|STW_imm|STH_imm|STB_imm) (?:killed )?(?:\$[rw]\d+|-?\d+), %stack\.(\d+), (\d+)(?:,|$)')
    widths = dict(LDD=8, LDW32=4, LDH32=2, LDB32=1,
                  STD=8, STW32=4, STH32=2, STB32=1,
                  STD_imm=8, STW_imm=4, STH_imm=2, STB_imm=1)
    for n, block in blocks.items():
        for target in block['successors']:
            parents[target].add(n)
        for i, line in enumerate(block['lines']):
            code = line.split(' :: ', 1)[0]
            refs = set(map(int, re.findall(r'%stack\.(\d+)', code)))
            if not refs:
                continue
            match = load.search(code) or store.search(code)
            if not match:
                eligible -= refs
                continue
            op, slot, off = match.groups()
            slot, off = int(slot), int(off)
            if refs != {slot} or slot not in sizes or off + widths[op] > sizes[slot]:
                eligible -= refs
                continue
            events[slot].setdefault(n, []).append((i, op.startswith('ST'), off, widths[op]))
    recipes = frame_address_recipes(blocks)
    rematerialized = 0
    removed_slots = set()
    entry = next(iter(blocks))
    rewritten = {}
    webs = []
    reports = []
    for slot in sorted(eligible):
        ops = events[slot]
        if not ops:
            continue
        definitions = {(n, i): k + 1 for k, (n, i) in enumerate(
            (n, i) for n, seq in ops.items() for i, st, _, _ in seq if st)}
        roots = list(range(len(definitions) + 1))
        def root(k):
            while roots[k] != k:
                roots[k] = roots[roots[k]]
                k = roots[k]
            return k
        def merge(mask):
            first = None
            while mask:
                bit = mask & -mask
                mask -= bit
                k = root(bit.bit_length() - 1)
                if first is None:
                    first = k
                else:
                    roots[k] = root(first)
            return first
        reads = {}
        valid = True
        local_only = False
        if len(ops) == 1:
            n0, seq0 = next(iter(ops.items()))
            state = [1] * sizes[slot]
            all_killed = True
            for i, st, off, width in seq0:
                if st:
                    state[off:off + width] = [1 << definitions[n0, i]] * width
                else:
                    mask = 0
                    for value in state[off:off + width]:
                        mask |= value
                    if not mask or mask & 1:
                        all_killed = False
                        break
                    reads[n0, i] = merge(mask)
            if all_killed:
                local_only = True
            else:
                reads.clear()
                roots = list(range(len(definitions) + 1))
        if not local_only:
            sz = sizes[slot]
            full_width = all(off == 0 and width == sz for seq in ops.values() for _, _, off, width in seq)
            if full_width:
                # Single-int reaching definitions: 10-20x faster than per-byte tuple zip.
                outgoing = dict.fromkeys(blocks, 0)
                last_def = {}
                for n, seq in ops.items():
                    ld = 0
                    for i, st, _off, _width in seq:
                        if st:
                            ld = 1 << definitions[n, i]
                    if ld:
                        last_def[n] = ld
                roots_set = {n for n in blocks if n == entry or not parents[n]}
                queue = deque(n for n in blocks if n in roots_set or n in last_def)
                queued = set(queue)
                while queue:
                    n = queue.popleft()
                    queued.remove(n)
                    ld = last_def.get(n)
                    if ld:
                        val = ld
                    else:
                        val = 1 if n in roots_set else 0
                        for p in parents[n]:
                            val |= outgoing[p]
                    if val != outgoing[n]:
                        outgoing[n] = val
                        for target in blocks[n]['successors']:
                            if target not in queued:
                                queue.append(target)
                                queued.add(target)
                for n, seq in ops.items():
                    val = 1 if n in roots_set else 0
                    for p in parents[n]:
                        val |= outgoing[p]
                    for i, st, _off, _width in seq:
                        if st:
                            val = 1 << definitions[n, i]
                        else:
                            if not val or val & 1:
                                valid = False
                                break
                            reads[n, i] = merge(val)
            else:
                zero = (0,) * sz
                unknown = (1,) * sz
                outgoing = dict.fromkeys(blocks, zero)
                roots_set = {n for n in blocks if n == entry or not parents[n]}
                queue = deque(n for n in blocks if n in roots_set or n in ops)
                queued = set(queue)
                def incoming(n):
                    value = list(unknown if n in roots_set else zero)
                    for p in parents[n]:
                        value = [a | b for a, b in zip(value, outgoing[p])]
                    return value
                while queue:
                    n = queue.popleft()
                    queued.remove(n)
                    state = incoming(n)
                    for i, st, off, width in ops.get(n, []):
                        if st:
                            state[off:off + width] = [1 << definitions[n, i]] * width
                    value = tuple(state)
                    if value != outgoing[n]:
                        outgoing[n] = value
                        for target in blocks[n]['successors']:
                            if target not in queued:
                                queue.append(target)
                                queued.add(target)
                for n, seq in ops.items():
                    state = incoming(n)
                    for i, st, off, width in seq:
                        if st:
                            state[off:off + width] = [1 << definitions[n, i]] * width
                        else:
                            mask = 0
                            for value in state[off:off + width]:
                                mask |= value
                            if not mask or mask & 1:
                                valid = False
                                break
                            reads[n, i] = merge(mask)
        if not valid:
            continue
        groups = {}
        for n, seq in ops.items():
            for i, st, off, width in seq:
                k = root(definitions[n, i] if st else reads[n, i])
                groups.setdefault(k, []).append((n, i, st, off, width))
        kept_groups = 0
        for group in groups.values():
            stores = [recipes.get((n, i)) for n, i, st, _, _ in group if st]
            if (stores and stores[0] is not None and all(r == stores[0] for r in stores)
                    and all(off == 0 and width == group[0][4] and width in (4, 8) and
                            'volatile' not in blocks[n]['lines'][i] for n, i, st, off, width in group)):
                for n, i, st, _, _ in group:
                    line = blocks[n]['lines'][i]
                    if st:
                        blocks[n]['lines'][i] = ''
                    else:
                        dest = re.search(r'\$([rw]\d+) = (?:LDD|LDW32)', line)[1]
                        blocks[n]['lines'][i] = '\n'.join('    $' + dest + ' = ' +
                            op.format(reg='$' + dest) for op in stores[0])
                rematerialized += 1
                continue
            values = private_tag_values(blocks, parents, slot, group)
            if (values and len(values) > 1) or private_word_sources_zero_extended(blocks, parents, group):
                for n, i, st, off, width in group:
                    line = blocks[n]['lines'][i].split(' :: ', 1)[0]
                    line = re.sub(r'\$w(\d+)', r'$r\1', line)
                    line = line.replace('STW32', 'STD').replace('LDW32', 'LDD')
                    line = re.sub(r'%stack\.' + str(slot) + r', \d+',
                                  f'%stack.{slot}, 0', line)
                    blocks[n]['lines'][i] = line
                group = [(n, i, st, 0, 8) for n, i, st, _, _ in group]
                widened.append(dict(slot=slot, values=sorted(values) if values else None))
            kept_groups += 1
            low = min(v[3] for v in group)
            high = max(v[3] + v[4] for v in group)
            alignment = max(v[4] for v in group)
            # Retain the original byte coordinate inside any multiwidth web.
            low = low // alignment * alignment
            web = len(webs)
            webs.append(dict(slot=slot, size=high - low, alignment=alignment, low=low))
            for n, i, st, off, width in group:
                rewritten[n, i] = (web, st, off - low, width)
        if not kept_groups:
            removed_slots.add(slot)
        reports.append(dict(slot=slot, webs=kept_groups))
    for slot in removed_slots:
        head = head.replace(declarations[slot], '', 1)
    if rematerialized:
        body = '\n'.join(b['label'] + '\n' + '\n'.join(b['lines']) for b in blocks.values())
        document = head + 'body:             |\n' + body + '\n' 
    if not webs:
        return document, dict(rematerialized=rematerialized, widened=widened)
    count = 0
    for w in webs:
        w['byte_start'] = count
        count += w['size']
    partial = [False] * len(webs)
    for w, _st, off, width in rewritten.values():
        if off != 0 or width != webs[w]['size']:
            partial[w] = True
    unit_start = []
    unit_owner = []
    unit_weight = []
    for w, data in enumerate(webs):
        unit_start.append(len(unit_owner))
        if partial[w]:
            unit_owner.extend([w] * data['size'])
            unit_weight.extend([1] * data['size'])
        else:
            unit_owner.append(w)
            unit_weight.append(data['size'])
    effects, uses, kills = {}, {}, {}
    for n, block in blocks.items():
        seq = []
        used = set()
        written = set()
        for i in range(len(block['lines'])):
            entry_rw = rewritten.get((n, i))
            if entry_rw is None:
                continue
            w, st, off, width = entry_rw
            if partial[w]:
                u0 = unit_start[w] + off
                units = tuple(range(u0, u0 + width))
            else:
                units = (unit_start[w],)
            seq.append((w, st, units))
            if st:
                written.update(units)
            else:
                for u in units:
                    if u not in written:
                        used.add(u)
        if seq:
            effects[n] = seq
        if used:
            uses[n] = used
        if written:
            kills[n] = written
    empty_set = frozenset()
    before = dict.fromkeys(blocks, empty_set)
    queue = deque(reversed(list(blocks)))
    queued = set(queue)
    while queue:
        n = queue.popleft()
        queued.remove(n)
        live = set()
        for target in blocks[n]['successors']:
            b = before[target]
            if b:
                live.update(b)
        k = kills.get(n)
        if k and live:
            live.difference_update(k)
        u = uses.get(n)
        if u:
            live.update(u)
        if live != before[n]:
            before[n] = frozenset(live) if live else empty_set
            for p in parents[n] - queued:
                queue.append(p)
                queued.add(p)
    # Project byte liveness to the placement web. Every write interferes with
    # all live webs, including a dead store that still writes its destination.
    neighbors = [set() for _ in range(len(webs))]
    peak = 0
    for n, seq in effects.items():
        live = set()
        for target in blocks[n]['successors']:
            b = before[target]
            if b:
                live.update(b)
        cur_bytes = sum(unit_weight[u] for u in live)
        for w, st, units in reversed(seq):
            added = 0
            for u in units:
                if u not in live:
                    added += unit_weight[u]
            if cur_bytes + added > peak:
                peak = cur_bytes + added
            others = {unit_owner[u] for u in live}
            others.discard(w)
            if others:
                neighbors[w].update(others)
                for other in others:
                    neighbors[other].add(w)
            if st:
                for u in units:
                    if u in live:
                        live.remove(u)
                        cur_bytes -= unit_weight[u]
            else:
                for u in units:
                    if u not in live:
                        live.add(u)
                        cur_bytes += unit_weight[u]
            if cur_bytes > peak:
                peak = cur_bytes
    from verifier_shaping import register_effects
    from scalar_payload_layout import low_byte_discriminator_loads
    disc_lines = low_byte_discriminator_loads(body, machine_blocks, register_effects)
    if disc_lines:
        line_to_ni = {}
        cur_b, pos_b = None, 0
        for idx_l, raw_l in enumerate(body.splitlines()):
            ml = re.match(r'  bb\.(\d+)[^:]*:', raw_l)
            if ml:
                cur_b, pos_b = int(ml[1]), 0
            elif cur_b is not None:
                line_to_ni[idx_l] = (cur_b, pos_b)
                pos_b += 1
        disc_webs = set()
        for idx_l in disc_lines:
            ni = line_to_ni.get(idx_l)
            if ni in rewritten and not rewritten[ni][1]:
                disc_webs.add(rewritten[ni][0])
        for w in disc_webs:
            if webs[w]['size'] < 8:
                webs[w]['size'] = 8
                webs[w]['alignment'] = 8
    extent, positions = place_frame_webs(webs, neighbors)
    selected = {w['slot'] for w in webs}
    if (extent + 7) // 8 * 8 >= sum(sizes[s] for s in selected):
        return original_document if widened else document, dict(web_count=len(webs), extent=extent, live_bytes=peak, rematerialized=rematerialized, widened=widened, unchanged=True)
    # One aggregate frame preserves each typed access's required alignment.
    first = max(map(int, re.findall(r'^  - \{ id: (\d+),', head, re.M))) + 1
    template = declarations[webs[0]['slot']]
    aggregate = re.sub(r'id: \d+,', f'id: {first},', template, count=1)
    aggregate = re.sub(r'type: (?:default|spill-slot)', 'type: default', aggregate)
    aggregate = re.sub(r'size: \d+, alignment: \d+,', f'size: {(extent+7)//8*8}, alignment: 8,', aggregate)
    selected = {w['slot'] for w in webs}
    for s in selected:
        head = head.replace(declarations[s], '', 1)
    # Keep address-taken objects disjoint while using otherwise unused tail
    # padding. Their addresses and every direct access move by the same offset.
    padding_end = (extent + 7) // 8 * 8
    embedded = []
    for slot in sorted(set(declarations) - selected - removed_slots):
        alignment = int(re.search(r'alignment: (\d+)', declarations[slot])[1])
        offset = (extent + alignment - 1) // alignment * alignment
        if offset + sizes[slot] > padding_end:
            continue
        changes = {}
        valid = True
        for n, block in blocks.items():
            for i, line in enumerate(block['lines']):
                code = line.split(' :: ', 1)[0]
                if not re.search(r'%stack\.' + str(slot) + r'\b', code):
                    continue
                access = load.search(code) or store.search(code)
                address = re.fullmatch(
                    r'(\s*)(\$r\d+) = MOV_rr %stack\.' + str(slot) +
                    r'(, debug-location !\d+)?', code)
                if (access and int(access[2]) == slot and
                        int(access[3]) + widths[access[1]] <= sizes[slot]):
                    changes[n, i] = re.sub(
                        r'%stack\.' + str(slot) + r', (\d+)',
                        lambda m: f'%stack.{first}, {offset + int(m[1])}', line)
                elif address:
                    indent, reg, debug = address.groups()
                    changes[n, i] = (
                        f'{indent}{reg} = MOV_rr %stack.{first}{debug or ""}\n'
                        f'{indent}{reg} = ADD_ri {reg}, {offset}{debug or ""}')
                else:
                    valid = False
                    break
            if not valid:
                break
        if not valid or not changes:
            continue
        for (n, i), line in changes.items():
            blocks[n]['lines'][i] = line
        head = head.replace(declarations[slot], '', 1)
        embedded.append(dict(slot=slot, offset=offset, size=sizes[slot]))
        extent = offset + sizes[slot]
    head = head.replace('stack:\n', 'stack:\n' + aggregate, 1)
    for (n, i), (w, st, off, width) in rewritten.items():
        blocks[n]['lines'][i] = re.sub(r'%stack\.\d+, \d+',
            f'%stack.{first}, {positions[w] + off}', blocks[n]['lines'][i])
    body = '\n'.join(b['label'] + '\n' + '\n'.join(b['lines']) for b in blocks.values())
    return head + 'body:             |\n' + body + '\n', dict(
        slots=reports, widened=widened, web_count=len(webs), extent=extent, live_bytes=peak, rematerialized=rematerialized, embedded=embedded,
        placement=[dict(**w, offset=positions[i]) for i, w in enumerate(webs)])


def place_frame_webs(webs, neighbors):
    """Color byte intervals using deterministic placement orders."""
    best = None
    for order_kind in range(6):
        order = sorted(range(len(webs)), key=lambda w: (
            (-webs[w]['alignment'], -len(neighbors[w]), w) if order_kind == 0 else
            (-len(neighbors[w]), -webs[w]['size'], w) if order_kind == 1 else
            (-len(neighbors[w]) * webs[w]['size'], -webs[w]['alignment'], w) if order_kind == 2 else
            (-webs[w]['size'], -len(neighbors[w]), -w) if order_kind == 3 else
            (-len(neighbors[w]), -webs[w]['size'], -w) if order_kind == 4 else
            (-webs[w]['alignment'], -len(neighbors[w]), -w)))
        positions, locations = {}, {}
        for w in order:
            nbrs = neighbors[w]
            forbidden = 0
            if nbrs:
                for (pos, width), members in locations.items():
                    if not nbrs.isdisjoint(members):
                        forbidden |= ((1 << width) - 1) << pos
            pos = 0
            mask = (1 << webs[w]['size']) - 1
            while forbidden & (mask << pos):
                pos += webs[w]['alignment']
            positions[w] = pos
            key = pos, webs[w]['size']
            s = locations.get(key)
            if s is None:
                locations[key] = {w}
            else:
                s.add(w)
        extent = max(positions[w] + webs[w]['size'] for w in positions)
        if best is None or extent < best[0]:
            best = extent, positions
    word_starts = sum(1 << i for i in range(0, 8192, 8))
    for weighted in (False, True):
        forbidden = [0] * len(webs)
        remaining = set(range(len(webs)))
        positions = {}
        while remaining:
            def priority(w):
                mask = forbidden[w]
                width = webs[w]['size']
                if width == 8:
                    # Saturation counts unavailable aligned words, rather than
                    # separately counting every byte of a narrow neighbor.
                    for shift in (1, 2, 4):
                        mask |= mask >> shift
                    mask &= word_starts
                return (mask.bit_count() + (width if weighted else 0),
                        len(neighbors[w]), width, -w)
            w = max(remaining, key=priority)
            remaining.remove(w)
            pos = 0
            mask = (1 << webs[w]['size']) - 1
            while forbidden[w] & (mask << pos):
                pos += webs[w]['alignment']
            positions[w] = pos
            mask <<= pos
            for other in neighbors[w]:
                if other in remaining:
                    forbidden[other] |= mask
        extent = max(positions[w] + webs[w]['size'] for w in positions)
        if extent < best[0]:
            best = extent, positions
    return best


def frame_address_recipes(blocks):
    """Track pure constant and global-address expressions within a block."""
    stores = {}
    for n, block in blocks.items():
        values = {}
        for i, line in enumerate(block['lines']):
            code = line.split(' :: ', 1)[0]
            store = re.search(r'\b(?:STD|STW32) (?:killed )?(\$[rw]\d+), %stack\.\d+, 0(?:,|$)', code)
            if store and store[1] in values:
                stores[n, i] = values[store[1]]
            assign = re.search(r'(\$[rw]\d+) = (.*)', code)
            recipe = None
            if assign:
                op = assign[2].split(', debug-location', 1)[0]
                if (re.fullmatch(r'LD_imm64 @[A-Za-z_.$][A-Za-z_0-9.$]*', op)
                        or re.fullmatch(r'(?:LD_imm64|MOV_ri) -?\d+', op)):
                    recipe = (op,)
                elif (add := re.fullmatch(r'ADD_ri (?:killed )?(\$r\d+), (-?\d+)', op)):
                    if add[1] in values:
                        recipe = values[add[1]] + ('ADD_ri {reg}, ' + add[2],)
                elif (move := re.fullmatch(r'MOV_rr (?:killed )?(\$r\d+)', op)):
                    recipe = values.get(move[1])
                elif re.fullmatch(r'MOV_ri_32 -?\d+', op):
                    recipe = (op,)
                elif (move := re.fullmatch(r'MOV_rr_32 (?:killed )?(\$w\d+)', op)):
                    recipe = values.get(move[1])
            # Every explicit, tied or implicit physical definition invalidates
            # both views of the register, including call-clobbered registers.
            defs = re.findall(r'(?:implicit-def (?:dead )?|def )(\$[rw]\d+)', code)
            lhs = re.search(r'(\$[rw]\d+) =', code)
            if lhs:
                defs.append(lhs[1])
            for reg in defs:
                values.pop('$r' + reg[2:], None)
                values.pop('$w' + reg[2:], None)
            if assign and recipe is not None:
                values[assign[1]] = recipe
    # A physical register can carry the same constant across several blocks
    # before its private spill. Follow its reaching definitions, including
    # copies, rather than requiring the immediate and spill in one block.
    parents = {n: [] for n in blocks}
    for n, block in blocks.items():
        for target in block['successors']:
            parents[target].append(n)
    cache = {}
    def word_recipe(n, end, reg):
        key = n, end, reg
        if key in cache:
            return cache[key]
        pending, seen, constants = [key], set(), set()
        valid = True
        while pending and valid:
            block, stop, register = pending.pop()
            state = block, stop, register
            if state in seen:
                continue
            seen.add(state)
            for i in range(stop - 1, -1, -1):
                code = blocks[block]['lines'][i].split(' :: ', 1)[0]
                defs = re.findall(r'(?:implicit-def (?:dead )?|def )(\$[rw]\d+)', code)
                lhs = re.search(r'(\$[rw]\d+) = (.*)', code)
                if lhs:
                    defs.append(lhs[1])
                if not any(d[2:] == register[2:] for d in defs):
                    continue
                op = lhs[2].split(', debug-location', 1)[0] if lhs else ''
                if lhs and lhs[1] == register and re.fullmatch(r'MOV_ri_32 -?\d+', op):
                    constants.add(op)
                elif (lhs and lhs[1] == register and
                      (move := re.fullmatch(r'(?:MOV_rr_32|COPY) (?:killed )?(\$w\d+)', op))):
                    pending.append((block, i, move[1]))
                else:
                    valid = False
                break
            else:
                if parents[block] and block != next(iter(blocks)):
                    pending.extend((p, len(blocks[p]['lines']), register) for p in parents[block])
                else:
                    valid = False
        recipe = (next(iter(constants)),) if valid and len(constants) == 1 else None
        cache[key] = recipe
        return recipe
    for n, block in blocks.items():
        for i, line in enumerate(block['lines']):
            store = re.search(r'\bSTW32 (?:killed )?(\$w\d+), %stack\.\d+, 0(?:,|$)',
                              line.split(' :: ', 1)[0])
            if store and (n, i) not in stores:
                recipe = word_recipe(n, i, store[1])
                if recipe is not None:
                    stores[n, i] = recipe
    return stores


def private_tag_values(blocks, parents, slot, group):
    """Prove a word value web has zero-extended small scalar sources."""
    if (not group or any(width != 4 or off != group[0][3] or
                        'volatile' in blocks[n]['lines'][i]
                        for n, i, st, off, width in group)):
        return None
    offset = group[0][3]
    stores = [(n, i, re.search(r'STW32 (?:killed )?(\$w\d+)',
                             blocks[n]['lines'][i]))
              for n, i, st, _, _ in group if st]
    if not stores or any(not reg for n, i, reg in stores):
        return None
    seeds = [(n, i, reg[1]) for n, i, reg in stores]
    pending = list(seeds)
    seen, constants = set(), set()
    while pending:
        n, end, reg = state = pending.pop()
        if state in seen:
            continue
        seen.add(state)
        for i in range(end - 1, -1, -1):
            code = blocks[n]['lines'][i].split(' :: ', 1)[0]
            lhs = re.search(r'(\$[rw]\d+) = (.*)', code)
            defs = re.findall(r'(?:implicit-def (?:dead )?|def )(\$[rw]\d+)', code)
            if lhs:
                defs.append(lhs[1])
            if not any(d[2:] == reg[2:] for d in defs):
                continue
            op = lhs[2].split(', debug-location', 1)[0] if lhs else ''
            immediate = re.fullmatch(r'(?:MOV_ri_32|MOV_ri|LD_imm64) (\d+)', op)
            # Implicit register uses carry source-liveness information. They
            # do not change the copied value; implicit definitions remain
            # visible to the clobber checks above and cannot match this form.
            move = re.fullmatch(
                r'(?:MOV_rr_32|MOV_rr|COPY) (?:killed )?(\$[rw]\d+)'
                r'(?:, implicit (?:killed )?\$[rw]\d+)*', op)
            load = re.fullmatch(r'LDW32 %stack\.(\d+), (\d+)', op)
            if immediate and int(immediate[1]) <= 255:
                constants.add(int(immediate[1]))
            elif move:
                pending.append((n, i, move[1]))
            elif (load and int(load[1]) == slot and int(load[2]) == offset
                  and any(b == n and j == i and not st for b, j, st, _, _ in group)):
                pending.extend(seeds)
            else:
                return None
            break
        else:
            if not parents[n] or n == next(iter(blocks)):
                return None
            pending.extend((p, len(blocks[p]['lines']), reg) for p in parents[n])
    return constants


def private_word_sources_zero_extended(blocks, parents, group):
    """Prove the high word of every source of a private word web is zero."""
    if not group or any(width != 4 or off != group[0][3] or
                        'volatile' in blocks[n]['lines'][i]
                        for n, i, st, off, width in group):
        return False
    pending = []
    for n, i, st, _, _ in group:
        if st:
            source = re.search(r'STW32 (?:killed )?(\$w\d+)', blocks[n]['lines'][i])
            if source is None:
                return False
            pending.append((n, i, source[1]))
    if not pending:
        return False
    seen = set()
    while pending:
        n, end, reg = state = pending.pop()
        if state in seen:
            continue
        seen.add(state)
        for i in range(end - 1, -1, -1):
            code = blocks[n]['lines'][i].split(' :: ', 1)[0]
            lhs = re.search(r'(\$[rw]\d+) = (.*)', code)
            defs = re.findall(r'(?:implicit-def (?:dead )?|def )(\$[rw]\d+)', code)
            if lhs:
                defs.append(lhs[1])
            if not any(d[2:] == reg[2:] for d in defs):
                continue
            # Real BPF ALU32 and load32 definitions clear the high 32 bits.
            # COPY is a machine pseudo and does not by itself establish this.
            op = lhs[2].split(', debug-location', 1)[0] if lhs else ''
            if (lhs and lhs[1].startswith('$w') and
                    re.match(r'(?:MOV_ri_32|MOV_rr_32|LDW32|LDH32|LDB32) ', op)):
                break
            move = re.fullmatch(
                r'(?:MOV_rr|COPY) (?:killed )?(\$[rw]\d+)'
                r'(?:, implicit (?:killed )?\$[rw]\d+)*', op)
            immediate = re.fullmatch(r'(?:MOV_ri|LD_imm64) (\d+)', op)
            if move:
                pending.append((n, i, move[1]))
            elif not immediate or int(immediate[1]) > 0xffffffff:
                return False
            break
        else:
            if not parents[n] or n == next(iter(blocks)):
                return False
            pending.extend((p, len(blocks[p]['lines']), reg) for p in parents[n])
    return True
