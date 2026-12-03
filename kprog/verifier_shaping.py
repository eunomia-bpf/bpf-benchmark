"""Shape specialized LLVM IR and its private frame for stock BPF checking.

The ISA adapters supply their existing frontend flags. Native compilation
continues to consume the original frontend, before these B-only passes.
"""
from __future__ import annotations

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
    """Pass 4: invert exit tests so the exit is visited before continuation."""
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


class Arm64RangeProvenance:
    """Pass 2 source facts and their existing arm64 representation, in order."""

    def __init__(self, isa, insns, incoming, headlen_incoming, targets_by_addr,
                 all_addrs, next_by_addr, rodata_idents, reloc_idents, *, packet, bindings):
        self.isa = isa
        self.insns, self.incoming = insns, incoming
        self.all_addrs, self.next_by_addr = all_addrs, next_by_addr
        self.targets_by_addr = targets_by_addr
        self.rodata_idents, self.reloc_idents = rodata_idents, reloc_idents
        headlen = self.entry_skb_headlen_branch(insns, headlen_incoming) if packet else None
        guards = self.skb_headlen_guards(insns, headlen_incoming, targets_by_addr) if packet else []
        if headlen is not None:
            guards = [(*headlen, ()), *(g for g in guards if g[0] != headlen[0])]
        self.branches = {g[0]: g for g in guards}
        self.loads = {g[3]: g for g in guards}
        self.intervals = self.map_value_intervals(insns, bindings, targets_by_addr)

    def csel_signed_min(self, insns: list[self.isa.NativeInsn], index: int, incoming: set[int]):
        """Recover an unchanged W comparison feeding a scalar LT select."""
        select = insns[index]
        if (select.mnemonic != "csel" or select.operands[3] != "lt"
                or self.isa.reg_width(select.operands[0]) != 4
                or self.isa.reg_width(select.operands[1]) != 4):
            return None
        source = self.isa.reg_const(select.operands[1])
        for previous in reversed(insns[:index]):
            if select.addr in incoming:
                return None
            if previous.mnemonic == "cmp":
                args = previous.operands
                if (self.isa.reg_width(args[0]) == 4 and self.isa.reg_const(args[0]) == source
                        and len(args) == 2 and args[1].startswith("#")):
                    return self.isa.parse_imm(args[1]) & 0xffffffff
                return None
            # These register-only operations preserve NZCV and have one destination.
            if (previous.mnemonic not in {"mov", "movk", "and", "orr", "eor", "bic",
                                         "add", "sub", "lsl", "lsr", "asr"}
                    or self.isa.reg_const(previous.operands[0]) == source):
                return None
            select = previous
        return None


    def entry_skb_headlen_branch(self, insns: list[self.isa.NativeInsn], incoming: dict[int, set[int | None]],
                                 contexts=None, joined=False, start=0):
        """Track an entry headlen guard through independent instructions.

        The kernel's data_end is data + (len - data_len). Until the data read,
        only stack and SKB cb stores are permitted; neither changes that relation.
        Register definitions and alternate entries terminate the corresponding facts.
        """
        contexts = {"ARM64_X0"} if contexts is None else set(contexts)
        values = {}
        comparison = None
        guard = None
        success = None
        data_register = None
        by_addr = {i.addr: n for n, i in enumerate(insns)}
        index, path = start, []
        while index < len(insns):
            insn = insns[index]
            index += 1
            op, args = insn.mnemonic, insn.operands
            if guard is not None and insn.addr < success and not joined:
                continue
            if insn.addr in incoming and insn.addr != success and not (joined and guard):
                return None
            if guard is not None and joined:
                if insn.addr in path:
                    return None
                path.append(insn.addr)
                if op == "b" and not insn.reloc_symbol:
                    if self.isa.branch_target(args[0]) not in by_addr:
                        return None
                    index = by_addr[self.isa.branch_target(args[0])]
                    continue
            if guard is None and op in {"b.cs", "b.hs", "b.cc", "b.lo", "b.hi", "b.ne"}:
                if comparison is None or (not joined and self.isa.branch_target(args[0]) <= insn.addr):
                    return None
                if op in {"b.hi", "b.ne"} and (data_register is None or not isinstance(comparison, int)):
                    return None
                if isinstance(comparison, str) and (index < 2 or insns[index - 2].mnemonic != "cmp"):
                    return None
                at_least = op in {"b.cs", "b.hs", "b.hi"}
                if op == "b.hi":
                    comparison += 1
                if data_register is not None:
                    if index < 2 or insns[index - 2].mnemonic != "cmp":
                        return None
                    return (insn.addr, comparison, at_least, insn.addr, data_register, ()) if joined else None
                success = self.isa.branch_target(args[0]) if at_least else insn.addr + 4
                # Neither a branch/return nor failure-path fallthrough may enter
                # the successful path without executing the native length guard.
                if not joined and incoming.get(success, set()) - {insn.addr}:
                    return None
                if at_least and not joined:
                    previous = next((i for i in insns if i.addr == success - 4), None)
                    if previous is None or previous.mnemonic not in {"b", "br", "ret"}:
                        return None
                guard = (insn.addr, comparison, at_least)
                if joined:
                    if success not in by_addr:
                        return None
                    index = by_addr[success]
                continue
            if op not in {"adr", "adrp", "mov", "movk", "add", "sub", "cmp",
                          "ldr", "ldrb", "ldur", "ldp", "str", "strh", "stur", "stp", "and", "cbz", "cbnz"}:
                return None
            memory = next((self.isa.parse_mem(args, n) for n, a in enumerate(args) if a.startswith("[")), None)
            if memory is not None:
                if memory.flags:
                    return None
                if op in {"str", "strh", "stur", "stp"}:
                    width = 2 if op == "strh" else 8 if args[0].startswith("x") else 4
                    width *= 2 if op == "stp" else 1
                    if memory.index != "ARM64_REG_NONE" or not (
                            memory.base == "ARM64_SP" or
                            memory.base in contexts and (48 <= memory.offset and memory.offset + width <= 68
                                                        or memory.offset == 134 and width == 2)):
                        return None
                if (guard is None and op == "ldr" and args[0].startswith("x") and
                        memory in {self.isa.MemRef(base, "ARM64_REG_NONE", "ARM64_MOD_NONE", 0, 208, 0)
                                   for base in contexts}):
                    data_register = self.isa.reg_const(args[0])
                if (guard is not None and op == "ldr" and args[0].startswith("x") and
                        memory in {self.isa.MemRef(base, "ARM64_REG_NONE", "ARM64_MOD_NONE", 0, 208, 0)
                                   for base in contexts}):
                    found = (*guard, insn.addr, self.isa.reg_const(args[0]))
                    return (*found, tuple(path)) if joined else found
            result = None
            if (op == "ldp" and len(args) == 3 and args[0] != args[1] and
                    all(re.fullmatch(r"w(?:[0-9]|[12][0-9]|30)", r) for r in args[:2]) and
                    memory in {self.isa.MemRef(base, "ARM64_REG_NONE", "ARM64_MOD_NONE", 0, 112, 0)
                               for base in contexts}):
                result = ("len", "data_len")
            elif (op == "sub" and len(args) == 3 and args[0].startswith("w") and
                  values.get(args[1]) == "len" and values.get(args[2]) == "data_len"):
                result = ("headlen",)
            elif op == "cmp":
                comparison = (self.isa.parse_imm(args[1]) if len(args) == 2 and
                              values.get(args[0]) == "headlen" and args[1].startswith("#") else
                              f"(__u32)ARM64_SIM_L_READ_REG({self.isa.reg_const(args[1])})" if
                              len(args) == 2 and values.get(args[0]) == "headlen" and args[1].startswith("w") else None)
                if isinstance(comparison, int) and not 0 < comparison < 2**32:
                    return None
            copied_context = (op == "mov" and len(args) == 2 and
                              args[0].startswith("x") and args[1].startswith("x") and
                              self.isa.reg_const(args[1]) in contexts)
            if op not in {"str", "strh", "stur", "stp", "cmp", "cbz", "cbnz"}:
                writes = args[:2] if op == "ldp" else args[:1]
                for register in writes:
                    if register in {"sp", "wsp"} and not (
                            op == "sub" and len(args) == 3 and args[:2] == ("sp", "sp") and
                            args[2].startswith("#") and self.isa.parse_imm(args[2]) >= 0):
                        return None
                    if re.fullmatch(r"[xw](?:[0-9]|[12][0-9]|30)", register):
                        if data_register == self.isa.reg_const(register) and not (
                                op == "ldr" and register.startswith("x") and
                                memory in {self.isa.MemRef(base, "ARM64_REG_NONE", "ARM64_MOD_NONE", 0, 208, 0) for base in contexts}):
                            data_register = None
                        contexts.discard(self.isa.reg_const(register))
                        values.pop("w" + register[1:], None)
                if copied_context:
                    contexts.add(self.isa.reg_const(args[0]))
                if result:
                    values.update(zip(args, result))
        return None


    def skb_headlen_guards(self, insns, incoming, indirect):
        """Carry native headlen guards through joins only when every entry is checked."""
        by_addr = {i.addr: i for i in insns}
        following = {a.addr: b.addr for a, b in zip(insns, insns[1:])}
        contexts = {insns[0].addr: {"ARM64_X0"}}
        queue = deque(contexts)
        # Context provenance is a must fact. Unknown callees erase it; native BPF
        # helper calls preserve the AAPCS callee-saved registers.
        predecessors = {a: set(v) for a, v in incoming.items()}
        successors_by_addr = {}
        while queue:
            addr = queue.popleft()
            i = by_addr[addr]
            op, args = i.mnemonic, i.operands
            before, after = contexts[addr], set(contexts[addr])
            if op in self.isa.GPR_WRITE_OPS or op == "adr":
                written = args[:2] if op == "ldp" or op.startswith(("ldadd", "ldclr", "ldset")) else args[:1]
                for r in written:
                    if self.isa.target_register(r) is not None:
                        after.discard(self.isa.reg_const(r))
            if (op == "mov" and args[0].startswith("x") and args[1].startswith("x")
                    and self.isa.reg_const(args[1]) in before):
                after.add(self.isa.reg_const(args[0]))
            for n, a in enumerate(args):
                if a.startswith("["):
                    mem = self.isa.parse_mem(args, n)
                    if mem.flags:
                        after.discard(mem.base)
            successors = []
            if op in {"bl", "blr"}:
                if op == "bl" and (self.isa.is_helper_symbol(i.reloc_symbol) or self.isa.is_kfunc_symbol(i.reloc_symbol)):
                    after -= {f"ARM64_X{n}" for n in (*range(19), 30)}
                else:
                    after.clear()
                    successors.extend(v for k, v in indirect.get(addr, ()) if k == "code")
                    if op == "bl" and not i.reloc_symbol:
                        successors.append(self.isa.branch_target(args[0]))
            if op == "b":
                if not i.reloc_symbol:
                    successors.append(self.isa.branch_target(args[0]))
            elif op == "br":
                successors.extend(v for k, v in indirect.get(addr, ()) if k == "code")
            elif op != "ret":
                if op.startswith("b.") or op in {"cbz", "cbnz", "tbz", "tbnz"}:
                    successors.append(self.isa.branch_target(args[-1]))
                if addr in following:
                    successors.append(following[addr])
            successors_by_addr[addr] = successors
            for dest in successors:
                if dest not in by_addr:
                    continue
                predecessors.setdefault(dest, set()).add(addr)
                old = contexts.get(dest)
                merged = after if old is None else old & after
                if old != merged:
                    contexts[dest] = set(merged)
                    queue.append(dest)
        # Keep the paired length snapshot and its lower bound across native CFG
        # edges. Packet-shape side effects erase the relation to the data pointer.
        facts = {insns[0].addr: {}}
        queue = deque(facts)
        while queue:
            addr = queue.popleft()
            i = by_addr[addr]
            op, args = i.mnemonic, i.operands
            before, after = facts[addr], dict(facts[addr])
            memory = next((self.isa.parse_mem(args, n) for n, a in enumerate(args) if a.startswith("[")), None)
            if op in self.isa.GPR_WRITE_OPS or op == "adr":
                written = args[:2] if op == "ldp" or op.startswith(("ldadd", "ldclr", "ldset")) else args[:1]
                for r in written:
                    after.pop(self.isa.reg_const(r), None)
            if memory is not None and memory.flags:
                after.pop(memory.base, None)
            if op in {"bl", "blr"} or (memory is not None and op.startswith(("st", "ldadd", "ldclr", "ldset")) and not (
                    not op.startswith(("ldadd", "ldclr", "ldset", "stadd", "stclr", "stset")) and
                    (memory.base == "ARM64_SP" or memory.base in contexts.get(addr, ()) and
                    memory.index == "ARM64_REG_NONE" and not memory.flags and
                    (48 <= memory.offset <= 60 or memory.offset == 134 and op == "strh")))):
                after.clear()
            elif (op == "ldp" and args[0].startswith("w") and args[1].startswith("w") and
                  args[0] != args[1] and memory in {
                      self.isa.MemRef(base, "ARM64_REG_NONE", "ARM64_MOD_NONE", 0, 112, 0)
                      for base in contexts.get(addr, ())}):
                after[self.isa.reg_const(args[0])] = ("len", addr, 0)
                after[self.isa.reg_const(args[1])] = ("data_len", addr, 0)
            elif (op == "ldr" and args[0].startswith("x") and memory in {
                    self.isa.MemRef(base, "ARM64_REG_NONE", "ARM64_MOD_NONE", 0, 208, 0)
                    for base in contexts.get(addr, ())}):
                after[self.isa.reg_const(args[0])] = ("data", 0, 0)
            elif op == "sub" and len(args) == 3 and all(a.startswith("w") for a in args):
                left, right = (before.get(self.isa.reg_const(r)) for r in args[1:])
                if left and right and left[:2] == ("len", right[1]) and right[0] == "data_len":
                    after[self.isa.reg_const(args[0])] = ("headlen", left[1], 0)
            elif op == "mov" and len(args) == 2 and args[0][0] == args[1][0] and args[1][0] in "wx":
                if self.isa.reg_const(args[1]) in before:
                    after[self.isa.reg_const(args[0])] = before[self.isa.reg_const(args[1])]
            compare = by_addr.get(addr - 4)
            for dest in successors_by_addr.get(addr, ()):
                edge = dict(after)
                if (op in {"b.hi", "b.cs", "b.hs", "b.eq", "b.ne"} and not incoming.get(addr) and
                        compare is not None and compare.mnemonic == "cmp" and
                        len(compare.operands) == 2 and compare.operands[0].startswith("w") and
                        compare.operands[1].startswith("#")):
                    reg = self.isa.reg_const(compare.operands[0])
                    value = before.get(reg)
                    bound = self.isa.parse_imm(compare.operands[1])
                    if value and value[0] == "headlen" and 0 <= bound < 2**32 - 1:
                        taken = dest == self.isa.branch_target(args[0])
                        lower = value[2]
                        if taken and op in {"b.hi", "b.cs", "b.hs"}:
                            lower = max(lower, bound + (op == "b.hi"))
                        elif op in {"b.eq", "b.ne"}:
                            equal = taken == (op == "b.eq")
                            lower = max(lower, bound if equal else bound + 1 if lower >= bound else lower)
                        edge[reg] = (*value[:2], lower)
                if dest not in by_addr:
                    continue
                old = facts.get(dest)
                merged = edge if old is None else {
                    r: (*v[:2], min(v[2], edge[r][2])) for r, v in old.items()
                    if r in edge and v[:2] == edge[r][:2]}
                if old != merged:
                    facts[dest] = merged
                    queue.append(dest)
        candidates = []
        for i in insns:
            compare = by_addr.get(i.addr - 4)
            if (i.mnemonic not in {"b.hi", "b.cs", "b.hs", "b.eq", "b.ne"} or incoming.get(i.addr) or
                    compare is None or compare.mnemonic != "cmp" or len(compare.operands) != 2 or
                    not compare.operands[0].startswith("w") or not compare.operands[1].startswith("#")):
                continue
            state = facts.get(i.addr, {})
            value = state.get(self.isa.reg_const(compare.operands[0]))
            data = next((r for r, v in state.items() if v[0] == "data"), None)
            bound = self.isa.parse_imm(compare.operands[1])
            if value and value[0] == "headlen" and data and 0 < bound < 2**32 - 1:
                if i.mnemonic in {"b.hi", "b.cs", "b.hs"}:
                    candidates.append((i.addr, bound + (i.mnemonic == "b.hi"), True, i.addr, data, ()))
                elif value[2] >= bound:
                    candidates.append((i.addr, bound + 1, i.mnemonic == "b.ne", i.addr, data, ()))
        for n, i in enumerate(insns):
            if i.mnemonic != "ldp" or not contexts.get(i.addr):
                continue
            # The length load itself may be a block entry; later flag/data facts
            # must come from this same straight-line prefix.
            entries = {a: v for a, v in incoming.items() if a != i.addr}
            guard = self.entry_skb_headlen_branch(insns, entries, contexts[i.addr], joined=True, start=n)
            if guard is not None:
                candidates.append(guard)
                branch = by_addr[guard[0]]
                following_branch = by_addr.get(following.get(branch.addr))
                # HI falls through with headlen <= N. The following NE leaves
                # exactly N bytes on its fallthrough, using the same NZCV flags.
                if (guard[0] == guard[3] and branch.mnemonic == "b.hi" and
                        following_branch is not None and following_branch.mnemonic == "b.ne" and
                        not incoming.get(following_branch.addr)):
                    candidates.append((following_branch.addr, guard[1] - 1, False,
                                       following_branch.addr, guard[4], ()))
        # A shared data reload may have multiple guarded predecessors. Remove a
        # candidate if any edge into its suffix has no matching successful guard.
        # Repeat because removing one path can uncover an unchecked join entry.
        while True:
            edges = {}
            for branch, size, at_least, load, dst, path in candidates:
                edges.setdefault(load, set()).update(zip((branch, *path), path))
            kept = [g for g in candidates if all(
                (src, dest) in edges[g[3]] for dest in g[5] for src in predecessors.get(dest, ()))]
            if len(kept) == len(candidates):
                return candidates
            candidates = kept


    def map_value_intervals(self, insns, bindings, indirect=None):
        """Must facts for nonnull per-CPU array values and in-object offsets.

        Linux arm64 kernel allocations have bit 63 set. A value's entire allocation
        lies below address wrap, so offsets inside value_size keep that bit and
        cannot carry. Keep the lookup identity separate from generic pointer tags.
        """
        from collections import deque
        shapes = {m["native_symbol"]: m["value_size"] for m in bindings
                  if m.get("map_type") == 6 and m.get("value_offset") is None
                  and 0 < m.get("value_size", 0) < (1 << 63)}
        if not shapes or not insns:
            return {}
        by = {i.addr: i for i in insns}
        roots = {insns[0].addr}
        roots.update(self.isa.branch_target(i.operands[-1]) for i in insns
                     if i.mnemonic == "bl" and not i.reloc_symbol)
        roots.update(v for values in (indirect or {}).values() for k, v in values if k == "code")
        facts = {addr: {} for addr in roots if addr in by}
        queue = deque(facts)
        while queue:
            addr = queue.popleft()
            i = by[addr]; op, a = i.mnemonic, i.operands
            before = facts[addr]; after = dict(before)
            if op in self.isa.GPR_WRITE_OPS or op in {"adr", "adrp"}:
                written = a[:2] if op == "ldp" or op.startswith(("ldadd", "ldclr", "ldset")) else a[:1]
                for r in written:
                    after.pop(self.isa.reg_const(r), None)
            for n, operand in enumerate(a):
                if operand.startswith("["):
                    mem = self.isa.parse_mem(a, n)
                    if mem.flags:
                        after.pop(mem.base, None)
            if i.reloc_symbol in shapes and op in {"adrp", "ldr", "add"}:
                after[self.isa.reg_const(a[0])] = ("map", i.reloc_symbol)
            elif op == "mov" and len(a) == 2:
                if a[1].startswith("#"):
                    value = self.isa.parse_imm(a[1]) & ((1 << (8 * self.isa.reg_width(a[0]))) - 1)
                    after[self.isa.reg_const(a[0])] = ("scalar", value, value)
                elif a[0].startswith("x") and a[1].startswith("x") and self.isa.reg_const(a[1]) in before:
                    after[self.isa.reg_const(a[0])] = before[self.isa.reg_const(a[1])]
            elif op == "and" and len(a) == 3 and a[2].startswith("#"):
                mask = self.isa.parse_imm(a[2]) & ((1 << (8 * self.isa.reg_width(a[0]))) - 1)
                after[self.isa.reg_const(a[0])] = ("scalar", 0, mask)
            elif op in {"add", "adds"} and len(a) == 3 and a[0].startswith("x"):
                lhs = before.get(self.isa.reg_const(a[1]))
                rhs = (("scalar", self.isa.parse_imm(a[2]), self.isa.parse_imm(a[2])) if a[2].startswith("#")
                       else before.get(self.isa.reg_const(a[2])))
                if lhs and rhs and lhs[0] == "value" and rhs[0] == "scalar":
                    _, origin, size, low, high, nonnull = lhs
                    low, high = low + rhs[1], high + rhs[2]
                    if nonnull and 0 <= low <= high < size:
                        after[self.isa.reg_const(a[0])] = ("value", origin, size, low, high, True)
            if op in {"bl", "blr"}:
                lookup = before.get("ARM64_X0")
                if op == "bl" and i.reloc_symbol:
                    for n in (*range(19), 30):
                        after.pop(f"ARM64_X{n}", None)
                    if i.reloc_symbol == "bpf_map_lookup_elem" and lookup and lookup[0] == "map":
                        after["ARM64_X0"] = ("value", addr, shapes[lookup[1]], 0, 0, False)
                else:
                    after.clear()
            if op == "b":
                successors = [] if i.reloc_symbol else [self.isa.branch_target(a[-1])]
            elif op in {"ret", "br"}:
                successors = []
            else:
                successors = [addr + 4]
                if op.startswith("b.") or op in {"cbz", "cbnz", "tbz", "tbnz"}:
                    successors.append(self.isa.branch_target(a[-1]))
            for dest in successors:
                if dest not in by:
                    continue
                edge = dict(after)
                if (op in {"cbz", "cbnz"} and a[0].startswith("x")
                        and self.isa.branch_target(a[-1]) != addr + 4):
                    tested = before.get(self.isa.reg_const(a[0]))
                    if tested and tested[0] == "value" and tested[3:5] == (0, 0):
                        nonnull = (dest == addr + 4) == (op == "cbz")
                        for key, value in list(edge.items()):
                            if value == tested:
                                if nonnull:
                                    edge[key] = (*value[:-1], True)
                                else:
                                    edge.pop(key)
                old = facts.get(dest)
                merged = edge if old is None else {k:v for k,v in old.items() if edge.get(k) == v}
                if old != merged:
                    facts[dest] = merged
                    queue.append(dest)
        return facts


    def append_access_range(self, lines, index, fused):
        insn = self.insns[index]
        state = self.intervals.get(insn.addr, {})
        if insn.mnemonic == "adds" and len(insn.operands) == 3 and insn.operands[2].startswith("#"):
            dst, src = map(self.isa.reg_const, insn.operands[:2])
            value = state.get(src)
            amount = self.isa.parse_imm(insn.operands[2])
            if (insn.operands[0].startswith("x") and value and value[0] == "value"
                    and value[-1] and 0 <= amount and value[4] + amount < value[2]):
                lines.extend([
                    "\t/* Nonnull lookup allocation and in-object ADDS preserve bit 63. */",
                    f"\tARM64_SIM_L_WRITE_REG_PTR_TAG({dst}, KPROG_PTR_ADD64_BITS(ARM64_SIM_L_READ_REG_PTR({src}), {amount}ULL), ARM64_SIM_TAG_MAP_VALUE);",
                    "\t__a64_n = 1; __a64_z = 0; __a64_c = 0; __a64_v = 0;",
                ])
                return True
        if insn.mnemonic in {"tbz", "tbnz"} and self.isa.parse_imm(insn.operands[1]) == 63:
            value = state.get(self.isa.reg_const(insn.operands[0]))
            if insn.operands[0].startswith("x") and value and value[0] == "value" and value[-1]:
                if insn.mnemonic == "tbnz":
                    lines.append(f"\tgoto {self.isa.label(self.isa.branch_target(insn.operands[-1]))};")
                else:
                    lines.append("\t/* Bit 63 is set throughout this lookup allocation. */")
                return True
        if insn.addr in self.branches:
            guard = self.branches[insn.addr]
            size, at_least = guard[1:3]
            bound = f"{size}ULL" if isinstance(size, int) else f"({size})"
            preloaded = guard[0] == guard[3]
            data = f"__a64_guard_data_{guard[3]:x}"
            # Keep the bounded pointer until the native data load, while
            # emitting every intervening native instruction in order.
            condition = self.isa.COND[insn.mnemonic.split(".", 1)[1]]
            failed = ("!" if at_least else "") + f"ARM64_SIM_L_EVAL_COND({condition})"
            failed_addr = insn.addr + 4 if at_least else self.isa.branch_target(insn.operands[0])
            success_addr = self.isa.branch_target(insn.operands[0]) if at_least else insn.addr + 4
            lines.extend([
                "\t/* Existing native headlen guard and its successful data load. */",
                "\t{",
                "\t\t__u64 __a64_guard_end;",
                (f"\t\t{data} = (__u64)(long)ARM64_SIM_L_READ_REG_PTR({guard[4]});" if preloaded else
                f"\t\tARM64_SIM_L_SKB_FIELD_INTO({data}, ctx, data);"),
                "\t\tARM64_SIM_L_SKB_FIELD_INTO(__a64_guard_end, ctx, data_end);",
                f"\t\tif ({failed} || {data} + {bound} > __a64_guard_end) "
                f"goto {self.isa.label(failed_addr)};",
                *([f"\t\tARM64_SIM_L_WRITE_REG_PTR_TAG({guard[4]}, (void *)(long){data}, ARM64_SIM_TAG_PACKET);"] if preloaded else []),
                f"\t\tgoto {self.isa.label(success_addr)};",
                "\t}",
            ])
            return True
        if insn.addr in self.loads:
            guard = self.loads[insn.addr]
            lines.extend([
                f"\tARM64_SIM_L_WRITE_REG_PTR_TAG({guard[4]}, "
                f"(void *)(long)__a64_guard_data_{guard[3]:x}, ARM64_SIM_TAG_PACKET);",
                f"\tgoto {self.isa.label(insn.addr + 4)};",
            ])
            return True
        if insn.mnemonic == 'cmp' and index + 2 < len(self.insns):
            move, branch = self.insns[index + 1:index + 3]
            if (move.mnemonic == 'mov' and not move.operands[1].startswith('#')
                    and branch.mnemonic in {'b.gt', 'b.lt', 'b.hi', 'b.ls'}
                    and move.addr not in self.incoming and branch.addr not in self.incoming):
                enc = self.isa.encode(insn, self.rodata_idents, self.reloc_idents)
                effect = []
                self.isa.append_insn(effect, move, self.all_addrs, self.next_by_addr.get(move.addr),
                            self.targets_by_addr.get(move.addr), self.rodata_idents, self.reloc_idents)
                # A register MOV preserves NZCV. Capture both CMP operands
                # before emitting it, including when it overwrites either.
                lines.extend([
                    f"\t/* 0x{insn.addr:x}: CMP across a flag-preserving MOV. */",
                    f"\tARM64_SIM_A64_CMP_BRANCH_AFTER({enc.op}, {enc.dst}, {enc.src}, "
                    f"{enc.width}, {enc.aux}, {enc.imm}, "
                    f"{self.isa.COND[branch.mnemonic[2:]]}, "
                    f"{self.isa.label(self.isa.branch_target(branch.operands[0]))},",
                    *effect,
                    "\t);",
                ])
                fused.update((move.addr, branch.addr))
                return True
        # Keep a native W mask as the scalar operand of its next ADD.
        # This retains the mask's nonnegative range at memory-call sites.
        if (insn.mnemonic == 'and' and len(insn.operands) == 3
                and insn.operands[0].startswith('w') and insn.operands[2].startswith('#')
                and index + 1 < len(self.insns)):
            following = self.insns[index + 1]
            if (following.mnemonic == 'add' and len(following.operands) == 3
                    and following.operands[2].startswith('x')
                    and self.isa.reg_const(following.operands[2]) == self.isa.reg_const(insn.operands[0])
                    and following.addr == insn.addr + 4):
                self.isa.append_insn(lines, insn, self.all_addrs, self.next_by_addr.get(insn.addr),
                            self.targets_by_addr.get(insn.addr), self.rodata_idents, self.reloc_idents)
                lines.extend(['    {',
                              f'        __u64 __a64_masked_offset = ARM64_SIM_L_READ_REG({self.isa.reg_const(insn.operands[0])});',
                              '        asm volatile("" : "+r"(__a64_masked_offset));',
                              f'        ARM64_SIM_L_WRITE_REG_WIDTH({self.isa.reg_const(insn.operands[0])}, __a64_masked_offset, ARM64_WIDTH_32);',
                              '    }'])
                return True
        # Keep the low-halfword tested by UBFX/CMP as the operand of
        # the following UXTH ADD, including joins at the UBFX itself.
        # The original source register and the CMP flags remain intact.
        if (insn.mnemonic == 'cmp' and index and index + 2 < len(self.insns)
                and len(insn.operands) == 2 and insn.operands[0].startswith('w')
                and insn.operands[1].startswith('#')):
            extract, branch, address = self.insns[index - 1], self.insns[index + 1], self.insns[index + 2]
            if (extract.mnemonic == 'ubfx' and len(extract.operands) == 4
                    and all(r.startswith('w') for r in extract.operands[:2])
                    and extract.operands[0] == insn.operands[0]
                    and extract.operands[0] != extract.operands[1]
                    and branch.mnemonic == 'b.hi'
                    and address.mnemonic == 'add' and len(address.operands) == 4
                    and all(r.startswith('x') for r in address.operands[:2])
                    and address.operands[2] == extract.operands[1]
                    and address.operands[3] == 'uxth'
                    and all(i.addr not in self.incoming for i in (insn, branch, address))
                    and (extract.addr + 4, insn.addr + 4, branch.addr + 4)
                        == (insn.addr, branch.addr, address.addr)):
                amount, bits = map(self.isa.parse_imm, extract.operands[2:])
                bound = self.isa.parse_imm(insn.operands[1])
                if 0 < amount < 16 and amount + bits == 16 and 0 <= bound < (1 << bits) - 1:
                    source = self.isa.reg_const(extract.operands[1])
                    lhs = self.isa.reg_const(insn.operands[0])
                    dst, base = map(self.isa.reg_const, address.operands[:2])
                    limit = ((bound + 1) << amount) - 1
                    lines.extend([
                        '\t/* Existing halfword slice guard and its UXTH address. */',
                        '\t{',
                        f'\t\tARM64_SIM_L_SET_SUB_FLAGS(ARM64_SIM_L_READ_REG({lhs}), {bound}U, ARM64_WIDTH_32);',
                        f'\t\t__u64 __a64_halfword_offset = ARM64_SIM_L_READ_REG({source}) & 65535U;',
                        '\t\tasm volatile("" : "+r"(__a64_halfword_offset));',
                        f'{self.isa.label(branch.addr)}:',
                        f'\t\tif (__a64_halfword_offset > {limit}U) {{',
                        '#if defined(__bpf__) || defined(__BPF__)',
                        f'\t\t\tasm goto("gotol %l0" : : : : {self.isa.label(self.isa.branch_target(branch.operands[0]))});',
                        '#else',
                        f'\t\t\tgoto {self.isa.label(self.isa.branch_target(branch.operands[0]))};',
                        '#endif',
                        '\t\t}',
                        f'{self.isa.label(address.addr)}:',
                        f'\t\t__u8 __a64_halfword_tag = ARM64_SIM_L_REG_TAG({base});',
                        '\t\tif (KPROG_ARM64_ALU_USE_POINTER(ARM64_WIDTH_64, ARM64_ALU_ADD, 0, __a64_halfword_tag == ARM64_SIM_TAG_SCALAR))',
                        f'\t\t\tARM64_SIM_L_WRITE_REG_PTR_TAG({dst}, KPROG_PTR_ADD64_BITS(ARM64_SIM_L_READ_REG_PTR({base}), __a64_halfword_offset), KPROG_PTR_ADD64_TAG(__a64_halfword_tag));',
                        '\t\telse',
                        f'\t\t\tARM64_SIM_L_WRITE_REG_WIDTH({dst}, ARM64_SIM_L_READ_REG({base}) + __a64_halfword_offset, ARM64_WIDTH_64);',
                        '\t}',
                    ])
                    fused.update((branch.addr, address.addr))
                    return True
        # MOV and fixed SP stores leave NZCV and the compared register
        # unchanged. Keep a following W CSEL's comparison on that value.
        if (insn.mnemonic == 'csel' and len(insn.operands) == 4
                and all(r.startswith('w') for r in insn.operands[:3])
                and insn.operands[3] in {'cc', 'lo', 'cs', 'hs'}):
            start = index - 1
            while start >= 0 and self.insns[start].mnemonic in {'mov', 'stp'}:
                start -= 1
            compare = self.insns[start] if start >= 0 else None
            middle = self.insns[start + 1:index]
            if (compare is not None and compare.mnemonic == 'cmp'
                    and len(compare.operands) == 2 and compare.operands[0].startswith('w')
                    and compare.operands[1].startswith('#')
                    and all(i.addr not in self.incoming for i in self.insns[start + 1:index + 1])
                    and all(i.addr == compare.addr + 4 * (j + 1)
                            for j, i in enumerate(self.insns[start + 1:index + 1]))
                    and all((i.mnemonic == 'mov' and self.isa.reg_const(i.operands[0]) != self.isa.reg_const(compare.operands[0]))
                            or (i.mnemonic == 'stp' and len(i.operands) == 3
                                and i.operands[2].startswith('[sp') and i.operands[2].endswith(']'))
                            for i in middle)):
                dst, src, other, cond = insn.operands
                compared = self.isa.reg_const(compare.operands[0])
                first = '__a64_select_input' if self.isa.reg_const(src) == compared else f'(__u32)ARM64_SIM_L_READ_REG({self.isa.reg_const(src)})'
                second = '__a64_select_input' if self.isa.reg_const(other) == compared else f'(__u32)ARM64_SIM_L_READ_REG({self.isa.reg_const(other)})'
                operator = '<' if cond in {'cc', 'lo'} else '>='
                bound = self.isa.parse_imm(compare.operands[1])
                if 0 <= bound < (1 << 32):
                    lines.extend([f'\t/* 0x{insn.addr:x}: {self.isa.c_comment(insn.raw)} */',
                                  '\t{',
                                  f'\t\t__u64 __a64_select_input = (__u32)ARM64_SIM_L_READ_REG({compared});',
                                  '\t\tasm volatile("" : "+r"(__a64_select_input));',
                                  '\t\t__u64 __a64_select_value;',
                                  f'\t\tif (__a64_select_input {operator} {bound}U) {{',
                                  f'\t\t\t__a64_select_value = {first};',
                                  '\t\t} else {',
                                  f'\t\t\t__a64_select_value = {second};',
                                  '\t\t}',
                                  f'\t\tARM64_SIM_L_WRITE_REG_WIDTH({self.isa.reg_const(dst)}, __a64_select_value, ARM64_WIDTH_32);',
                                  '\t}'])
                    return True
        return False


    def append_compare_range(self, lines, index, fused):
        insn = self.insns[index]
        # Recognized headlen guards must emit their bounded data pointer.
        if (insn.mnemonic == 'cmp' and index + 1 < len(self.insns)
                and self.insns[index + 1].addr not in self.branches):
            branch = self.insns[index + 1]
            # Power-of-two CS bounds retain the existing flag lowering:
            # LLVM can turn a direct comparison into a masked temporary.
            cs_limit = (self.isa.parse_imm(insn.operands[1])
                        if branch.mnemonic in {'b.hs', 'b.cs'} and
                        insn.operands[1].startswith('#') else 0)
            if (branch.mnemonic in {'b.eq', 'b.ne', 'b.cc', 'b.lo', 'b.hi', 'b.ls',
                                   'b.ge', 'b.lt', 'b.gt', 'b.le'} or
                    cs_limit > 0 and cs_limit & (cs_limit - 1)) and branch.addr not in self.incoming:
                enc = self.isa.encode(insn, self.rodata_idents, self.reloc_idents)
                # Compare a high-bit slice by its equivalent bound on
                # the original W value, preserving the slice and CMP flags.
                range_source = None
                if (index and insn.addr not in self.incoming and len(insn.operands) == 2
                        and insn.operands[1].startswith('#')):
                    shift_index = index - 1
                    while shift_index > 0:
                        between = self.insns[shift_index]
                        if (between.addr in self.incoming or between.mnemonic not in
                                {'ldr', 'ldrb', 'ldrh', 'ldrsb', 'ldrsh', 'ldrsw'} or
                                len(between.operands) != 2 or not between.operands[1].endswith(']')):
                            break
                        shift_index -= 1
                    shift = self.insns[shift_index]
                    if (shift.mnemonic in {'lsr', 'ubfx'} and
                            all(self.isa.reg_const(i.operands[0]) not in
                                {self.isa.reg_const(shift.operands[0]), self.isa.reg_const(shift.operands[1])}
                                for i in self.insns[shift_index + 1:index]) and
                            shift.operands[2].startswith('#') and
                            self.isa.reg_const(shift.operands[0]) == enc.dst and
                            insn.operands[0].startswith('w') and
                            self.isa.reg_const(shift.operands[0]) != self.isa.reg_const(shift.operands[1])):
                        amount = self.isa.parse_imm(shift.operands[2])
                        if ((shift.mnemonic == 'lsr' and shift.operands[0].startswith('w')) or
                                (shift.mnemonic == 'ubfx' and
                                 self.isa.parse_imm(shift.operands[3]) == 32 - amount)):
                            adjust = int(branch.mnemonic in {'b.hi', 'b.ls'})
                            limit = ((self.isa.parse_imm(insn.operands[1]) + adjust) << amount) - 1
                            if 0 < amount < 32 and 0 <= limit < (1 << 32):
                                range_source = (self.isa.reg_const(shift.operands[1]), limit)
                if range_source is not None and branch.mnemonic in {'b.hi', 'b.ls', 'b.cs', 'b.hs', 'b.cc', 'b.lo'}:
                    source, limit = range_source
                    lines.extend([f'{self.isa.label(branch.addr)}:',
                                  f'    ARM64_SIM_A64_CMP_LSR32({enc.dst}, {enc.imm}, {source}, {limit}U, '
                                  f'{self.isa.COND[branch.mnemonic[2:]]}, '
                                  f'{self.isa.label(self.isa.branch_target(branch.operands[0]))});'])
                    fused.add(branch.addr)
                    return True
                lines.extend([f'\t/* 0x{insn.addr:x}: {self.isa.c_comment(insn.raw)}; '
                              f'0x{branch.addr:x}: {self.isa.c_comment(branch.raw)} */',
                              f'{self.isa.label(branch.addr)}:',
                              f'\tARM64_SIM_A64_CMP_BRANCH({enc.op}, {enc.dst}, {enc.src}, '
                              f'{enc.width}, {enc.aux}, {enc.imm}, '
                              f'{self.isa.COND[branch.mnemonic[2:]]}, '
                              f'{self.isa.label(self.isa.branch_target(branch.operands[0]))});'])
                fused.add(branch.addr)
                return True
        limit = self.csel_signed_min(self.insns, index, self.incoming)
        if limit is not None:
            dst, lhs, rhs = map(self.isa.reg_const, insn.operands[:3])
            lines.extend([
                f"\t/* 0x{insn.addr:x}: unchanged signed CMP operand and CSEL. */",
                "\t{",
                f"\t\t__u32 __a64_min = (__u32)ARM64_SIM_L_READ_REG({lhs});",
                f"\t\t__u32 __a64_other = (__u32)ARM64_SIM_L_READ_REG({rhs});",
                f"\t\tif ((__s32)__a64_min < (__s32){limit}U) {{",
                f"\t\t\tARM64_SIM_L_WRITE_REG_WIDTH({dst}, ARM64_SIM_L_TRUNC32(__a64_min), ARM64_WIDTH_32);",
                "\t\t} else",
                f"\t\t\tARM64_SIM_L_WRITE_REG_WIDTH({dst}, __a64_other, ARM64_WIDTH_32);",
                "\t}",
            ])
            return True
        return False


