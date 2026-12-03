"""Shape specialized LLVM IR and its private frame for stock BPF checking.

The ISA adapters supply their existing frontend flags. Native compilation
continues to consume the original frontend, before these B-only passes.
"""
from pathlib import Path
from collections import deque
from functools import cache
import argparse
import json
import re
import shutil
import sys

from trusted_generation import packet_bounds_compiler

ROOT = Path(__file__).resolve().parents[1]


def memory_map_bindings(bindings, *, arch):
    """Carry each native map's existing identity and direct-value base into B."""
    from trusted_generation import elf_symbol, c_symbol_aliases

    names = set()
    for binding in bindings:
        symbol, offset = binding['native_symbol'], binding['value_offset']
        if arch == 'x86':
            if elf_symbol(symbol) in names:
                raise ValueError('invalid/duplicate trusted native map symbol')
            if offset is not None and (type(offset) is not int or not 0 <= offset <= 0xffffffff):
                raise ValueError('trusted map value offset must be null or u32')
        names.add(symbol)
    idents = c_symbol_aliases([b['native_symbol'] for b in bindings],
                             f'__{arch}_trusted_map_') if bindings else {}
    # The bound extern already includes the capsule's direct-value base;
    # relocations remain relative to it, so do not add that base a second time.
    pointers = {b['native_symbol']: (b['value_offset'] is not None, idents[b['native_symbol']])
                for b in bindings}
    return names, idents, pointers


def memory_map_declarations(names, idents, referenced, *, arch):
    """Declare only the map identities referenced by the native instruction stream."""
    from trusted_generation import native_map_label

    lines = []
    for symbol in sorted(names & referenced):
        ident = idents[symbol]
        label = native_map_label(symbol) if arch == 'x86' else symbol
        alias = '' if ident == label else ' __asm__(' + json.dumps(label) + ')'
        lines.append(f'extern __u8 {ident}[]{alias} __ksym;')
    return lines


def readonly_load_declarations(objects: list[tuple[str, bytes]]) -> list[str]:
    """Represent immutable native bytes as finite C values at their exact offsets.

    The compile-time base choice preserves object identity. Each unrepresented
    address or access width retains the ordinary memory operation.
    """
    lines = []
    for name, data in objects:
        lines.extend([
            f"static __always_inline __u64 {name}_value(__u64 offset, __u8 width)",
            "{", "\tswitch (width) {",
        ])
        for width in (1, 2, 4, 8):
            lines.append(f"\tcase {width}: switch (offset) {{")
            for offset in range(len(data) - width + 1):
                lines.extend([
                    f"\tcase {offset}: {{",
                    "\t\t__u64 value = 0;",
                    f"\t\tKPROG_C_COPY_BYTES(&value, {name} + {offset}, {width});",
                    '\t\tKPROG_C_VALUE_BARRIER_VAR(value);',
                    "\t\treturn value;", "\t}",
                ])
            lines.append("\t} break;")
        lines.extend([
            "\t}",
            f"\treturn KPROG_X86_MEM_LOAD((const __u8 *){name} + offset, width);",
            "}", "",
        ])
    if objects:
        lines.extend([
            "#define X86_SIM_L_NATIVE_DATA_LOAD_DECL(RESULT, BASE, OFF, WIDTH) \\",
            "   const void *__x86_ro_base = (BASE); __u64 __x86_ro_off = (OFF); \\",
            "   __u8 __x86_ro_width = (WIDTH); __u64 RESULT; \\",
        ])
        for name, _ in objects:
            lines.extend([
                "   if (__builtin_constant_p((__u64)(long)__x86_ro_base - "
                f"(__u64)(long){name})) \\",
                f"       RESULT = {name}_value("
                f"(__u64)(long)__x86_ro_base - (__u64)(long){name} + "
                "__x86_ro_off, __x86_ro_width); else \\",
            ])
        lines.extend([
            "       RESULT = KPROG_X86_MEM_LOAD("
            "KPROG_PTR_ADD64_BITS(__x86_ro_base, __x86_ro_off), __x86_ro_width);",
            "#define X86_SIM_L_NATIVE_DATA_LOAD_INTO(OUTPUT, BASE, OFF, WIDTH) \\",
            "   do { X86_SIM_L_NATIVE_DATA_LOAD_DECL(__x86_ro_into, BASE, OFF, WIDTH) \\",
            "        (OUTPUT) = __x86_ro_into; } while (0)",
            "#undef X86_SIM_L_NATIVE_DATA_LOAD",
            "#define X86_SIM_L_NATIVE_DATA_LOAD(BASE, OFF, WIDTH) \\",
            "   ({ X86_SIM_L_NATIVE_DATA_LOAD_DECL(__x86_ro_value, BASE, OFF, WIDTH) \\",
            "      __x86_ro_value; })", "",
        ])
    return lines



