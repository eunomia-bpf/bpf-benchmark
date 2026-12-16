"""Preserve AArch64 scalar spill values within the combined frame bound."""
import re
from collections import deque
import verifier_shaping as shaping


def initialized_full_frame_cells(body, cells):
    """Keep cells whose complete initialization reaches every load."""
    if not cells:
        return set()
    blocks = shaping.machine_blocks(body)
    entry = next(iter(blocks))
    reachable, pending = set(), [entry]
    while pending:
        block = pending.pop()
        if block in reachable:
            continue
        reachable.add(block)
        pending.extend(blocks[block]['successors'])
    bits = {slot: 1 << n for n, slot in enumerate(sorted(cells))}
    all_bits = sum(bits.values())
    parents = {n: set() for n in reachable}
    generated, used = {}, {}
    access = re.compile(r'\s*(?:STD (?:killed )?\$r\d+, %stack\.(\d+), 0|'
                        r'(?:dead )?\$r\d+ = LDD %stack\.(\d+), 0)(?:, debug-location !\d+)?')
    for n in reachable:
        reads = writes = 0
        for line in blocks[n]['lines']:
            match = access.fullmatch(line)
            if not match:
                continue
            bit = bits.get(int(match[1] or match[2]), 0)
            if match[1] is not None:
                writes |= bit
            else:
                reads |= bit & ~writes
        generated[n], used[n] = writes, reads
        for target in blocks[n]['successors']:
            parents[target].add(n)
    outgoing = dict.fromkeys(reachable, all_bits)
    incoming = dict.fromkeys(reachable, 0)
    pending, scheduled = deque(reachable), set(reachable)
    while pending:
        n = pending.popleft()
        scheduled.remove(n)
        value = 0 if n == entry or not parents[n] else all_bits
        if n != entry:
            for parent in parents[n]:
                value &= outgoing[parent]
        incoming[n] = value
        value |= generated[n]
        if value != outgoing[n]:
            outgoing[n] = value
            for target in set(blocks[n]['successors']) - scheduled:
                pending.append(target)
                scheduled.add(target)
    uninitialized = 0
    for n in reachable:
        uninitialized |= used[n] & ~incoming[n]
    return {slot for slot, bit in bits.items() if not bit & uninitialized}



def tag_compare_slots(body):
    """Find spill slots whose reloaded value reaches a tag equality compare (imm 0..15) across blocks."""
    blocks = shaping.machine_blocks(body)
    if not blocks:
        return set()
    parents = {n: set() for n in blocks}
    for n, blk in blocks.items():
        for succ in blk['successors']:
            if succ in parents:
                parents[succ].add(n)
    re_br = re.compile(r'^\s*J(?:EQ|NE)_ri(?:_32)? (?:(?:killed|undef|renamable) )*\$[rw](\d+),\s*(\d+),')
    re_ld = re.compile(r'^\s*(?:(?:dead|renamable) )*\$[rw](\d+) = (?:LDD|LDW32|LDB32|LDB) %stack\.(\d+), 0\b')
    re_cp = re.compile(r'^\s*(?:(?:dead|renamable) )*\$[rw](\d+) = (?:COPY|KILL|MOV_rr(?:_32)?|MOV_32_64|AND_ri(?:_32)?) (?:(?:killed|undef|renamable) )*\$[rw](\d+)(?:,\s*(?:255|15))?(?:,| ::|$)')
    re_call = re.compile(r'\b(?:JALX?|CALL)\b')
    parsed = {}
    for n, blk in blocks.items():
        ops = []
        for line in reversed(blk['lines']):
            m_ld = re_ld.match(line)
            if m_ld:
                ops.append(('ld', int(m_ld[1]), int(m_ld[2])))
                continue
            m_br = re_br.match(line)
            if m_br and int(m_br[2]) <= 15:
                ops.append(('br', int(m_br[1]), 0))
                continue
            m_cp = re_cp.match(line)
            if m_cp:
                ops.append(('cp', int(m_cp[1]), int(m_cp[2])))
                continue
            _, defined = shaping.register_effects(line)
            if re_call.search(line):
                defined = defined | {0, 1, 2, 3, 4, 5}
            kill = 0
            for r in defined:
                kill |= 1 << r
            if kill:
                ops.append(('kill', kill, 0))
        parsed[n] = ops
    live_in = dict.fromkeys(blocks, 0)
    live_out = dict.fromkeys(blocks, 0)
    work = deque(blocks)
    in_work = set(blocks)
    tag_slots = set()
    while work:
        n = work.popleft()
        in_work.remove(n)
        mask = 0
        for succ in blocks[n]['successors']:
            mask |= live_in.get(succ, 0)
        live_out[n] = mask
        for kind, a, b in parsed[n]:
            if kind == 'br':
                mask |= 1 << a
            elif kind == 'ld':
                if mask & (1 << a):
                    tag_slots.add(b)
                    mask &= ~(1 << a)
            elif kind == 'cp':
                if mask & (1 << a):
                    mask = (mask & ~(1 << a)) | (1 << b)
            elif kind == 'kill':
                mask &= ~a
        if mask != live_in[n]:
            live_in[n] = mask
            for p in parents[n]:
                if p not in in_work:
                    work.append(p)
                    in_work.add(p)
    return tag_slots


