"""Split private spill lifetimes and place proven scalar values in an array."""
import re
from collections import deque


_RE_BB = re.compile(r'  bb\.(\d+)[^:]*:')
_RE_MASK_FWD = re.compile(r'\s*\$[rw](\d+) = AND_ri(?:_32)? (?:killed )?\$[rw]\d+, (-?\d+)(?:,| ::|$)')
_RE_COPY = re.compile(r'\s*(?:renamable )?\$[rw](\d+) = (?:COPY|KILL|MOV_rr(?:_32)?|MOV_32_64) (?:(?:killed|undef|renamable) )*\$[rw](\d+)(?:,| ::|$)')
_RE_STORE0 = re.compile(r'\s*(?:STD|STW32) (?:(?:killed|undef|renamable) )*\$[rw](\d+), %stack\.(\d+), 0(?:,| ::|$)')
_RE_CALL = re.compile(r'\b(?:JALX?|CALL)\b')
_RE_BRANCH = re.compile(
    r'\s*J(?:(?:EQ|NE)_ri(?:_32)? (?:(?:killed|undef|renamable) )*\$[rw](\d+), (?:4|6|7|9|10|13)|'
    r'(?:UGT|ULE)_ri(?:_32)? (?:(?:killed|undef|renamable) )*\$[rw](\d+), 8|'
    r'(?:ULT|UGE)_ri(?:_32)? (?:(?:killed|undef|renamable) )*\$[rw](\d+), (?:6|10)),')
_RE_SCALAR_BRANCH = re.compile(r'\s*J(?:EQ|NE)_ri(?:_32)? (?:killed )?\$[rw](\d+), 0,')
_RE_INLINEASM_COPY = re.compile(
    r'INLINEASM &"(?:\$0 = \$0|)",[^\n]*'
    r'/\* regdef:GPR(?:32)? \*/, def (?:dead )?\$[rw](\d+),[^\n]*'
    r'/\* reguse tiedto:\$0 \*/, (?:killed )?\$[rw](\d+)\(tied-def \d+\)')
_RE_SHIFT_BIAS = re.compile(
    r'\s*(?:renamable )?\$[rw](\d+) = (?:(?:nuw|nsw|exact|disjoint|nneg) )*'
    r'(?:(?:SRL|SLL)_ri(?:_32)? (?:(?:killed|undef|renamable) )*\$[rw](\d+), (?:4|8|12|16|20|24|28|32|36|40|44|48|52|56|60)|'
    r'ADD_ri_32 (?:(?:killed|undef|renamable) )*\$w(\d+), -1)(?:,| ::|$)')
_RE_MASK = re.compile(r'\s*\$[rw](\d+) = AND_ri(?:_32)? (?:killed )?\$[rw](\d+), (-?\d+)(?:,| ::|$)')
_RE_BIT_UPDATE = re.compile(
    r'\s*(?:renamable )?\$[rw](\d+) = (?:(?:nuw|nsw|exact|disjoint|nneg) )*'
    r'(?:AND|OR)_(?:ri|rr)(?:_32)? (?:(?:killed|undef|renamable) )*\$[rw](\d+), '
    r'(?:(?:(?:killed|undef|renamable) )*\$[rw](\d+)|-?\d+)(?:,| ::|$)')
_RE_LOAD_ANY = re.compile(r'\s*(?:dead )?\$[rw](\d+) = (?:LDD|LDW32) %stack\.(\d+), (\d+)(?:,| ::|$)')
_RE_STORE_ANY = re.compile(r'\s*(?:STD|STW32) (?:killed )?\$[rw](\d+), %stack\.(\d+), (\d+)(?:,| ::|$)')
_RE_SUBREG = re.compile(r'\s*\$r(\d+) = SUBREG_TO_REG 0, (?:killed )?\$w(\d+),')
_RE_UNARY = re.compile(
    r'\s*(?:renamable )?\$[rw](\d+) = (?:(?:nuw|nsw|exact|disjoint|nneg) )*'
    r'(?:ADD|SUB|AND|OR|XOR|SLL|SRL|SRA|LSH|RSH|ARSH)_ri(?:_32)? '
    r'(?:(?:killed|undef|renamable) )*\$[rw](\d+), -?\d+(?:,| ::|$)')
_RE_LOAD0 = re.compile(r'\s*(?:(?:dead|renamable) )*\$[rw](\d+) = (?:LDD|LDW32) %stack\.(\d+), 0(?:,| ::|$)')
_RE_EQ_RR = re.compile(
    r'\s*J(?:EQ|NE)_rr(?:_32)? '
    r'(?:(?:killed|undef|renamable) )*\$[rw](\d+), '
    r'(?:(?:killed|undef|renamable) )*\$[rw](\d+),')
_RE_ADD_RR32 = re.compile(
    r'\s*(?:renamable )?\$[rw](\d+) = (?:(?:nuw|nsw|exact|disjoint|nneg) )*'
    r'ADD_rr_32 '
    r'(?:(?:killed|undef|renamable) )*\$[rw](\d+), '
    r'(?:(?:killed|undef|renamable) )*\$[rw](\d+)(?:,| ::|$)')