def fault_recovered_load(insn, indent, *, isa):
    """Render the existing x86 native-link recovery entry from decoded P facts.

    The ISA adapter supplies register lanes and addressing expressions. The
    shaping header preserves typed and stack reads and the native fault result.
    """
    # native_link/src/x86.rs:x86_load_sites marks every memory-to-GPR
    # read except a destination in the RSP family. Reconstruct that rule
    # for MOV reads from the decoded P, including its partial-register lane.
    if (insn.mnemonic in {"mov", "movabs", "movzx", "movsx", "movsxd"} and
            len(insn.operands) == 2 and isa.reg_info(insn.operands[0]) is not None and
            isa.reg_info(insn.operands[0])[0] != "X86_RSP" and isa.is_mem(insn.operands[1])):
        dst, width, shift = isa.reg_info(insn.operands[0])
        memory = insn.operands[1]
        signed = int(insn.mnemonic in {"movsx", "movsxd"})
        return (f"{indent}if (!x86_sim_inline_fault_load(&__x86_inline_bindings, "
                     f"{dst}, {isa.mem_base_reg(memory)}, {isa.WIDTH_CONST[isa.operand_width(memory)]}, "
                     f"{isa.WIDTH_CONST[width]}, {shift}, {signed}, {isa.mem_aux(memory)}, "
                     f"x86_simm({isa.c_u64(isa.mem_disp(memory))}))) {{")
    return None


def memory_access_typing(frontend, lowered, run, *, arch, bounds_compiler=None):
    command = [bounds_compiler or packet_bounds_compiler(), frontend, '-o', lowered]
    if arch == 'arm64':
        command.extend(['--stack-arena', 'union.anon'])
    run(command)


def compact_mir_debug(text):
    """Merge handler debug locations while preserving function and file identity."""
    definition = re.compile(r'^  !(\d+) = (.*)$', re.M)
    reference = re.compile(r'"(?:\\.|[^"\\])*"|!(\d+)')
    nodes = dict(definition.findall(text))

    def references(value):
        return [m[1] for m in reference.finditer(value) if m[1]]

    for n, value in list(nodes.items()):
        if '!DISubprogram(' not in value:
            continue
        retained = re.search(r'retainedNodes: !(\d+)', value)
        if retained:
            arguments = [r for r in references(nodes[retained[1]])
                         if '!DILocalVariable(' in nodes[r]
                         and re.search(r'arg: [1-9]\d*', nodes[r])]
            nodes[retained[1]] = '!{' + ', '.join('!' + r for r in arguments) + '}'

    scopes, files = {}, {}

    def scope(n):
        if n not in scopes:
            value = nodes[n]
            file = re.search(r'file: !(\d+)', value)
            if '!DISubprogram(' in value:
                scopes[n] = (file[1], n)
            else:
                parent = re.search(r'scope: !(\d+)', value)
                inherited, subprogram = scope(parent[1])
                scopes[n] = (file[1] if file else inherited, subprogram)
        return scopes[n]

    # Handler lexical blocks share their native instruction's source location.
    # Keep the owning subprogram and source file, including inlined call chains.
    for n, value in list(nodes.items()):
        if '!DILocation(' not in value and '!DILabel(' not in value:
            continue
        parent = re.search(r'scope: !(\d+)', value)
        file, subprogram = scope(parent[1])
        replacement = subprogram
        if file != scope(subprogram)[0]:
            replacement = files.setdefault((file, subprogram), parent[1])
            nodes[replacement] = (f'!DILexicalBlockFile(scope: !{subprogram}, '
                                  f'file: !{file}, discriminator: 0)')
        nodes[n] = re.sub(r'scope: !\d+', f'scope: !{replacement}', value)

    canonical, aliases = {}, {}

    def intern(n):
        if n not in aliases:
            value = nodes[n]
            value = re.sub(r'inlinedAt: !(\d+)',
                           lambda m: 'inlinedAt: !' + intern(m[1]), value)
            nodes[n] = value
            aliases[n] = canonical.setdefault(value, n)
        return aliases[n]

    for n, value in nodes.items():
        if value.startswith('!DILocation('):
            intern(n)

    def remap(value):
        return reference.sub(lambda m: '!' + aliases.get(m[1], m[1])
                             if m[1] else m[0], value)

    nodes = {n: remap(value) for n, value in nodes.items()
             if aliases.get(n, n) == n}
    keep, pending = set(), references(remap(definition.sub('', text)))
    while pending:
        n = pending.pop()
        if n not in keep:
            keep.add(n)
            pending.extend(references(nodes.get(n, '')))
    return ''.join(('  !' + m[1] + ' = ' + nodes[m[1]] + '\n'
                    if m[1] in keep else '') if (m := definition.fullmatch(line))
                   else remap(line) + '\n' for line in text.splitlines())