def append_bounded_copy(lines, index, fused, *, isa, insns, incoming, headlen_incoming, all_addrs):
    """Pass 4: preserve the native byte-copy bound, exits and flags."""
    # A zero-based unit-stride byte copy reaches equality before
    # its counter can exceed the fixed W bound. Expose that bound.
    window = insns[index - 2:index + 8] if index >= 2 else []
    if ([i.mnemonic for i in window] ==
            ['mov', 'sub', 'cmp', 'b.eq', 'add', 'ldrb', 'tst', 'strb', 'mov', 'b.ne']
            and [len(i.operands) for i in window] == [2, 3, 2, 1, 3, 2, 2, 2, 2, 1]):
        init, limit, compare, branch, step, load, test, store, advance, back = window
        bound, counter = compare.operands
        next_reg, byte = step.operands[0], load.operands[0]
        if (all(r.startswith('x') for r in (bound, counter, next_reg))
                and limit.operands[0].startswith('w')
                and isa.reg_const(limit.operands[0]) == isa.reg_const(bound)
                and limit.operands[2].startswith('#') and isa.parse_imm(limit.operands[2]) == 1
                and init.operands == (counter, 'xzr')
                and step.operands[1] == counter and step.operands[2].startswith('#')
                and isa.parse_imm(step.operands[2]) == 1
                and test.operands[0] == byte and store.operands[0] == byte
                and load.operands[1].endswith(', ' + counter + ']')
                and store.operands[1].endswith(', ' + counter + ']')
                and advance.operands == (counter, next_reg)
                and len({isa.reg_const(r) for r in (bound, counter, next_reg, byte)}) == 4
                and isa.branch_target(back.operands[0]) == compare.addr
                and isa.branch_target(branch.operands[0]) not in {i.addr for i in window}
                and headlen_incoming.get(compare.addr) == {back.addr}
                and all(i.addr not in incoming for i in window[1:] if i is not compare)
                and all(i.addr == init.addr + 4 * j for j, i in enumerate(window))):
            if (test.operands[1].startswith('#') and isa.parse_imm(test.operands[1]) == 255
                    and back.addr + 4 in all_addrs
                    and all(isa.reg_const(isa.split_operands(i.operands[1][1:-1])[0]) not in
                            {isa.reg_const(r) for r in (counter, next_reg, byte)}
                            for i in (load, store))):
                src_base = isa.split_operands(load.operands[1][1:-1])[0]
                dst_base = isa.split_operands(store.operands[1][1:-1])[0]
                lines.extend(['    {', '        int __a64_copy_handled;',
                              '        __u64 __a64_copy_result;',
                              f'        ARM64_SIM_L_COPY_SCALAR8_INTO(__a64_copy_handled, __a64_copy_result, {isa.reg_const(bound)}, {isa.reg_const(src_base)}, {isa.reg_const(dst_base)});',
                              '        if (__a64_copy_handled) {',
                              '            __u64 __a64_copy_count = (__a64_copy_result >> 8) & 4095ULL;',
                              '            __u64 __a64_copy_byte = __a64_copy_result & 255ULL;',
                              f'            ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(counter)}, __a64_copy_count, ARM64_WIDTH_64);',
                              '            if (__a64_copy_count) {',
                              f'                ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(next_reg)}, __a64_copy_count, ARM64_WIDTH_64);',
                              f'                ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(byte)}, __a64_copy_byte, ARM64_WIDTH_8);',
                              '                if (!__a64_copy_byte) {',
                              f'                    ARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_TST_IMM, {isa.reg_const(byte)}, ARM64_REG_NONE, ARM64_REG_NONE, ARM64_REG_NONE, ARM64_WIDTH_32, ARM64_AUX_ALU(0, ARM64_MOD_NONE, 0), 255ULL);',
                              f'                    goto {isa.label(back.addr + 4)};',
                              '                }', '            }',
                              f'            ARM64_SIM_L_SET_SUB_FLAGS(ARM64_SIM_L_READ_REG({isa.reg_const(bound)}), __a64_copy_count, ARM64_WIDTH_64);',
                              f'            goto {isa.label(isa.branch_target(branch.operands[0]))};',
                              '        }', '    }'])
            lines.extend([f'{isa.label(branch.addr)}:', '    {',
                          f'        __u64 __a64_copy_bound = ARM64_SIM_L_READ_REG({isa.reg_const(bound)});',
                          f'        __u64 __a64_copy_index = ARM64_SIM_L_READ_REG({isa.reg_const(counter)});',
                          '        ARM64_SIM_L_SET_SUB_FLAGS(__a64_copy_bound, __a64_copy_index, ARM64_WIDTH_64);',
                          f'        if (__a64_copy_index >= __a64_copy_bound) goto {isa.label(isa.branch_target(branch.operands[0]))};',
                          '    }'])
            fused.add(branch.addr)
            return True
    return False