_RE_CMP_RR = re.compile(
    r'\s*JU(?:GT|GE|LT|LE)_rr(?:_32)? '
    r'(?:(?:killed|undef|renamable) )*\$[rw](\d+), '
    r'(?:(?:killed|undef|renamable) )*\$[rw](\d+),')
_LOW_MASKS = frozenset((1, 15, 255, 0xf0, 0xf00, 0xf000, 0xf0000, 0xf00000, 0xf000000, 0xf0000000))


def low_byte_discriminator_loads(body, machine_blocks, register_effects, *, include_byte_loads=False):
    """Find reloads selecting STACK or scalar-alias arms through private spills."""
    load_pattern = _RE_LOAD_ANY
    if include_byte_loads:
        load_pattern = re.compile(
            r'\s*(?:dead )?\$[rw](\d+) = (?:LDD|LDW32|LDB32|LDB) %stack\.(\d+), (\d+)(?:,| ::|$)')
    blocks = machine_blocks(body)
    positions = {}
    current = None
    for index, line in enumerate(body.splitlines()):
        label = _RE_BB.match(line)
        if label:
            current = int(label[1])
        elif current is not None:
            positions.setdefault(current, []).append((index, line))
    parents = {n: set() for n in blocks}
    for n, block in blocks.items():
        for target in block['successors']:
            parents[target].add(n)
    incoming = dict.fromkeys(blocks, (0, 0, 0))
    result = set()
    plain_loads_by_slot = {}
    masked_stores_by_slot = set()
    # Pre-parse each block once (forward scan for masked_stores_by_slot + reversed ops for dataflow).
    parsed = {}
    for n, items in positions.items():
        masked_regs = 0
        ops = []
        for position, line in items:
            _, defined = register_effects(line)
            if _RE_CALL.search(line):
                defined = defined | {0, 1, 2, 3, 4, 5}
            kill_mask = 0
            for reg in defined:
                kill_mask |= 1 << reg
            # Forward block-local scan for values proven masked before spilling.
            m_mask = _RE_MASK_FWD.match(line)
            m_copy = _RE_COPY.match(line)
            m_store = _RE_STORE0.match(line)
            if m_store and (masked_regs & (1 << int(m_store[1]))):
                masked_stores_by_slot.add(int(m_store[2]))
            old_mr = masked_regs
            masked_regs &= ~kill_mask
            if m_mask and (int(m_mask[2]) & 0xffffffff) in _LOW_MASKS:
                masked_regs |= 1 << int(m_mask[1])
            elif m_copy and (old_mr & (1 << int(m_copy[2]))):
                masked_regs |= 1 << int(m_copy[1])
            # Backward op classification.
            br_bit = 0
            branch = _RE_BRANCH.match(line)
            if branch:
                br_bit = 1 << int(next(g for g in branch.groups() if g is not None))
            z_bit = 0
            scalar_branch = _RE_SCALAR_BRANCH.match(line)
            if scalar_branch:
                z_bit = 1 << int(scalar_branch[1])
            copy = m_copy
            if not copy and 'INLINEASM' in line:
                copy = _RE_INLINEASM_COPY.search(line)
            load = load_pattern.match(line)
            store = _RE_STORE_ANY.match(line)
            kind = 0
            a = b = c = 0
            if load:
                kind = 1
                a, b = int(load[1]), int(load[2])
            elif store:
                kind = 2
                a, b = int(store[1]), int(store[2])
            elif copy:
                kind = 3
                a, b = int(copy[1]), int(copy[2])
            else:
                shift_or_bias = _RE_SHIFT_BIAS.match(line)
                if shift_or_bias:
                    kind = 3
                    a = int(shift_or_bias[1])
                    b = int(shift_or_bias[2] if shift_or_bias[2] is not None else shift_or_bias[3])
                else:
                    mask = _RE_MASK.match(line)
                    if mask and (int(mask[3]) & 0xffffffff) in _LOW_MASKS:
                        kind = 4
                        a, b = int(mask[1]), int(mask[2])
                    else:
                        bit_update = _RE_BIT_UPDATE.match(line)
                        if bit_update:
                            kind = 5
                            a = int(bit_update[1])
                            b = int(bit_update[2])
                            c = int(bit_update[3]) if bit_update[3] is not None else -1
            if br_bit or z_bit or kill_mask or kind:
                ops.append((position, br_bit, z_bit, ~kill_mask, kind, a, b, c))
        ops.reverse()
        parsed[n] = ops
    queue = deque(reversed(list(blocks)))
    queued = set(queue)
    while queue:
        n = queue.popleft()
        queued.remove(n)
        plain = masked = zero = 0
        for target in blocks[n]['successors']:
            ip, im, iz = incoming[target]
            plain |= ip
            masked |= im
            zero |= iz
        for position, br_bit, z_bit, keep_mask, kind, a, b, c in parsed.get(n, ()):
            if br_bit:
                plain |= br_bit
            if z_bit:
                zero |= z_bit
            if kind == 1:
                dst_bit = 1 << a
                if (masked | zero) & dst_bit:
                    result.add(position)
                elif plain & dst_bit:
                    s = plain_loads_by_slot.get(b)
                    if s is None:
                        plain_loads_by_slot[b] = {position}
                    else:
                        s.add(position)
            old_plain, old_masked, old_zero = plain, masked, zero
            plain &= keep_mask
            masked &= keep_mask
            zero &= keep_mask
            if kind == 1:
                dst_bit = 1 << a
                cell = 1 << (11 + b)
                if old_plain & dst_bit:
                    plain |= cell
                if old_masked & dst_bit:
                    masked |= cell
                if old_zero & dst_bit:
                    zero |= cell
            elif kind == 2:
                cell = 1 << (11 + b)
                not_cell = ~cell
                plain &= not_cell
                masked &= not_cell
                zero &= not_cell
                src_bit = 1 << a
                if old_plain & cell:
                    plain |= src_bit
                if old_masked & cell:
                    masked |= src_bit
                if old_zero & cell:
                    zero |= src_bit
            elif kind == 3:
                dst_bit = 1 << a
                src_bit = 1 << b
                if old_plain & dst_bit:
                    plain |= src_bit
                if old_masked & dst_bit:
                    masked |= src_bit
                if old_zero & dst_bit:
                    zero |= src_bit
            elif kind == 4:
                if (old_plain | old_masked | old_zero) & (1 << a):
                    masked |= 1 << b
            elif kind == 5:
                if old_masked & (1 << a):
                    masked |= 1 << b
                    if c >= 0:
                        masked |= 1 << c
        state = plain, masked, zero
        if state != incoming[n]:
            incoming[n] = state
            for parent in parents[n]:
                if parent not in queued:
                    queue.append(parent)
                    queued.add(parent)
    for slot in masked_stores_by_slot:
        result |= plain_loads_by_slot.get(slot, set())
    return result