def color_stack_words(accesses, words):
    """Share auxiliary cells only when their native values cannot overlap.

    Each possible write conflicts with every value live across that write and
    with reads in the same instruction, including private memory copies.
    Unknown aliases use every word. A definition kills a value only at a
    fixed unconditional store, intersected across all call contexts.
    """
    words = sorted(words)
    bits = {word: 1 << i for i, word in enumerate(words)}
    full = (1 << len(words)) - 1
    def mask(locations):
        return full if None in locations else sum(bits.get(p, 0) for p in locations)
    reads = {pc: mask(a['reads']) for pc, a in accesses.items()}
    writes = {pc: mask(a['writes']) for pc, a in accesses.items()}
    kills = {pc: mask(a['kills']) for pc, a in accesses.items()}
    before = dict.fromkeys(accesses, 0)
    after = dict(before)
    parents = {pc: set() for pc in accesses}
    for pc, a in accesses.items():
        for target in a['successors']:
            parents[target].add(pc)
    queue = deque(accesses)
    queued = set(queue)
    while queue:
        pc = queue.popleft()
        queued.remove(pc)
        live = 0
        for target in accesses[pc]['successors']:
            live |= before[target]
        after[pc] = live
        incoming = reads[pc] | (live & ~kills[pc])
        if incoming != before[pc]:
            before[pc] = incoming
            for parent in parents[pc] - queued:
                queue.append(parent)
                queued.add(parent)
    neighbors = [0] * len(words)
    def connect(left, right):
        while left:
            bit = left & -left
            left -= bit
            neighbors[bit.bit_length()-1] |= right & ~bit
    for pc in accesses:
        connect(before[pc], before[pc])
        connect(writes[pc], after[pc] | reads[pc])
        connect(after[pc] | reads[pc], writes[pc])
    colors = {}
    for i in sorted(range(len(words)), key=lambda i: (-neighbors[i].bit_count(), i)):
        used = {colors[j] for j in colors if neighbors[i] & (1 << j)}
        color = 0
        while color in used:
            color += 1
        colors[i] = color
    return {word: colors[i] for i, word in enumerate(words)}


def registers(line):
    return {int(n) for n in re.findall(r'\$[rw](\d+)', line)}


def machine_blocks(body):
    blocks, current = {}, None
    for line in body.splitlines():
        match = re.match(r'  bb\.(\d+)[^:]*:', line)
        if match:
            current = int(match[1])
            blocks[current] = dict(label=line, lines=[], successors=[], liveins=set())
        elif current is not None:
            block = blocks[current]
            block['lines'].append(line)
            if line.strip().startswith('successors:'):
                block['successors'] = list(map(int, re.findall(r'%bb\.(\d+)', line)))
            if line.strip().startswith('liveins:'):
                block['liveins'] = registers(line)
    return blocks