def narrow_u32_frame_cells(document, *, preserve_discriminators=False):
    """Keep complete scalar lifetimes whose upper halves are always zero in u32 cells."""
    head, body = document.split('body:             |', 1)
    declarations = {}
    for match in re.finditer(
            r'^  - \{ id: (\d+),[^\n]*type: spill-slot, offset: 0, size: 8, alignment: 8,',
            head, re.M):
        declarations.setdefault(int(match[1]), []).append(match)
    candidates = {slot for slot, matches in declarations.items() if len(matches) == 1}
    if not candidates:
        return document, []
    access = re.compile(
        r'\s*(?:STD (?:killed )?\$r\d+, %stack\.(\d+), 0|'
        r'(?:dead )?\$r\d+ = LDD %stack\.(\d+), 0)(?:, debug-location !\d+)?')
    seen, observed = set(), set()
    for line in body.splitlines():
        code = line.split(' :: ', 1)[0]
        slots = set(map(int, re.findall(r'%stack\.(\d+)', code)))
        matching = slots & candidates
        if not matching:
            continue
        match = access.fullmatch(line)
        if not match or re.search(r'\b(?:volatile|atomic|undef)\b', line):
            candidates -= matching
            continue
        seen |= matching
        if match[2] is not None:
            observed |= matching
    disc_slots = set()
    if preserve_discriminators:
        from scalar_payload_layout import low_byte_discriminator_loads
        disc_lines = low_byte_discriminator_loads(
            body, shaping.machine_blocks, shaping.register_effects, include_byte_loads=True)
        body_lines = body.splitlines()
        for pos in disc_lines:
            if 0 <= pos < len(body_lines):
                for sid in re.findall(r'%stack\.(\d+)', body_lines[pos]):
                    disc_slots.add(int(sid))
        disc_slots |= tag_compare_slots(body)
    eligible = initialized_full_frame_cells(body, (candidates & seen & observed) - disc_slots)
    selected = set()
    while True:
        # Context field loads can carry pointer types despite their access
        # width. Only scalar arithmetic, constants and already proved private
        # cells seed this least fixed point; unknown copy cycles prove nothing.
        proved = shaping.local_u32_stores(
            body, scalar_loads=False, known_u32_cells=selected)
        updated = selected | (eligible & proved)
        if updated == selected:
            break
        selected = updated
    if not selected:
        return document, []
    memory = re.compile(
        r'\bSTD ((?:killed )?)\$r(\d+)(, %stack\.(\d+), 0)(?!\d)|'
        r'\$r(\d+) = LDD (%stack\.(\d+), 0)(?!\d)')
    def replace_access(match):
        if match[4] is not None and int(match[4]) in selected:
            return f'STW32 {match[1]}$w{match[2]}{match[3]}'
        if match[7] is not None and int(match[7]) in selected:
            return f'$w{match[5]} = LDW32 {match[6]}'
        return match[0]
    body = memory.sub(replace_access, body)
    declaration = re.compile(
        r'(^  - \{ id: (\d+),[^\n]*type: spill-slot, offset: 0, size:) 8, alignment: 8,', re.M)
    head = declaration.sub(
        lambda m: f'{m[1]} 4, alignment: 4,' if int(m[2]) in selected else m[0], head)
    return head + 'body:             |' + body, sorted(selected)