def pointer_offset_loads(body, machine_blocks, register_effects, seeds):
    """Find private spill reloads feeding seeded pointer-offset additions."""
    if not seeds:
        return set()
    blocks = machine_blocks(body)
    positions = {}
    current = None
    for index, line in enumerate(body.splitlines()):
        label = _RE_BB.match(line)
        if label:
            current = int(label[1])
        elif current is not None:
            positions.setdefault(current, []).append((index, line))
    parents = {n: set() for n in blocks}
    for n, block in blocks.items():
        for target in block['successors']:
            parents[target].add(n)
    parsed = {}
    for n, items in positions.items():
        ops = []
        for position, line in items:
            seed_mask = seeds.get(position, 0)
            _, defined = register_effects(line)
            if _RE_CALL.search(line):
                defined = defined | {0, 1, 2, 3, 4, 5}
            kill_mask = 0
            for reg in defined:
                kill_mask |= 1 << reg
            load = _RE_LOAD0.match(line)
            store = _RE_STORE0.match(line)
            kind = 0
            a = b = 0
            if load:
                kind = 1
                a, b = int(load[1]), int(load[2])
            elif store:
                kind = 2
                a, b = int(store[1]), int(store[2])
            else:
                copy = _RE_COPY.match(line)
                if not copy and 'INLINEASM' in line:
                    copy = _RE_INLINEASM_COPY.search(line)
                if not copy:
                    copy = _RE_SUBREG.match(line)
                if not copy:
                    copy = _RE_UNARY.match(line)
                if copy:
                    kind = 3
                    a, b = int(copy[1]), int(copy[2])
                else:
                    add_rr32 = _RE_ADD_RR32.match(line)
                    if add_rr32:
                        kind = 5
                        a = int(add_rr32[1])
                        b = (1 << int(add_rr32[2])) | (1 << int(add_rr32[3]))
                    else:
                        eq_rr = _RE_EQ_RR.match(line)
                        if eq_rr:
                            kind = 4
                            a, b = int(eq_rr[1]), int(eq_rr[2])
            if seed_mask or kill_mask or kind:
                ops.append((position, seed_mask, ~kill_mask, kind, a, b))
        ops.reverse()
        parsed[n] = ops
    incoming = dict.fromkeys(blocks, 0)
    result = set()
    queue = deque(reversed(list(blocks)))
    queued = set(queue)
    while queue:
        n = queue.popleft()
        queued.remove(n)
        live = 0
        for target in blocks[n]['successors']:
            live |= incoming[target]
        for position, seed_mask, keep_mask, kind, a, b in parsed.get(n, ()):
            if kind == 1 and (live & (1 << a)):
                result.add(position)
            old_live = live
            live &= keep_mask
            if seed_mask:
                live |= seed_mask
            if kind == 1:
                if old_live & (1 << a):
                    live |= 1 << (11 + b)
            elif kind == 2:
                cell = 1 << (11 + b)
                live &= ~cell
                if old_live & cell:
                    live |= 1 << a
            elif kind == 3:
                if old_live & (1 << a):
                    live |= 1 << b
            elif kind == 4:
                if old_live & (1 << a):
                    live |= 1 << b
                if old_live & (1 << b):
                    live |= 1 << a
            elif kind == 5:
                if old_live & (1 << a):
                    live |= b
        if live != incoming[n]:
            incoming[n] = live
            for parent in parents[n]:
                if parent not in queued:
                    queue.append(parent)
                    queued.add(parent)
    return result