@cache
def register_effects(line):
    read_text, definitions = line, set()
    match = re.match(r'\s*(?:dead )?\$[rw](\d+) =', read_text)
    if match:
        definitions.add(int(match[1]))
        read_text = read_text[match.end():]
    definition_pattern = r'(?:implicit-def|\bdef|early-clobber) (?:dead )?\$[rw](\d+)'
    definitions.update(map(int, re.findall(definition_pattern, read_text)))
    read_text = re.sub(definition_pattern, '', read_text)
    used = registers(read_text)
    return used, definitions


def remove_dead_frame_addresses(document):
    """Drop unused pure frame addresses before BPF PEI expands them.

    LLVM 18 can mark the expanded MOV dead although the following ADD uses it.
    Retain every address whose register is read locally or live in a successor.
    """
    head, body = document.split('body:             |', 1)
    blocks = machine_blocks(body)
    removed = []
    for number, block in blocks.items():
        live = set().union(*(blocks[n]['liveins'] for n in block['successors']))
        kept = []
        for line in reversed(block['lines']):
            if line.lstrip().startswith(('DBG_', 'successors:', 'liveins:')):
                kept.append(line)
                continue
            address = re.fullmatch(r'\s*(?:dead )?\$r(\d+) = (?:FI_ri %stack\.\d+, -?\d+|MOV_rr %stack\.\d+)(?:, debug-location !\d+)?', line)
            if address and int(address[1]) not in live:
                removed.append(dict(block=number, instruction=line.strip()))
                continue
            used, definitions = register_effects(line)
            live = (live-definitions) | used
            kept.append(line)
        block['lines'] = list(reversed(kept))
    if not removed:
        return document, removed
    return head+'body:             |\n'+'\n'.join(
        b['label']+'\n'+'\n'.join(b['lines']) for b in blocks.values())+'\n', removed


def lower(path, low, high):
    return lower_text(path.read_text(), low, high)