def redirect_zext32_compare(document):
    """Redirect 32-bit compares on $wS to $rD/$wD when $rD = zext32($rS).

    LLVM lowers `zext i32 %x to i64` + `icmp ugt i32 %x, K` into:
      $rD = COPY/MOV_rr $rS
      $rD = SLL_ri $rD, 32
      $rD = SRL_ri $rD, 32
      JUGT_ri_32 $wS, K, %bb.T
    The shifts break the verifier's register-id link between $rD and $rS, so
    narrowing $wS at the branch does not narrow the 64-bit index $rD. Since
    $rD's low 32 bits equal $wS and its upper 32 bits are zero, branching on
    $rD (for non-negative unsigned/equality immediates) or $wD preserves exact
    semantics while narrowing $rD directly.
    """
    if 'body:             |' not in document:
        return document, []
    head, body = document.split('body:             |', 1)
    blocks = shaping.machine_blocks(body)
    copy_re = re.compile(
        r'^\s*\$r(\d+) = (?:COPY|MOV_rr) (?:killed )?\$r(\d+)\b'
    )
    sll_re = re.compile(
        r'^\s*\$r(\d+) = SLL_ri (?:killed )?\$r(\d+), 32\b'
    )
    srl_re = re.compile(
        r'^\s*\$r(\d+) = SRL_ri (?:killed )?\$r(\d+), 32\b'
    )
    j32_re = re.compile(
        r'^(\s*)(J(?:EQ|NE|UGT|UGE|ULT|ULE|SGT|SGE|SLT|SLE))_ri_32 '
        r'(?:killed )?\$w(\d+),\s*(-?\d+),\s*(%bb\.\d+)(.*)$'
    )
    killed_re = re.compile(r'\bkilled \$[rw](\d+)\b')
    unsigned_ops = {'JEQ', 'JNE', 'JUGT', 'JUGE', 'JULT', 'JULE'}
    changes = []
    for blk_id, data in blocks.items():
        lines = data['lines']
        copied_from = {}
        pending_sll = {}
        zext_of = {}
        new_lines = list(lines)
        for i, line in enumerate(lines):
            stripped = line.lstrip()
            if not stripped or stripped.startswith(('DBG_', 'liveins:', 'successors:')):
                continue
            m_j = j32_re.match(line)
            if m_j:
                indent, op, src_s, imm_s, target, tail = m_j.groups()
                src = int(src_s)
                imm = int(imm_s)
                dst = next((d for d, s in zext_of.items() if s == src), None)
                if dst is not None:
                    clean_tail = re.sub(rf',\s*implicit (?:killed )?\$r{src}\b', '', tail)
                    if op in unsigned_ops and 0 <= imm <= 0x7fffffff:
                        new_line = f'{indent}{op}_ri $r{dst}, {imm}, {target}{clean_tail}'
                    else:
                        new_line = f'{indent}{op}_ri_32 $w{dst}, {imm}, {target}{clean_tail}'
                    new_lines[i] = new_line
                    changes.append(dict(block=blk_id, src=src, dst=dst,
                                        old=stripped, new=new_line.lstrip()))
            m_copy = copy_re.match(line)
            m_sll = sll_re.match(line)
            m_srl = srl_re.match(line)
            _, defs = shaping.register_effects(line)
            if re.search(r"\b(?:CALL|JALX?)\b", line):
                defs |= set(range(6))
            killed_regs = {int(x) for x in killed_re.findall(line)}
            if m_sll and int(m_sll[1]) == int(m_sll[2]):
                d = int(m_sll[1])
                s = copied_from.get(d)
                kill_set = (defs | killed_regs) - {d}
                copied_from = {k: v for k, v in copied_from.items() if k != d and v != d and k not in kill_set and v not in kill_set}
                zext_of = {k: v for k, v in zext_of.items() if k != d and v != d and k not in kill_set and v not in kill_set}
                pending_sll = {k: v for k, v in pending_sll.items() if k != d and v != d and k not in kill_set and v not in kill_set}
                if s is not None and s not in kill_set:
                    pending_sll[d] = s
                continue
            if m_srl and int(m_srl[1]) == int(m_srl[2]):
                d = int(m_srl[1])
                s = pending_sll.pop(d, None)
                kill_set = (defs | killed_regs) - {d}
                copied_from = {k: v for k, v in copied_from.items() if k != d and v != d and k not in kill_set and v not in kill_set}
                zext_of = {k: v for k, v in zext_of.items() if k != d and v != d and k not in kill_set and v not in kill_set}
                pending_sll = {k: v for k, v in pending_sll.items() if k != d and v != d and k not in kill_set and v not in kill_set}
                if s is not None and s not in kill_set:
                    zext_of[d] = s
                continue
            if m_copy:
                d, s = int(m_copy[1]), int(m_copy[2])
                kill_set = defs | killed_regs
                copied_from = {k: v for k, v in copied_from.items() if k != d and v != d and k not in kill_set and v not in kill_set}
                zext_of = {k: v for k, v in zext_of.items() if k != d and v != d and k not in kill_set and v not in kill_set}
                pending_sll = {k: v for k, v in pending_sll.items() if k != d and v != d and k not in kill_set and v not in kill_set}
                if d != s and s not in killed_regs:
                    copied_from[d] = s
                continue
            inval = defs | killed_regs
            if inval:
                copied_from = {k: v for k, v in copied_from.items() if k not in inval and v not in inval}
                zext_of = {k: v for k, v in zext_of.items() if k not in inval and v not in inval}
                pending_sll = {k: v for k, v in pending_sll.items() if k not in inval and v not in inval}
        data['lines'] = new_lines
    if not changes:
        return document, []
    rendered = '\n'.join(
        line for data in blocks.values() for line in [data['label'], *data['lines']]
    )
    return head + 'body:             |\n' + rendered + '\n', changes