def layout_scalar_payloads(documents, machine_blocks, register_effects, *, preserve_ordered_comparisons=True,
                           include_private_cells=False, preserve_discriminator_widths=False):
    """Keep address-observed cells and unproved full-width values on the frame.

    Each direct spill has two four-byte lanes. A load joins all reaching lane
    definitions, including partial writes; CFG joins connect the predecessor
    definitions. Only components consisting entirely of initialized four-byte
    accesses can move. Full-width components also need scalar definitions at
    every store. Pointer-bearing components remain on the frame.
    include_private_cells applies the same proof to direct non-spill cells;
    any address observation removes the cell from the eligible set.
    """
    documents = list(documents)
    symbol = '@__kprog_scalar_spills'
    if any(symbol in d for d in documents):
        return documents, []
    cell_types = '(?:spill-slot|default)' if include_private_cells else 'spill-slot'
    declaration = re.compile(
        r'^  - \{ id: (\d+),[^\n]*type: ' + cell_types + r', offset: 0, '
        r'size: ([48]), alignment: [48],[^\n]*\n(?:[^\n]*\n)*?[^\n]*\}\n', re.M)
    access = re.compile(
        r'\s*(?:(' + ('STD|STW32|STD_imm|STW_imm' if include_private_cells else 'STD|STW32') +
        r') (?:killed )?(?:\$[rw])?(-?\d+), %stack\.(\d+), 0'
        r'|(?:dead )?\$[rw](\d+) = (LDD|LDW32) %stack\.(\d+), 0)'
        r'(?:, debug-location !\d+)?(?: :: .*)?')
    reports = []
    word_count = 0
    for di, document in enumerate(documents):
        if 'body:             |' not in document:
            continue
        head, body = document.split('body:             |', 1)
        # Materialize IMPLICIT_DEF registers to zero so BPF never rejects a
        # subsequent spill or move of an uninitialized register (!read_ok).
        new_body = re.sub(
            r'^(\s*)\$w(\d+) = IMPLICIT_DEF(?:,)? implicit-def \$r\2\b.*$',
            r'\1$r\2 = MOV_ri 0', body, flags=re.M)
        new_body = re.sub(
            r'^(\s*)\$r(\d+) = IMPLICIT_DEF\b.*$',
            r'\1$r\2 = MOV_ri 0', new_body, flags=re.M)
        new_body = re.sub(
            r'^(\s*)\$w(\d+) = IMPLICIT_DEF\b.*$',
            r'\1$w\2 = MOV_ri_32 0', new_body, flags=re.M)
        if new_body != body:
            body = new_body
            documents[di] = head + 'body:             |' + body
        declarations = {int(m[1]): m for m in declaration.finditer(head)}
        eligible = set(declarations)
        observed = set()
        lines = body.splitlines()
        for line in lines:
            refs = set(map(int, re.findall(r'%stack\.(\d+)', line)))
            if not refs:
                continue
            m = access.fullmatch(line)
            if m and not re.search(r'\b(?:volatile|atomic|undef)\b', line):
                observed |= refs
                width = 8 if (m[1] or m[5]) in ('STD', 'STD_imm', 'LDD') else 4
                eligible -= {s for s in refs if s not in declarations or
                             int(declarations[s][2]) < width}
            else:
                eligible -= refs
        slots = sorted(eligible & observed)
        if not slots:
            continue
        indices = {s: i for i, s in enumerate(slots)}
        blocks = machine_blocks(body)
        parents = {n: [] for n in blocks}
        events = {n: [] for n in blocks}
        uses = dict.fromkeys(blocks, 0)
        kills = dict(uses)
        roots, unknown = [], []

        def node(uninitialized=False):
            i = len(roots)
            roots.append(i)
            unknown.append(uninitialized)
            return i

        def root(i):
            while roots[i] != i:
                roots[i] = roots[roots[i]]
                i = roots[i]
            return i

        def union(a, b):
            a, b = root(a), root(b)
            if a != b:
                roots[b] = a

        current = None
        for position, line in enumerate(lines):
            label = re.match(r'  bb\.(\d+)[^:]*:', line)
            if label:
                current = int(label[1])
            m = access.fullmatch(line)
            if not m or current is None:
                continue
            slot = int(m[3] or m[6])
            if slot not in indices:
                continue
            width = 8 if (m[1] or m[5]) in ('STD', 'STD_imm', 'LDD') else 4
            lanes = tuple(range(2*indices[slot], 2*indices[slot] + width//4))
            mask = sum(1 << lane for lane in lanes)
            store = m[1] is not None
            event = dict(position=position, slot=slot, width=width, lanes=lanes,
                         store=store, match=m, node=node() if store else None)
            events[current].append(event)
            if store:
                kills[current] |= mask
            else:
                uses[current] |= mask & ~kills[current]
        for n, b in blocks.items():
            for target in b['successors']:
                parents[target].append(n)
        before = dict.fromkeys(blocks, 0)
        after = dict(before)
        queue = deque(blocks)
        queued = set(queue)
        while queue:
            n = queue.popleft()
            queued.remove(n)
            live = 0
            for target in blocks[n]['successors']:
                live |= before[target]
            after[n] = live
            incoming = uses[n] | (live & ~kills[n])
            if incoming != before[n]:
                before[n] = incoming
                for p in parents[n]:
                    if p not in queued:
                        queue.append(p)
                        queued.add(p)
        entries, outgoing = {}, {}
        entry = next(iter(blocks))
        for n in blocks:
            live = before[n]
            state = {}
            while live:
                bit = live & -live
                live -= bit
                state[bit.bit_length()-1] = node(n == entry or not parents[n])
            entries[n] = dict(state)
            for e in events[n]:
                if e['store']:
                    for lane in e['lanes']:
                        state[lane] = e['node']
                else:
                    e['node'] = state[e['lanes'][0]]
                    for lane in e['lanes'][1:]:
                        union(e['node'], state[lane])
            outgoing[n] = {lane: nd for lane, nd in state.items()
                           if after[n] & (1 << lane)}
        for n, state in entries.items():
            for lane, nd in state.items():
                for p in parents[n]:
                    if lane in outgoing[p]:
                        union(nd, outgoing[p][lane])
                    else:
                        unknown[nd] = True
        unsafe = {root(i) for i, flag in enumerate(unknown) if flag}
        components = {}
        for es in events.values():
            for e in es:
                components.setdefault((e['slot'], root(e['node'])), []).append(e)
        selected = {key for key, es in components.items()
                    if key[1] not in unsafe and all(e['width'] == 4 for e in es)}
        # Summarize numeric definitions in each block as requirements on its
        # entry registers, then intersect those facts across all predecessors.
        # Entry values, calls and addresses carry no proof. A frame reload
        # requires every store in its initialized component to be numeric.
        # Component facts grow from no proofs; cycles cannot prove themselves.
        full_components = {key: es for key, es in components.items()
                           if key[1] not in unsafe and
                           all(e['width'] == 8 for e in es)}
        component_bits = {key: 1 << (11+i)
                          for i, key in enumerate(sorted(full_components))}
        load_requirements = {e['position']: component_bits[key]
                             for key, es in full_components.items()
                             for e in es if not e['store']}
        # The declared integer input is a scalar memory object. Keep the
        # volatile read itself, but carry its integer type into private spills.
        scalar_input = bool(re.search(
            r'^  @kprog_unspecified_input = external dso_local global '
            r'\[0 x i64\], section "\.ksyms", align 8(?:,.*)?$',
            documents[0], re.M))
        input_roots = set()
        summaries = {}
        add_rr_sites = []
        current = None
        proofs = {}
        stores = {}
        for position, line in enumerate(lines):
            label = re.match(r'  bb\.(\d+)[^:]*:', line)
            if label:
                if current is not None:
                    summaries[current] = (proofs, stores)
                current = int(label[1])
                proofs = {r: 1 << r for r in range(11)}
                stores = {}
                input_roots.clear()
            if current is None:
                continue
            if re.search(r'\b(?:JALX?|CALL)\b', line):
                for reg in range(6):
                    proofs.pop(reg, None)
                    input_roots.discard(reg)
            store = access.fullmatch(line)
            if store and store[1] in {'STD', 'STD_imm'}:
                stores[position] = 0 if store[1] == 'STD_imm' else proofs.get(int(store[2]))
            add_rr = re.match(
                r'\s*(?:(?:dead|renamable) )*\$r\d+ = (?:(?:nuw|nsw|exact|disjoint|nneg) )*ADD_rr '
                r'(?:(?:killed|undef|renamable) )*\$r(\d+), (?:(?:killed|undef|renamable) )*\$r(\d+)(?:,| ::|$)', line)
            if add_rr:
                a_reg, b_reg = int(add_rr[1]), int(add_rr[2])
                add_rr_sites.append((current, position, a_reg, proofs.get(a_reg), b_reg, proofs.get(b_reg)))
            else:
                inline_add = re.search(
                    r'INLINEASM &"\$0 \+= \$1",[^\n]*'
                    r'/\* regdef:GPR \*/, def (?:dead )?\$r(\d+),[^\n]*'
                    r'/\* reguse:GPR \*/, (?:killed )?\$r(\d+),', line)
                if inline_add:
                    a_reg, b_reg = int(inline_add[1]), int(inline_add[2])
                    add_rr_sites.append((current, position, a_reg, proofs.get(a_reg), b_reg, proofs.get(b_reg)))
            definition = re.match(r'\s*(?:(?:dead|renamable) )*\$([rw])(\d+) = (?:(?:nuw|nsw|exact|disjoint|nneg) )*(\w+) (.*)', line)
            requirement = None
            input_root = None
            if definition:
                kind, destination, opcode, operands = definition.groups()
                integer = opcode in ('MOV_ri', 'MOV_ri_32', 'LD_imm64') and re.match(
                    r'-?\d+(?:,|$)', operands)
                word = opcode in ('MOV_32_64', 'SUBREG_TO_REG') or (kind == 'w' and (
                    opcode in ('LDB32', 'LDH32', 'LDW32') or
                    re.fullmatch(r'[A-Z]+_r[ri]_32', opcode)))
                copy = re.match(r'(?:(?:killed|undef|renamable) )*\$[rw](\d+)(?:,|$)', operands)
                used, _ = register_effects(line)
                input_load = re.fullmatch(
                    r'(?:killed )?\$r(\d+), 0(?:, debug-location !\d+)?(?: :: .*)?',
                    operands) if opcode == 'LDD' else None
                input_root = (scalar_input and kind == 'r' and
                    ((opcode == 'LD_imm64' and re.fullmatch(
                        r'@kprog_unspecified_input(?:, debug-location !\d+)?', operands)) or
                     (opcode in ('COPY', 'MOV_rr') and copy and
                      int(copy[1]) in input_roots)))
                if input_load and int(input_load[1]) in input_roots:
                    requirement = 0
                elif position in load_requirements:

                    requirement = load_requirements[position]
                elif integer or word:
                    requirement = 0
                elif opcode in ('COPY', 'KILL', 'MOV_rr', 'MOV_rr_32') and copy:
                    requirement = proofs.get(int(copy[1]))
                elif (kind == 'r' and used and used <= proofs.keys() and
                      re.fullmatch(r'(?:ADD|SUB|MUL|DIV|SDIV|MOD|SMOD|AND|OR|XOR|SLL|SRL|SRA|LSH|RSH|ARSH)_r[ri]', opcode)):
                    requirement = 0
                    for r in used:
                        requirement |= proofs[r]
            inline_id_dst, inline_id_req = None, None
            if not definition and 'INLINEASM' in line:
                m_id = re.search(
                    r'INLINEASM &"(\$0 = \$0|)",[^\n]*'
                    r'/\* regdef:(GPR32|GPR) \*/, def (?:dead )?\$[rw](\d+),[^\n]*'
                    r'/\* reguse tiedto:\$0 \*/, (?:killed )?\$[rw](\d+)\(tied-def \d+\)', line)
                if m_id:
                    inline_id_dst = int(m_id[3])
                    inline_id_req = 0 if m_id[2] == 'GPR32' else proofs.get(int(m_id[4]))
            _, defined = register_effects(line)
            for r in defined:
                proofs.pop(r, None)
                input_roots.discard(r)
            if definition and input_root:
                input_roots.add(int(definition[2]))
            if definition and requirement is not None:
                proofs[int(definition[2])] = requirement
            elif inline_id_dst is not None and inline_id_req is not None:
                proofs[inline_id_dst] = inline_id_req
        if current is not None:
            summaries[current] = (proofs, stores)
        reachable, pending = set(), [entry]
        while pending:
            n = pending.pop()
            if n not in reachable:
                reachable.add(n)
                pending.extend(blocks[n]['successors'])
        numeric_components = 0
        proof_iterations = 0
        while True:
            proof_iterations += 1
            numeric_out = {n: (2047 if n in reachable else 0) for n in blocks}
            numeric_in = dict.fromkeys(blocks, 0)
            queue = deque(blocks)
            queued = set(queue)
            while queue:
                n = queue.popleft()
                queued.remove(n)
                incoming = 2047 if n != entry and n in reachable and parents[n] else 0
                for p in parents[n]:
                    incoming &= numeric_out[p]
                numeric_in[n] = incoming
                known = incoming | numeric_components
                outgoing = sum(1 << r for r, requirement in summaries[n][0].items()
                               if requirement & ~known == 0)
                if outgoing != numeric_out[n]:
                    numeric_out[n] = outgoing
                    for target in blocks[n]['successors']:
                        if target not in queued:
                            queue.append(target)
                            queued.add(target)
            scalar_stores = {position for n, (_, stores) in summaries.items()
                             for position, requirement in stores.items()
                             if requirement is not None and
                             requirement & ~(numeric_in[n] | numeric_components) == 0}
            newly_proven = sum(component_bits[key] for key, es in full_components.items()
                               if all(not e['store'] or e['position'] in scalar_stores
                                      for e in es))
            if newly_proven | numeric_components == numeric_components:
                break
            numeric_components |= newly_proven
        full_scalars = {key for key, es in components.items()
                        if key[1] not in unsafe and all(e['width'] == 8 for e in es)
                        and all(not e['store'] or e['position'] in scalar_stores
                                for e in es)}
        selected |= full_scalars
        # Keep low-byte branch discriminators in full-width frame snapshots.
        # Array reloads preserve their numeric values but lose the scalar spill
        # identity that relates a discriminator to a pointer-bearing payload.
        # Follow copies and masks through CFG joins. A tag reloaded before a
        # helper continuation can select a STACK arm several blocks later.
        # Zero-tested aliases also retain their scalar spill identity: selecting
        # a spurious scalar arm would clear saved pointer cells. Every
        # protected store stays full-width; u32 loads still truncate.
        discriminator_loads = low_byte_discriminator_loads(
            body, machine_blocks, register_effects)
        offset_seeds = {}
        for position, line in enumerate(lines):
            sp_branch = re.match(
                r'\s*J(?:EQ|NE)_ri(?:_32)? (?:(?:killed|undef|renamable) )*\$[rw](\d+), (-?\d+),', line)
            if sp_branch:
                imm = int(sp_branch[2])
                if (-2048 <= imm <= -8 and imm % 8 == 0) or (1 <= imm <= 16):
                    offset_seeds[position] = offset_seeds.get(position, 0) | (1 << int(sp_branch[1]))
            sv_end = re.match(
                r'\s*JSLT_ri (?:(?:killed|undef|renamable) )*\$r(\d+), (\d+),', line)
            if sv_end:
                imm = int(sv_end[2])
                if 9 <= imm <= 4097 and imm % 8 == 1:
                    offset_seeds[position] = offset_seeds.get(position, 0) | (1 << int(sv_end[1]))
            jal_m = re.match(r'\s*JAL (\d+),', line)
            if jal_m:
                hid = int(jal_m[1])
                if hid == 25:
                    offset_seeds[position] = offset_seeds.get(position, 0) | (1 << 5)
                elif hid in (4, 45, 112, 113, 114, 115, 130, 131):
                    offset_seeds[position] = offset_seeds.get(position, 0) | (1 << 2)
            ord_rr = re.match(
                r'\s*J[US](?:LT|LE|GT|GE)_rr(?:_32)? '
                r'(?:(?:killed|undef|renamable) )*\$[rw](\d+), '
                r'(?:(?:killed|undef|renamable) )*\$[rw](\d+),', line)
            if ord_rr and preserve_ordered_comparisons:
                offset_seeds[position] = (offset_seeds.get(position, 0) |
                                          (1 << int(ord_rr[1])) | (1 << int(ord_rr[2])))
        for blk, pos, a_reg, req_a, b_reg, req_b in add_rr_sites:
            known = numeric_in[blk] | numeric_components
            a_num = req_a is not None and (req_a & ~known) == 0
            b_num = req_b is not None and (req_b & ~known) == 0
            if a_num and not b_num:
                offset_seeds[pos] = offset_seeds.get(pos, 0) | (1 << a_reg)
            elif b_num and not a_num:
                offset_seeds[pos] = offset_seeds.get(pos, 0) | (1 << b_reg)
        discriminator_loads |= pointer_offset_loads(
            body, machine_blocks, register_effects, offset_seeds)
        discriminators = {(e['slot'], root(e['node']))
                          for es in events.values() for e in es
                          if not e['store'] and e['position'] in discriminator_loads}
        # Preserve 4-byte clamped scalar spills (mixed small-constant and
        # runtime-scalar stores, e.g. min(len, 32)) as full-width BPF stack
        # spills so the verifier retains their clamped interval bounds.
        const_store_pos = set()
        small_consts = {}
        for position, line in enumerate(lines):
            if re.match(r'  bb\.(\d+)[^:]*:', line):
                small_consts.clear()
                continue
            if re.search(r'\b(?:JALX?|CALL)\b', line):
                for reg in range(6):
                    small_consts.pop(reg, None)
            m_st = access.fullmatch(line)
            if m_st and m_st[1] is not None:
                if m_st[1] in ('STW32_imm', 'STD_imm'):
                    if 0 < int(m_st[2]) <= 65536:
                        const_store_pos.add(position)
                elif int(m_st[2]) in small_consts:
                    const_store_pos.add(position)
            m_mov = re.match(
                r'\s*(?:(?:dead|renamable) )*\$[rw](\d+) = MOV_ri(?:_32)? (-?\d+)(?:,| ::|$)',
                line)
            _, defined = register_effects(line)
            for reg in defined:
                small_consts.pop(reg, None)
            if m_mov:
                imm = int(m_mov[2])
                if 0 < imm <= 65536:
                    small_consts[int(m_mov[1])] = imm
        for key in selected:
            es = components[key]
            if all(e['width'] == 4 for e in es):
                st = [e['position'] for e in es if e['store']]
                if len(st) >= 2 and any(pos in const_store_pos for pos in st) and any(pos not in const_store_pos for pos in st):
                    discriminators.add(key)
        discriminators &= selected
        narrow_discriminators = {key for key in discriminators
                                 if preserve_discriminator_widths and
                                 all(e['width'] == 4 for e in components[key])}
        selected -= discriminators
        # Direct BPF memory offsets are signed 16-bit immediates.
        selected = set(sorted(selected)[:max(0, 4096-word_count)])
        if not selected and not discriminators:
            continue
        # Pick a dead temporary at a store; preserve it only when all registers
        # are live. In particular, never read an uninitialized dead register.
        reg_effects = {}
        reg_uses = dict.fromkeys(blocks, 0)
        reg_kills = dict(reg_uses)
        current = None
        for position, line in enumerate(lines):
            label = re.match(r'  bb\.(\d+)[^:]*:', line)
            if label:
                current = int(label[1])
            if current is None or line.strip().startswith(('liveins:', 'successors:', 'DBG_')):
                continue
            used, defined = register_effects(line)
            um = sum(1 << r for r in used)
            dm = sum(1 << r for r in defined)
            reg_effects.setdefault(current, []).append((position, um, dm))
            reg_uses[current] |= um & ~reg_kills[current]
            reg_kills[current] |= dm
        reg_before = dict.fromkeys(blocks, 0)
        reg_after = dict(reg_before)
        queue = deque(blocks)
        queued = set(queue)
        while queue:
            n = queue.popleft()
            queued.remove(n)
            live = 0
            for target in blocks[n]['successors']:
                live |= reg_before[target]
            reg_after[n] = live
            incoming = reg_uses[n] | (live & ~reg_kills[n])
            if incoming != reg_before[n]:
                reg_before[n] = incoming
                for p in parents[n]:
                    if p not in queued:
                        queue.append(p)
                        queued.add(p)
        live_after = {}
        for n in blocks:
            live = reg_after[n]
            for position, um, dm in reversed(reg_effects.get(n, [])):
                live_after[position] = live
                live = um | (live & ~dm)
        # Allocate fresh frame cells for separated full-width components too;
        # this prevents a later frame color from aliasing an array component.
        nextslot = max(map(int, re.findall(r'id: (\d+)', head))) + 1
        offsets = {key: 8*(word_count+i) for i, key in enumerate(sorted(selected))}
        word_count += len(offsets)
        rewritten = {}
        extra = []
        for key, es in components.items():
            if key in selected:
                for e in es:
                    m = e['match']
                    if e['store']:
                        immediate = m[1].endswith('_imm')
                        src = None if immediate else int(m[2])
                        free = [r for r in range(10) if r != src and
                                not live_after[e['position']] & (1 << r)]
                        tmp = free[0] if free else (0 if src != 0 else 1)
                        if immediate:
                            stored = ('STD_imm ' if e['width'] == 8 else 'STW_imm ') + m[2]
                        else:
                            stored = ('STD $r' if e['width'] == 8 else 'STW32 $w') + str(src)
                        rewritten[e['position']] = ([] if free else [
                            f'    STD $r{tmp}, %stack.{nextslot}, 0']) + [
                            f'    $r{tmp} = LD_imm64 {symbol}',
                            f"    {stored}, killed $r{tmp}, {offsets[key]}"] + ([] if free else [
                            f'    $r{tmp} = LDD %stack.{nextslot}, 0'])
                    else:
                        dst = int(m[4])
                        rewritten[e['position']] = [
                            f'    $r{dst} = LD_imm64 {symbol}',
                            f"    ${'r' if e['width'] == 8 else 'w'}{dst} = {'LDD' if e['width'] == 8 else 'LDW32'} killed $r{dst}, {offsets[key]}"]
            else:
                storage = nextslot + 1 + len(extra)
                original = declarations[key[0]][0]
                original = original.replace('id: '+str(key[0])+',',
                                            'id: '+str(storage)+',', 1)
                if key in discriminators:
                    width = 4 if key in narrow_discriminators else 8
                    original = re.sub(r'size: [48], alignment: [48],',
                                      f'size: {width}, alignment: {width},', original)
                extra.append(original)
                for e in es:
                    if key in discriminators and key not in narrow_discriminators:
                        m = e['match']
                        if e['store']:
                            replacement = [f"    {'STD_imm ' if m[1].endswith('_imm') else 'STD $r'}{m[2]}, %stack.{storage}, 0"]
                        else:
                            replacement = [f'    $r{m[4]} = LDD %stack.{storage}, 0']
                            if e['width'] == 4:
                                # An ALU32 move truncates without losing interval bounds
                                # to the bitwise-mask transfer function.
                                replacement.append(f'    $w{m[4]} = MOV_rr_32 $w{m[4]}')
                    else:
                        replacement = [re.sub(
                            r'%stack\.'+str(key[0])+r'(?!\d)', '%stack.'+str(storage),
                            lines[e['position']])]
                    rewritten[e['position']] = replacement
        scratch = ("  - { id: %d, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,\n"
                   "      stack-id: default, callee-saved-register: '', callee-saved-restored: true,\n"
                   "      debug-info-variable: '', debug-info-expression: '', debug-info-location: '' }\n") % nextslot
        end = max(m.end() for m in declarations.values())
        head = head[:end] + scratch + ''.join(extra) + head[end:]
        for slot in slots:
            head = head.replace(declarations[slot][0], '', 1)
        output = [piece for i, line in enumerate(lines)
                  for piece in rewritten.get(i, [line])]
        documents[di] = head + 'body:             |' + '\n'.join(output) + '\n'
        reports.append(dict(document=di, components=len(components),
                            scalar_components=len(selected),
                            full_scalar_components=len(selected & full_scalars),
                            numeric_proof_iterations=proof_iterations,
                            discriminator_components=len(discriminators),
                            accesses=len(rewritten), scratch=nextslot))
    if word_count:
        for i, d in enumerate(documents):
            m = re.search(r'^  @[^\n]*section "\.bss\.kprog_stack"', d, re.M)
            if m is not None:
                documents[i] = d[:m.start()] + (
                    f'  {symbol} = internal global [{word_count} x i64] zeroinitializer, '
                    'section ".bss.kprog_stack", align 8\n'
                ) + d[m.start():]
                break
        else:
            raise ValueError('Missing private stack arena declaration')
    return documents, reports