def lower_text(text, low, high, *, require_final=True, reuse_dead_source=False, save_live_scratch=False):
    head, body = text.split('body:             |', 1)
    slots = {int(i): (int(n), int(a)) for i, n, a in re.findall(
        r'  - \{ id: (\d+),[^\n]*type: spill-slot,[^\n]*size: (\d+), alignment: (\d+),', head)}
    if low >= high or (require_final and high != max(slots)) or slots[low] != (4, 8) or slots[high] != (4, 8):
        raise ValueError('Expected two scalar4/aligned8 slots, with the last slot selected second')
    scratch_slots = {int(n): int(slot) for n, slot in re.findall(
        r'^# kprog_spill_scratch_(\d+): (\d+)$', head, re.M)}

    def scratch_slot(number):
        nonlocal head
        if number not in scratch_slots:
            ids = list(map(int, re.findall(r'^  - \{ id: (\d+),', head, re.M)))
            slot = max(ids)+1
            definition = f"  - {{ id: {slot}, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,\n" \
                "      stack-id: default, callee-saved-register: '', callee-saved-restored: true,\n" \
                "      debug-info-variable: '', debug-info-expression: '', debug-info-location: '' }\n"
            head = head.replace('stack:\n', 'stack:\n'+definition, 1)
            head += f'# kprog_spill_scratch_{number}: {slot}\n'
            scratch_slots[number] = slot
        return scratch_slots[number]
    blocks = machine_blocks(body)
    changes = []
    for block, data in blocks.items():
        live = set().union(*(blocks[n]['liveins'] for n in data['successors']))
        rewritten = []
        for line in reversed(data['lines']):
            if line.lstrip().startswith(('DBG_', 'liveins:', 'successors:')):
                if not re.search(r'%stack\.(' + str(low) + '|' + str(high) + r')(?!\d)', line):
                    rewritten.append(line)
                continue
            after = set(live)
            used, definitions = register_effects(line)
            live = (live - definitions) | used
            selected = set(map(int, re.findall(r'%stack\.(\d+)', line))) & {low, high}
            if not selected:
                rewritten.append(line)
                continue
            store = re.fullmatch(r'\s*STW32 (?:killed )?\$w(\d+), %stack\.(\d+), 0(?:, debug-location !\d+)?', line)
            load = re.fullmatch(r'\s*(?:dead )?\$w(\d+) = LDW32 %stack\.(\d+), 0(?:, debug-location !\d+)?', line)
            if not (store or load) or len(selected) != 1:
                raise ValueError(f'Unsupported selected spill access: {line}')
            replacement = []
            if store:
                source, slot = map(int, store.groups())
                free = sorted(set(range(10)) - live - after - used)
                reuse = reuse_dead_source and source < 10 and source not in after and len(free) < 2
                required = 1 if reuse else 2
                saved = []
                scratch = free[:required]
                if save_live_scratch:
                    for reg in sorted(set(range(10))-used-set(scratch)):
                        if len(scratch) == required:
                            break
                        saved.append((reg, scratch_slot(len(saved))))
                        scratch.append(reg)
                if len(scratch) < required:
                    raise ValueError(f'No two dead scratch registers at bb.{block}: {line}')
                first, second = (scratch[0], source) if reuse else scratch
                replacement += [f'STD killed $r{reg}, %stack.{slot_id}, 0' for reg, slot_id in saved]
                replacement.append(f'$r{first} = LDD %stack.{low}, 0')
                if slot == low:
                    replacement += [f'$r{first} = SRL_ri killed $r{first}, 32',
                                    f'$r{first} = SLL_ri killed $r{first}, 32']
                else:
                    # A self COPY of wN is removed after register allocation.
                    # Explicit shifts retain the required high-half truncation.
                    replacement += [f'$r{first} = SLL_ri killed $r{first}, 32',
                                    f'$r{first} = SRL_ri killed $r{first}, 32']
                if not reuse:
                    replacement.append(f'$w{second} = COPY $w{source}, implicit-def $r{second}')
                elif slot == low:
                    replacement += [f'$r{second} = SLL_ri killed $r{second}, 32',
                                    f'$r{second} = SRL_ri killed $r{second}, 32']
                if slot == high:
                    replacement.append(f'$r{second} = SLL_ri killed $r{second}, 32')
                replacement += [f'$r{first} = OR_rr killed $r{first}, killed $r{second}',
                                f'STD killed $r{first}, %stack.{low}, 0']
                replacement += [f'$r{reg} = LDD %stack.{slot_id}, 0' for reg, slot_id in reversed(saved)]
                record = dict(block=block, original=line.strip(), scratch=[first, second])
                if reuse:
                    record['reuses_dead_source'] = True
                if saved:
                    record['saved_live_registers'] = [dict(register=reg, slot=slot_id) for reg, slot_id in saved]
                changes.append(record)
            else:
                destination, slot = map(int, load.groups())
                replacement.append(f'$r{destination} = LDD %stack.{low}, 0')
                if slot == low:
                    replacement += [f'$r{destination} = SLL_ri killed $r{destination}, 32',
                                    f'$r{destination} = SRL_ri killed $r{destination}, 32']
                else:
                    replacement.append(f'$r{destination} = SRL_ri killed $r{destination}, 32')
                changes.append(dict(block=block, original=line.strip()))
            rewritten.extend(reversed(['    ' + instruction for instruction in replacement]))
        data['lines'] = list(reversed(rewritten))
    entry = blocks[next(iter(blocks))]
    free = sorted(set(range(10)) - entry['liveins'])
    if not free:
        raise ValueError('No dead entry register for initializing private packed word')
    # No selected address escapes, so initializing the other, unread half has
    # no externally observable effect. Initialization makes whole-word reads valid.
    index = next(i for i, line in enumerate(entry['lines']) if line.strip() and
                 not line.strip().startswith(('liveins:', 'successors:')))
    entry['lines'][index:index] = [f'    $r{free[0]} = MOV_ri 0',
                                  f'    STD killed $r{free[0]}, %stack.{low}, 0']
    pattern = r'(  - \{ id: ' + str(low) + r',[^\n]*type: spill-slot,[^\n]*size:) 4,'
    head, count = re.subn(pattern, r'\g<1> 8,', head)
    if count != 1:
        raise ValueError('Selected low spill definition not unique')
    pattern = r'  - \{ id: ' + str(high) + r',.*?debug-info-location: [^\n]*\}\n'
    head, count = re.subn(pattern, '', head, flags=re.S)
    if count != 1:
        raise ValueError('Selected high spill definition not unique')
    output = head + 'body:             |\n' + '\n'.join(
        data['label'] + '\n' + '\n'.join(data['lines']) for data in blocks.values()) + '\n'
    return output, changes