def annotated_fixed_count_ops(insns, *, isa):
    """Pass 4: retain fixed copy/fill counts from native definitions."""
    values: dict[str, int] = {}
    out = []
    for insn in insns:
        annotated = insn
        if insn.mnemonic == "rep":
            count = values.get("X86_RCX")
            if count is not None:
                annotated = isa.replace(insn, sim_imm=count)
        elif insn.mnemonic == "call" and insn.reloc_symbol in {"memcpy", "memset"}:
            count = values.get("X86_RDX")
            if count is not None:
                annotated = isa.replace(insn, sim_imm=count)
        out.append(annotated)

        if insn.mnemonic == "mov" and len(insn.operands) == 2:
            dst = isa.canonical_reg(insn.operands[0])
            if dst is not None:
                if isa.is_int(insn.operands[1]):
                    values[dst] = isa.parse_int(insn.operands[1])
                else:
                    values.pop(dst, None)
            continue
        if insn.mnemonic == "xor" and len(insn.operands) == 2:
            dst = isa.canonical_reg(insn.operands[0])
            src = isa.canonical_reg(insn.operands[1])
            if dst is not None:
                if dst == src:
                    values[dst] = 0
                else:
                    values.pop(dst, None)
            continue
        if insn.operands:
            dst = isa.canonical_reg(insn.operands[0])
            if dst is not None:
                values.pop(dst, None)
    return out