def frame_root_lifetime_valid(blocks, spill, root, root_uses, reloads):
    """Check each reachable spill/root/reload event in instruction order.

    Unrelated instructions cannot change the three states: before the spill,
    after the spill, or after a later write to its source cell.
    """
    events = {}
    root_ref = re.compile(r'%stack\.' + str(root) + r'(?!\d)')
    for block, index, line in root_uses:
        if line.lstrip().startswith('ST') and root_ref.search(line):
            events.setdefault(block, {})[index] = 2
    for block, index in reloads:
        positions = events.setdefault(block, {})
        positions[index] = positions.get(index, 0) | 4
    positions = events.setdefault(spill[0], {})
    positions[spill[1]] = positions.get(spill[1], 0) | 1
    ordered = {block: sorted(positions.items())
               for block, positions in events.items()}
    queue, seen = deque([(next(iter(blocks)), 0)]), set()
    while queue:
        block, state = queue.popleft()
        if (block, state) in seen:
            continue
        seen.add((block, state))
        for _, event in ordered.get(block, ()):
            if event & 1:
                state = 1
            elif event & 2 and state:
                state = 2
            if event & 4 and state != 1:
                return False
        queue.extend((target, state) for target in blocks[block]['successors'])
    return True


def compact_arm64_mir_locations(text):
    """Keep outer instruction locations and complete variable debug scopes.

    Debug intrinsics and machine debug pseudos retain their inline chains so
    their local variables still refer to the matching subprogram. Ordinary
    instructions retain their outermost file, line, column and subprogram.
    """
    definition = re.compile(r'^  !(\d+) = (.*)$', re.M)
    nodes = dict(definition.findall(text))
    outer = {}
    for node, value in nodes.items():
        if not value.startswith('!DILocation('):
            continue
        root = node
        while inline := re.search(r'inlinedAt: !(\d+)', value):
            root = inline[1]
            value = nodes[root]
        outer[node] = root
    location = re.compile(r'"(?:\\.|[^"\\])*"|(?P<prefix>debug-location |!dbg )!(?P<node>\d+)')
    lines = []
    for line in text.splitlines():
        code = line.lstrip()
        debug = (code.startswith(('DBG_', '#dbg_')) or
                 re.match(r'\s*(?:(?:tail|musttail|notail) )?call\b.*@llvm\.dbg\.', line))
        if not debug:
            line = location.sub(lambda m: m['prefix'] + '!' + outer.get(m['node'], m['node'])
                                if m['node'] else m[0], line)
        lines.append(line)
    text = '\n'.join(lines) + '\n'
    reference = re.compile(r'"(?:\\.|[^"\\])*"|!(\d+)')

    def references(value):
        return [m[1] for m in reference.finditer(value) if m[1]]

    keep, pending = set(), references(definition.sub('', text))
    while pending:
        node = pending.pop()
        if node not in keep:
            keep.add(node)
            pending.extend(references(nodes.get(node, '')))
    return ''.join((line + '\n' if match[1] in keep else '')
                   if (match := definition.fullmatch(line)) else line + '\n'
                   for line in text.splitlines())