def local_u32_stores(body):
    """Prove zero upper halves from local machine definitions, never live-ins."""
    known = set()
    stores = {}
    for line in body.splitlines():
        if re.match(r'  bb\.\d+', line):
            known.clear()
        if line.lstrip().startswith('DBG_'):
            continue
        store = re.match(r'\s*STD (?:killed )?\$r(\d+), %stack\.(\d+), 0(?:,|\s*$)', line)
        if store:
            register, slot = map(int, store.groups())
            stores[slot] = stores.get(slot, True) and register in known
        before = set(known)
        for register in re.findall(r'(?:implicit-def|\bdef|early-clobber) (?:dead )?\$[rw](\d+)', line):
            known.discard(int(register))
        lhs = line.split('=',1)[0] if '=' in line else ''
        known.difference_update(int(n) for n in re.findall(r'\$[rw](\d+)',lhs))
        defined = re.match(r'\s*(?:dead )?\$([rw])(\d+) = (?:(?:nuw|nsw) )*(\w+)(?: (.*))?', line)
        if not defined:
            continue
        lane, register, operation, operands = defined.groups()
        operands = operands or ''
        register = int(register)
        known.discard(register)
        sources = [int(n) for n in re.findall(r'\$[rw](\d+)', operands.split(', debug-location')[0])]
        scalar = lane == 'w' and (operation.endswith('_32') or operation in {'LDW32','LDH','LDB'})
        if operation in {'COPY', 'MOV_rr'} and sources:
            scalar = sources[0] in before
        elif operation in {'MOV_ri', 'LD_imm64'}:
            immediate = re.match(r'(-?\d+)(?:,|\s*$)', operands)
            scalar = immediate is not None and 0 <= int(immediate[1]) <= 0x7fffffff
        elif operation == 'SRL_ri':
            shift = re.match(r'(?:killed )?\$r\d+, (\d+)(?:,|\s*$)', operands)
            scalar = shift is not None and (32 <= int(shift[1]) <= 63 or
                0 <= int(shift[1]) <= 31 and bool(sources) and sources[0] in before)
        elif operation == 'AND_ri':
            mask = re.match(r'(?:killed )?\$r\d+, (-?\d+)(?:,|\s*$)', operands)
            scalar = mask is not None and (0 <= int(mask[1]) <= 0x7fffffff or
                bool(sources) and sources[0] in before)
        elif operation in {'AND_rr', 'OR_rr', 'XOR_rr'} and len(sources) >= 2:
            scalar = (any(n in before for n in sources[:2]) if operation == 'AND_rr'
                      else all(n in before for n in sources[:2]))
            scalar |= operation == 'XOR_rr' and sources[0] == sources[1]
        if scalar and 'undef ' not in operands:
            known.add(register)
    return {slot for slot, scalar in stores.items() if scalar}


