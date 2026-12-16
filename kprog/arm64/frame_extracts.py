"""Share immutable private-word snapshots used by scalar field spill lifetimes."""
import re
from collections import defaultdict

from verifier_shaping import register_effects


def shared_extract_plans(blocks, groups, first_slot, lifetime_valid):
    """Retain the exact loaded word once for several independently saved fields."""
    facts = {}
    frame = r'%stack\.\d+(?:\.[\w.]+)?, \d+'
    store = re.compile(r'\s*STW32 (?:killed )?\$w(\d+), ' + frame +
                       r'(?:, debug-location !\d+)?(?: :: .*)?')
    reload = re.compile(r'\s*(?:dead )?\$w(\d+) = LDW32 ' + frame +
                        r'(?:, implicit-def \$r\1)?(?:, debug-location !\d+)?(?: :: .*)?')
    for n, block in blocks.items():
        values = {}
        for i, line in enumerate(block['lines']):
            saved = store.fullmatch(line)
            if saved and int(saved[1]) in values:
                facts[n, i] = values[int(saved[1])]
            code = line.split(' :: ', 1)[0].split(', debug-location', 1)[0]
            code = re.sub(r', (?:implicit-def|implicit)(?: killed| dead)? \$[rw]\d+', '', code)
            lhs = re.fullmatch(r'\s*\$([rw])(\d+) = (.*)', code)
            expression = None
            if lhs:
                lane, dest, op = lhs.groups()
                dest = int(dest)
                if lane == 'r' and re.fullmatch(r'LDD ' + frame, op):
                    expression = ((n, i), dest, (), True)
                elif (copy := re.fullmatch(
                        r'(COPY|MOV_rr|MOV_rr_32|MOV_32_64) (?:killed )?\$([rw])(\d+)', op)):
                    source = values.get(int(copy[3]))
                    if source:
                        site, register, ops, full = source
                        if lane == 'w' or copy[2] == 'w':
                            ops = (*ops, ('w', 'MOV_rr_32', None))
                            full = copy[1] in {'MOV_rr_32', 'MOV_32_64'}
                        expression = site, register, ops, full
                elif (operation := re.fullmatch(
                        r'(SRL_ri(?:_32)?|AND_ri(?:_32)?) (?:killed )?\$([rw])(\d+), (-?\d+)', op)):
                    source = values.get(int(operation[3]))
                    width = 32 if operation[1].endswith('_32') else 64
                    immediate = int(operation[4])
                    if (source and (width == 32 or source[3]) and
                            (not operation[1].startswith('SRL') or 0 <= immediate < width)):
                        expression = source[0], source[1], (*source[2],
                            ('w' if width == 32 else 'r', operation[1], immediate)), True
            _, definitions = register_effects(line)
            if re.search(r'\b(?:JALX?|CALL)\b', line):
                definitions |= set(range(6))
            for reg in definitions:
                values.pop(reg, None)
            if lhs and expression:
                values[dest] = expression

    candidates = defaultdict(list)
    for web, group in enumerate(groups):
        stores = [(n, i) for n, i, written, _, _ in group if written]
        loads = [(n, i) for n, i, written, _, _ in group if not written]
        if (len(stores) != 1 or not loads or
                any(width != 4 or offset != group[0][3] or
                    re.search(r'\b(?:volatile|atomic)\b', blocks[n]['lines'][i])
                    for n, i, _, offset, width in group) or
                any(not reload.fullmatch(blocks[n]['lines'][i]) for n, i in loads)):
            continue
        expression = facts.get(stores[0])
        if expression:
            candidates[expression[0]].append((web, stores[0], loads, expression))

    plans, snapshots, records = {}, {}, []
    for site, possible in sorted(candidates.items()):
        snapshot = first_slot + len(snapshots)
        root_uses = [(site[0], site[1], f'    STD $r0, %stack.{snapshot}, 0')]
        valid = [candidate for candidate in possible if lifetime_valid(
            blocks, candidate[1], snapshot, root_uses, set(candidate[2]))]
        # A shared capture replaces at least two independent field captures.
        if len(valid) < 2:
            continue
        snapshots[site] = snapshot, valid[0][3][1]
        for web, spill, reloads, expression in valid:
            plans[web] = snapshot, expression[2]
            records.append(dict(web=web, snapshot=snapshot, root_block=site[0],
                                root_instruction=site[1], store=spill,
                                reloads=reloads, operations=expression[2]))
    return plans, snapshots, records


def extract_reload(line, snapshot, operations):
    """Rebuild one zero-extending word reload using only its destination."""
    destination = re.search(r'\$w(\d+) = LDW32', line)
    if destination is None:
        raise ValueError('Shared field snapshot requires a word reload')
    reg = destination[1]
    debug = re.search(r', debug-location !\d+', line)
    suffix = debug[0] if debug else ''
    lines = [f'    $r{reg} = LDD %stack.{snapshot}, 0{suffix}']
    for lane, opcode, immediate in operations:
        operand = f', {immediate}' if immediate is not None else ''
        full_def = f', implicit-def $r{reg}' if lane == 'w' else ''
        lines.append(f'    ${lane}{reg} = {opcode} ${lane}{reg}{operand}{full_def}{suffix}')
    lines.append(f'    $w{reg} = MOV_rr_32 $w{reg}, implicit-def $r{reg}{suffix}')
    return '\n'.join(lines)
