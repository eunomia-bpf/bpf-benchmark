"""Count a clamped native qword copy without changing its memory operations."""
import re


def _unchanged_between(body, join, target, register, addressed, branches, isa):
    """Prove every CFG predecessor path reaches the clamp join unchanged."""
    at = {i.addr: n for n, i in enumerate(body)}
    parents = [[] for _ in body]
    for n, i in enumerate(body):
        destinations = []
        if i.mnemonic.startswith('j'):
            if not i.operands or not isa.has_direct_branch_target(i.operands[0]):
                return False
            destination = at.get(isa.branch_target(i.operands[0]))
            if destination is not None:
                destinations.append(destination)
        if i.mnemonic not in {'jmp', 'ret'} and n + 1 < len(body):
            destinations.append(n + 1)
        for destination in destinations:
            parents[destination].append(n)
    pending = list(parents[target])
    visited = set()
    found = False
    while pending:
        n = pending.pop()
        if n in visited:
            continue
        visited.add(n)
        i = body[n]
        if i.addr in addressed or any(source not in at for source in branches.get(i.addr, ())):
            return False
        if i.mnemonic.startswith('j') or i.mnemonic in {'cmp', 'test'}:
            pass
        elif i.mnemonic in {'mov', 'lea', 'add'}:
            dst = isa.reg_info(i.operands[0]) if i.operands else None
            if dst and dst[0] == register:
                return False
        else:
            return False
        if n == join:
            found = True
            continue
        if not parents[n]:
            return False
        pending.extend(parents[n])
    return found