def narrow_scalar_storage(document):
    """Discard unobserved or locally proven-zero upper scalar halves.

    Unknown full-width, partial-offset and address-taking slots stay intact.
    Proven u32 slots expose the same shape the existing packer handles.
    """
    head, body = document.split('body:             |', 1)
    scalar_stores = local_u32_stores(body)
    slots = {int(i) for i in re.findall(
        r'  - \{ id: (\d+),[^\n]*type: spill-slot,[^\n]*size: 8, alignment: 8,', head)}
    narrowed = []
    for slot in sorted(slots):
        declaration = r'^  - \{ id: '+str(slot)+r','
        if len(re.findall(declaration, head, re.M)) != 1:
            continue
        operand = re.compile(r'%stack\.'+str(slot)+r'(?!\d)')
        uses = [line for line in body.splitlines() if operand.search(line)]
        direct = (r'\s*(?:STW32 (?:killed )?\$w\d+, '
                  r'|(?:dead )?\$w\d+ = LDW32 )%stack\.'+str(slot)+
                  r', 0(?:, debug-location !\d+)?')
        full = (r'\s*(?:STD (?:killed )?\$r\d+, '
                r'|(?:dead )?\$r\d+ = LDD )%stack\.'+str(slot)+
                r', 0(?:, debug-location !\d+)?')
        if not uses or not all(re.fullmatch(direct, line) or
                slot in scalar_stores and re.fullmatch(full, line) for line in uses):
            continue
        body = re.sub(r'STD ((?:killed )?)\$r(\d+)(, %stack\.'+str(slot)+r', 0)(?!\d)',
                      r'STW32 \g<1>$w\g<2>\g<3>', body)
        body = re.sub(r'\$r(\d+) = LDD (%stack\.'+str(slot)+r', 0)(?!\d)',
                      r'$w\g<1> = LDW32 \g<2>', body)
        pattern = r'(  - \{ id: '+str(slot)+r',[^\n]*type: spill-slot,[^\n]*size:) 8,'
        head = re.sub(pattern, r'\g<1> 4,', head)
        narrowed.append(slot)
    return head+'body:             |'+body, narrowed


def prefer_loop_exit_fallthrough(document):
    """Invert exit tests so the exiting path is visited before a continuation."""
    head, body = document.split('body:             |', 1)
    blocks = machine_blocks(body)
    # Iterative Kosaraju keeps large generated control-flow graphs linear.
    reverse = {n: [] for n in blocks}
    for number, block in blocks.items():
        for successor in block['successors']:
            reverse[successor].append(number)
    seen, order = set(), []
    for number in blocks:
        pending = [(number, False)]
        while pending:
            node, finished = pending.pop()
            if finished:
                order.append(node)
            elif node not in seen:
                seen.add(node)
                pending.append((node, True))
                pending.extend((n, False) for n in blocks[node]['successors'] if n not in seen)
    components = {}
    for number in reversed(order):
        if number in components:
            continue
        pending = [number]
        while pending:
            node = pending.pop()
            if node in components:
                continue
            components[node] = number
            pending.extend(reverse[node])
    changes = []
    inverse = {'JEQ': 'JNE', 'JNE': 'JEQ', 'JGT': 'JLE', 'JLE': 'JGT',
               'JGE': 'JLT', 'JLT': 'JGE', 'JSGT': 'JSLE', 'JSLE': 'JSGT',
               'JSGE': 'JSLT', 'JSLT': 'JSGE'}
    for number, block in blocks.items():
        lines = block['lines']
        instructions = [i for i, line in enumerate(lines) if line.strip() and
                        not line.lstrip().startswith(('DBG_', 'successors:', 'liveins:'))]
        if len(instructions) < 2:
            continue
        conditional, jump = instructions[-2:]
        match = re.fullmatch(r'(\s*)(J[A-Z]+)(_r[ir](?:_32)?)( .*?, )%bb\.(\d+)(.*)', lines[conditional])
        other = re.fullmatch(r'\s*JMP %bb\.(\d+)(.*)', lines[jump])
        if not match or not other or match[2] not in inverse:
            continue
        exiting, continuing = int(match[5]), int(other[1])
        if components[exiting] == components[number] or components[continuing] != components[number]:
            continue
        lines[conditional] = (match[1]+inverse[match[2]]+match[3]+match[4]+
                              '%bb.'+str(continuing)+match[6])
        lines[jump] = '    JMP %bb.'+str(exiting)+other[2]
        changes.append(dict(block=number, exiting=exiting, continuing=continuing))
    if not changes:
        return document, changes
    return head+'body:             |\n'+'\n'.join(
        b['label']+'\n'+'\n'.join(b['lines']) for b in blocks.values())+'\n', changes