def frame_measurement_mir(text):
    """Remove debug tracking from temporary frame measurement input only.

    Flattening hundreds of thousands of locations onto a few outer scopes
    makes metadata tracking expensive during MIR parsing. Debug operands do
    not determine frame allocation. Keep every executable instruction, frame
    object, memory annotation and non-debug metadata reference unchanged;
    final emission separately retains the outer source locations.
    """
    definitions = re.compile(r'^  !(\d+) = (.*)$', re.M)
    nodes = dict(definitions.findall(text))
    locations = {node for node, value in nodes.items()
                 if value.startswith('!DILocation(')}
    # Loop tuples mix semantic options with optional source locations. Drop
    # only those debug operands, which otherwise retain entire variable scopes.
    operand = re.compile(r'"(?:\\.|[^"\\])*"|,\s*!(\d+)')
    reference = re.compile(r'"(?:\\.|[^"\\])*"|!(\d+)')
    pending = re.findall(r'!llvm\.loop !(\d+)', text)
    seen = set()
    while pending:
        node = pending.pop()
        if node in seen:
            continue
        seen.add(node)
        value = nodes.get(node, '')
        if not re.match(r'(?:distinct )?!\{', value):
            continue
        value = operand.sub(lambda m: '' if m[1] in locations else m[0], value)
        nodes[node] = value
        pending.extend(m[1] for m in reference.finditer(value)
                       if m[1] and m[1] not in locations)
    text = definitions.sub(lambda m: '  !' + m[1] + ' = ' + nodes[m[1]], text)
    annotation = re.compile(
        r'"(?:\\.|[^"\\])*"|(?P<debug>(?:,)?(?: debug-location | !dbg )!(?:\d+|DILocation\())')
    parentheses = re.compile(r'"(?:\\.|[^"\\])*"|[()]')
    lines = []
    for line in text.splitlines():
        code = line.lstrip()
        if (code.startswith(('DBG_', '#dbg_', '!llvm.dbg.cu =')) or
                re.match(r'\s*(?:(?:tail|musttail|notail) )?call void @llvm\.dbg\.[A-Za-z0-9_.]+\(', line)):
            continue
        pieces, cursor = [], 0
        for match in annotation.finditer(line):
            if match.start() < cursor or not match['debug']:
                continue
            pieces.append(line[cursor:match.start()])
            cursor = match.end()
            if line[cursor - 1] == '(':
                depth = 1
                for token in parentheses.finditer(line, cursor):
                    depth += (token[0] == '(') - (token[0] == ')')
                    if not depth:
                        cursor = token.end()
                        break
                if depth:
                    raise ValueError('Unterminated inline debug location in frame measurement')
        lines.append(''.join(pieces) + line[cursor:])
    return compact_arm64_mir_locations('\n'.join(lines) + '\n')