def lower_word_copies(text, bodies, *, isa, incoming):
    branches = {}
    addressed = set()
    for body in bodies:
        for i in body:
            if i.mnemonic.startswith('j') and i.operands and isa.has_direct_branch_target(i.operands[0]):
                branches.setdefault(isa.branch_target(i.operands[0]), set()).add(i.addr)
            target = isa.code_address(i)
            if target is not None:
                addressed.add(target)
    for body in bodies:
        if any(isa.is_indirect_branch(i) for i in body):
            continue
        for n in range(3, len(body) - 7):
            zero, compare, small = body[n-3:n]
            reset, load, store, advance, ahead, bound, back = body[n:n+7]
            if [i.mnemonic for i in body[n-3:n+7]] != [
                    'xor', 'cmp', 'jb', 'xor', 'mov', 'mov', 'add',
                    'lea', 'cmp', 'jbe']:
                continue
            if any(i.reloc_symbol is not None for i in body[n-3:n+7]):
                continue
            counter = isa.reg_info(zero.operands[0])
            length = isa.reg_info(compare.operands[0])
            scratch = isa.reg_info(ahead.operands[0])
            if (counter is None or counter[1:] != (32, 0)
                    or length is None or length[1:] != (32, 0)
                    or scratch is None or scratch[1:] != (32, 0)
                    or len({counter[0], length[0], scratch[0]}) != 3
                    or zero.operands != (zero.operands[0],) * 2
                    or reset.operands != zero.operands
                    or compare.operands[1] != '0x8'
                    or isa.branch_target(small.operands[0]) != body[n+7].addr
                    or isa.branch_target(back.operands[0]) != load.addr
                    or branches.get(load.addr) != {back.addr}
                    or addressed.intersection(i.addr for i in body[n-3:n+7])
                    or incoming.intersection(i.addr for i in body[n-3:n+7]
                                             if i is not load)):
                continue
            if (not isa.is_mem(load.operands[1])
                    or not isa.is_mem(store.operands[0])
                    or isa.reg_info(load.operands[0]) != (scratch[0], 64, 0)
                    or store.operands[1] != load.operands[0]
                    or isa.operand_width(load.operands[1]) != 64
                    or isa.operand_width(store.operands[0]) != 64
                    or isa.reg_info(advance.operands[0]) != (counter[0], 64, 0)
                    or advance.operands[1] != '0x8'
                    or bound.operands != (ahead.operands[0], compare.operands[0])):
                continue
            source, si, ss, sd = isa.parse_mem_terms(load.operands[1])
            dest, di, ds, dd = isa.parse_mem_terms(store.operands[0])
            ab, ai, ass, ad = isa.parse_mem_terms(ahead.operands[1])
            if (si != counter[0] or di != counter[0] or ss or ds or sd or dd
                    or ab != counter[0] or ai != 'X86_REG_NONE' or ad != 8
                    or {source, dest} & {counter[0], length[0], scratch[0]}):
                continue
            # Prove a local, single-entry unsigned clamp. Both sides join
            # before the copy, and no intervening instruction changes length.
            maximum = None
            for k in range(n-3):
                clamp = body[k:k+5]
                if len(clamp) != 5:
                    continue
                cmp, branch, memory, assign, join = clamp
                if ([i.mnemonic for i in clamp[:4]] != ['cmp', 'jb', 'mov', 'mov']
                        or cmp.operands[0] != compare.operands[0]
                        or not isa.is_int(cmp.operands[1])
                        or not isa.is_int(assign.operands[1])
                        or assign.operands[0] != compare.operands[0]
                        or isa.branch_target(branch.operands[0]) != join.addr):
                    continue
                top = isa.parse_int(cmp.operands[1])
                if not 8 <= top <= 4096 or isa.parse_int(assign.operands[1]) != top - 1:
                    continue
                if (not isa.is_mem(memory.operands[0])
                        or not isa.is_int(memory.operands[1])
                        or isa.parse_int(memory.operands[1]) != top - 1):
                    continue
                # Incoming destinations alone suffice here: the sole allowed
                # join is separately checked to have no additional predecessors.
                allowed = {branch.addr}
                join_sources = branches.get(join.addr, set())
                region = body[k+1:n-3]
                if join_sources != allowed or join.addr in addressed:
                    continue
                safe = not any(i.addr in incoming for i in region if i is not join)
                for i in body[k+4:n-3]:
                    if i.mnemonic.startswith('j') or i.mnemonic in {'cmp', 'test'}:
                        continue
                    dst = isa.reg_info(i.operands[0]) if i.operands else None
                    if i.mnemonic not in {'mov', 'lea', 'add'} or (dst and dst[0] == length[0]):
                        safe = False
                        break
                if not safe:
                    safe = _unchanged_between(body, k+4, n-3, length[0], addressed, branches, isa)
                if safe:
                    maximum = top - 1
                    break
            if maximum is None:
                continue
            begin = f'x86_l_{load.addr:x}:'
            finish = f'x86_l_{body[n+7].addr:x}:'
            if text.count(begin) != 1 or text.count(finish) != 1:
                continue
            start, end = text.index(begin), text.index(finish)
            original = text[start:end]
            branch_pattern = (rf'\tX86_SIM_X86_(?:SUB_)?JCC\(X86_CC_BE, '
                              rf'0x{back.addr:x}, 0x{load.addr:x}, x86_l_{load.addr:x}\);')
            original, removed = re.subn(branch_pattern, '', original)
            if removed != 1:
                continue
            # Each native access, ADD and CMP remains in order. The original
            # guard establishes length >= 8; the clamp prevents 32-bit wrap.
            # Numeric iteration yields 0 <= index < length / 8. The proven
            # native clamp puts index inside this power-of-two mask, so it
            # preserves every index while making its interval explicit in B.
            prefix = '\n'.join([
                '{', f'\t__u32 __x86_word_limit = (__u32)X86_SIM_L_READ_REG({length[0]});',
                '\tint __x86_word_iter;',
                '\tbpf_for(__x86_word_iter, 0, __x86_word_limit / 8U) {',
                f'\tX86_SIM_L_WRITE_REG_WIDTH({counter[0]}, (__u64)((__u32)__x86_word_iter & {((1 << maximum.bit_length()) - 1) // 8}U) * 8ULL, X86_WIDTH_64);',
            ])
            suffix = '\n'.join([
                '\t}',
                f'\tX86_SIM_L_WRITE_REG_WIDTH({counter[0]}, __x86_word_limit & ~7U, X86_WIDTH_64);',
                '}\n',
            ])
            text = text[:start] + prefix + '\n' + original + suffix + text[end:]
    return text