def automatic(path, normalizations=None):
    documents = path.read_text().split('\n---\n')
    records = []
    for index, document in enumerate(documents):
        if 'body:             |' not in document:
            continue
        document, layout = prefer_loop_exit_fallthrough(document)
        if normalizations is not None and layout:
            normalizations.append(dict(document=index, loop_exit_layout=layout))
        document, dead_addresses = remove_dead_frame_addresses(document)
        if normalizations is not None and dead_addresses:
            normalizations.append(dict(document=index, dead_frame_addresses=dead_addresses))
        document, narrowed = narrow_scalar_storage(document)
        if normalizations is not None and narrowed:
            normalizations.append(dict(document=index, slots=narrowed))
        head = document.split('body:             |', 1)[0]
        slots = {int(i): (int(n), int(a)) for i, n, a in re.findall(
            r'  - \{ id: (\d+),[^\n]*type: spill-slot,[^\n]*size: (\d+), alignment: (\d+),', head)}
        eligible = sorted(slot for slot, shape in slots.items() if shape == (4, 8))
        for low, high in zip(eligible[-2::-2], eligible[::-2]):
            document, changes = lower_text(document, low, high, require_final=False,
                                          reuse_dead_source=True, save_live_scratch=True)
            records.append(dict(document=index, low=low, high=high, changes=changes))
        documents[index] = document
    return '\n---\n'.join(documents), records


def frame_allocation(clang, source, lowered, obj, run, *, arch, flags,
                     compiler_state=None):
    def tool(command, output):
        if compiler_state is None:
            run(command)
        else:
            run([sys.executable, ROOT / 'kprog/trusted_compile.py', 'exec',
                 '--state', compiler_state, '--output', output, '--', *command])

    before = source.with_suffix('.before.mir')
    tool([clang, *flags, '-c', lowered, '-mllvm',
          '-stop-before=prologepilog', '-o', before], before)
    changes = []
    if arch == 'x86':
        shaped = source.with_suffix('.packed.mir')
        run([sys.executable, ROOT / 'kprog/verifier_shaping.py', before, shaped])
        backend = ['-O1']
    else:
        shaped = source.with_suffix('.ordered.mir')
        documents = before.read_text().split('\n---\n')
        for index, document in enumerate(documents):
            if 'body:             |' not in document:
                continue
            documents[index], layout = prefer_loop_exit_fallthrough(document)
            if layout:
                changes.append(dict(document=index, loop_exit_layout=layout))
        shaped.write_text(compact_mir_debug('\n---\n'.join(documents)))
        backend = ['-O2']
    llc = shutil.which('llc-18') or str(ROOT / 'llc-18')
    if compiler_state is not None:
        llc = 'llc-18'
    command = [llc, *backend, '-march=bpf', '-mcpu=v4', '-bpf-stack-size=4096']
    if arch == 'arm64':
        command.append('-basic-block-sections=labels')
    tool([*command, '-start-before=prologepilog', '-filetype=obj', shaped, '-o', obj], obj)
    return changes


def shape_program(clang, source, frontend, obj, run, *, arch, flags,
                  bounds_compiler=None, compiler_state=None):
    """Run memory typing followed by the existing ISA frame representation."""
    if arch not in {'x86', 'arm64'}:
        raise ValueError(f'unknown simulator architecture: {arch}')
    lowered = source.with_suffix('.bounds.bc')
    memory_access_typing(frontend, lowered, run, arch=arch,
                         bounds_compiler=bounds_compiler)
    return frame_allocation(clang, source, lowered, obj, run, arch=arch,
                            flags=flags, compiler_state=compiler_state)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mir', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--low', type=int)
    parser.add_argument('--high', type=int)
    parser.add_argument('--report', type=Path,
                        help='Write lowering observations independently of the MIR output path')
    args = parser.parse_args()
    if (args.low is None) != (args.high is None):
        parser.error('--low and --high are supplied together')
    normalizations = []
    if args.low is None:
        output, changes = automatic(args.mir, normalizations)
    else:
        output, changes = lower(args.mir, args.low, args.high)
    args.output.write_text(output)
    report = args.report if args.report is not None else args.output.with_suffix('.lowering.json')
    report.write_text(json.dumps(dict(
        source=str(args.mir), low=args.low, high=args.high, changes=changes,
        narrowed_scalar_slots=normalizations,
        scope='Compiler-private spill storage transformation; actual stock verification follows.'), indent=2) + '\n')