def widen_u32_spill_slots(document, *, only_slots=None):
    """Give 4-byte spill slots dedicated 8-byte stack slots so sibling u32 writes cannot demote them to STACK_MISC."""
    if 'body:             |' not in document:
        return document, []
    head, body = document.split('body:             |', 1)
    decl_re = re.compile(
        r'(^  - \{ id: (\d+),[^\n]*type: spill-slot, offset: 0, size:) 4, alignment: [48],', re.M)
    widened = []
    def repl(m):
        sid = int(m[2])
        if only_slots is not None and sid not in only_slots:
            return m[0]
        widened.append(sid)
        return f'{m[1]} 8, alignment: 8,'
    new_head = decl_re.sub(repl, head)
    if not widened:
        return document, []
    return new_head + 'body:             |' + body, sorted(widened)


def compact_large_frame(source, before, shaped, command, tool, changes):
    frame = source.with_suffix('.arm64-frame.mir')
    measurement = source.with_suffix('.arm64-frame-input.mir')
    measurement.write_text(frame_measurement_mir(shaped.read_text()))
    tool([*command, '-start-before=prologepilog', '-stop-after=prologepilog',
          measurement, '-o', frame], frame)
    measurement.unlink()
    frame_sizes = list(map(int, re.findall(r'^  stackSize: +(\d+)$', frame.read_text(), re.M)))
    frame.unlink()
    if frame_sizes and max(frame_sizes) > 512:
        from scalar_payload_layout import layout_scalar_payloads
        before_docs, payloads = layout_scalar_payloads(
            before.read_text().split('\n---\n'), shaping.machine_blocks, shaping.register_effects,
            preserve_ordered_comparisons=False, include_private_cells=True,
            preserve_discriminator_widths=True)
        if payloads:
            changes.append(dict(arm64_initial_frame_sizes=frame_sizes, scalar_payload_layout=payloads))
            for index, document in enumerate(before_docs):
                if 'body:             |' not in document:
                    continue
                document, early_comparisons = shaping.rematerialize_comparison_spills(document)
                if early_comparisons:
                    changes.append(dict(document=index, arm64_early_comparisons=early_comparisons))
                document, initial_byte_lifetimes = shaping.narrow_byte_frame_lifetimes(
                    document, full_width=True, preserve_discriminators=True)
                if initial_byte_lifetimes:
                    changes.append(dict(document=index, arm64_initial_byte_lifetimes=initial_byte_lifetimes))
                document, initial_u32_cells = narrow_u32_frame_cells(document, preserve_discriminators=True)
                if initial_u32_cells:
                    changes.append(dict(document=index, arm64_initial_u32_cells=initial_u32_cells))
                document, zeros = shaping.fold_zero_frame_storage(document)
                document, narrowed = shaping.narrow_scalar_storage(document, indexed_uses=True)
                document, fixed = shaping.rematerialize_fixed_frame_values(document)
                if fixed:
                    changes.append(dict(document=index, fixed_frame_values=fixed))
                document, rematerialized = shaping.rematerialize_frame_values(document, sparse_root_walk=True, byte_roots=True, word_roots=True)
                document, constants = shaping.rematerialize_frame_constants(document, narrow_cells=True)
                if constants:
                    changes.append(dict(document=index, rematerialized_frame_constants=constants))
                document, u32_cells = narrow_u32_frame_cells(document, preserve_discriminators=True)
                if u32_cells:
                    changes.append(dict(document=index, arm64_prepack_u32_cells=u32_cells))
                document, early_lifetimes = shaping.rematerialize_frame_values(document, lifetimes=True, byte_roots=True, word_roots=True)
                if early_lifetimes:
                    changes.append(dict(document=index, arm64_early_lifetimes=early_lifetimes))
                document, early_addresses = shaping.rematerialize_frame_values(document, lifetimes=True, global_addresses=True, byte_roots=True, word_roots=True)
                if early_addresses:
                    changes.append(dict(document=index, arm64_early_addresses=early_addresses))
                document, reused = shaping.reuse_frame_storage(document, full_width_bytes=True)
                before_docs[index], _ = shaping.prefer_loop_exit_fallthrough(document)
            shaped.write_text(shaping.compact_mir_debug('\n---\n'.join(before_docs)))
            packed2, packing2 = shaping.automatic(
                shaped, changes, comparison_spills=True, preserve_access_widths=True,
                live_byte_ranges=True, byte_roots=True, word_roots=True,
                separate_discriminator_slots=True, shared_fields=frame_root_lifetime_valid)
            changes.extend(packing2)
            docs2 = packed2.split('\n---\n')
            for index, document in enumerate(docs2):
                if 'body:             |' not in document:
                    continue
                document, byte_lifetimes = shaping.narrow_byte_frame_lifetimes(
                    document, full_width=True, preserve_discriminators=True)
                if byte_lifetimes:
                    changes.append(dict(document=index, arm64_byte_frame_lifetimes=byte_lifetimes))
                document, _ = shaping.pack_byte_frame_storage(document)
                document, byte_storage = shaping.reuse_frame_storage(document, full_width_bytes=True)
                if byte_storage:
                    changes.append(dict(document=index, arm64_byte_storage=byte_storage))
                document, zext_cmp = redirect_zext32_compare(document)
                if zext_cmp:
                    changes.append(dict(document=index, redirect_zext32_compare=zext_cmp))
                docs2[index] = document
            # Prevent prologepilog from packing two 4-byte spills into the same 8-byte BPF stack slot
            # (a 32-bit write to fp-(8k+4) demotes the sibling fp-(8k+8) slot to STACK_MISC in the BPF verifier).
            cand_docs = list(docs2)
            widened_records = []
            for index, document in enumerate(cand_docs):
                if 'body:             |' not in document:
                    continue
                cand_doc, w_slots = widen_u32_spill_slots(document)
                if w_slots:
                    cand_docs[index] = cand_doc
                    widened_records.append(dict(document=index, arm64_widened_u32_spills=w_slots))
            if widened_records:
                cand_text = '\n---\n'.join(cand_docs)
                measurement.write_text(frame_measurement_mir(cand_text))
                tool([*command, '-start-before=prologepilog', '-stop-after=prologepilog',
                      measurement, '-o', frame], frame)
                measurement.unlink()
                cand_sizes = list(map(int, re.findall(r'^  stackSize: +(\d+)$', frame.read_text(), re.M)))
                frame.unlink()
                if not cand_sizes or max(cand_sizes) <= 512:
                    docs2 = cand_docs
                    changes.extend(widened_records)
                else:
                    # Fallback: widen only 4-byte spill slots whose reloads reach a tag compare (0..15).
                    tag_docs = list(docs2)
                    tag_records = []
                    for index, document in enumerate(tag_docs):
                        if 'body:             |' not in document:
                            continue
                        tbody = document.split('body:             |', 1)[1]
                        tslots = tag_compare_slots(tbody)
                        if not tslots:
                            continue
                        tdoc, w_slots = widen_u32_spill_slots(document, only_slots=tslots)
                        if w_slots:
                            tag_docs[index] = tdoc
                            tag_records.append(dict(document=index, arm64_widened_tag_u32_spills=w_slots))
                    if tag_records:
                        tag_text = '\n---\n'.join(tag_docs)
                        measurement.write_text(frame_measurement_mir(tag_text))
                        tool([*command, '-start-before=prologepilog', '-stop-after=prologepilog',
                              measurement, '-o', frame], frame)
                        measurement.unlink()
                        tag_sizes = list(map(int, re.findall(r'^  stackSize: +(\d+)$', frame.read_text(), re.M)))
                        frame.unlink()
                        if not tag_sizes or max(tag_sizes) <= 512:
                            docs2 = tag_docs
                            changes.extend(tag_records)
            shaped.write_text('\n---\n'.join(docs2))
