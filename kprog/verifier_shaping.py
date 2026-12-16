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


def arm64_section_map_relocations(functions, native, bindings, *, isa):
    """Bind a section-relative native address to its recorded direct map value."""
    from elftools.elf.elffile import ELFFile

    aliases = {}
    with Path(native).open('rb') as stream:
        elf = ELFFile(stream)
        symbols = elf.get_section_by_name('.symtab')
        for binding in bindings:
            offset = binding.get('value_offset')
            if offset is None:
                continue
            for symbol in symbols.get_symbol_by_name(binding['name']) or []:
                index = symbol['st_shndx']
                if not isinstance(index, int) or symbol['st_value'] != offset:
                    continue
                section = elf.get_section(index)
                if section['sh_size'] != binding['value_size']:
                    continue
                aliases[(f'__arm64_section_Some(SectionIndex({index}))', offset)] = binding['name']
    return type(functions)((name, [
        isa.replace(insn, reloc_symbol=aliases.get(
            (insn.reloc_symbol, insn.reloc_addend), insn.reloc_symbol))
        for insn in body]) for name, body in functions.items())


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


def readonly_copy_declarations(objects):
    """Carry the next-zero extent and immutable object identity into byte copies."""
    lines = []
    for name, data in objects:
        end = None
        lengths = [0] * len(data)
        for offset in range(len(data) - 1, -1, -1):
            if data[offset] == 0: end = offset
            if end is not None and end - offset < 4095:
                lengths[offset] = end - offset + 1
        lines.append(f'static const __u32 {name}_copy_length[] = {{' + ','.join(map(str, lengths)) + '};')
    lines.extend(['#undef ARM64_SIM_L_READONLY_COPY_LENGTH_INTO',
                  '#define ARM64_SIM_L_READONLY_COPY_LENGTH_INTO(OUTPUT, PTR) \\',
                  '    do { (OUTPUT) = 0; \\'])
    for name, data in objects:
        offset = f'((__u64)(long)(PTR) - (__u64)(long){name})'
        lines.extend([f'        if (__builtin_constant_p({offset}) && {offset} < {len(data)}ULL) \\',
                      f'            (OUTPUT) = {name}_copy_length[{offset}]; \\'])
    lines.append('    } while (0)')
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



def arm64_dead_join_registers(functions, *, isa):
    """Native GPR liveness; unknown operations retain their explicit operands."""
    result = {}
    defining = set("sub mov adrp adr add ldr ldrb ldrh ldrsb ldrsh ldrsw lsr asr lsl orr ands and cinv orn neg eor mvn ubfx sbfx ubfiz subs adds csel cset".split())
    def registers(operand):
        return {int(n) for n in re.findall(r'\b[xw](\d+)\b', operand)}
    for body in functions.values():
        if any(i.mnemonic in {'br', 'blr'} for i in body):
            continue
        by_addr = {i.addr: i for i in body}
        following = {i.addr: j.addr for i, j in zip(body, body[1:])}
        successors, predecessors, effects = {}, {}, {}
        for i in body:
            op, args = i.mnemonic, ', '.join(i.operands)
            used, defined = registers(args), set()
            edges = [following[i.addr]] if i.addr in following else []
            if op == 'ret':
                used, edges = set(range(31)), []
            elif op == 'bl':
                if isa.is_helper_symbol(i.reloc_symbol) or isa.is_kfunc_symbol(i.reloc_symbol):
                    used, defined = set(range(8)), set(range(19)) | {30}
                else:
                    used, defined = set(range(31)), set()
            elif op in defining:
                defined = registers(i.operands[0])
                used = registers(', '.join(i.operands[1:]))
            elif op == 'ldp':
                defined = registers(', '.join(i.operands[:2]))
                used = registers(', '.join(i.operands[2:]))
            if ('[' in args and (']!' in args or '],' in args)):
                base = registers(args[args.index('['):].split(',')[0])
                used |= base
                defined |= base
            if op == 'b' or op.startswith('b.') or op in {'cbz', 'cbnz', 'tbz', 'tbnz'}:
                target = isa.branch_target(i.operands[-1])
                edges = ([target] if target in by_addr else []) + ([] if op == 'b' else edges)
            successors[i.addr], effects[i.addr] = edges, (used, defined)
            for target in edges:
                predecessors.setdefault(target, set()).add(i.addr)
        live = {i.addr: set() for i in body}
        changed = True
        while changed:
            changed = False
            for i in reversed(body):
                used, defined = effects[i.addr]
                incoming = used | (set().union(*(live[a] for a in successors[i.addr])) - defined)
                if incoming != live[i.addr]:
                    live[i.addr], changed = incoming, True
        for i in body:
            if len(predecessors.get(i.addr, ())) > 1:
                result[i.addr] = sorted(set(range(30)) - live[i.addr])
    return result



def arm64_masked_ranges(text, functions, *, isa):
    """Pass 2: retain a masked unsigned guard through a native UBFIZ."""
    # Canonicalize only unobserved architectural state. Keep the payload, tag
    # and width together through the existing register-write operation.
    for addr, dead in arm64_dead_join_registers(functions, isa=isa).items():
        marker = f'arm64_l_{addr:x}:\n'
        if marker in text and dead:
            writes = ''.join(f'\tARM64_SIM_L_WRITE_REG_WIDTH(ARM64_X{r}, 0ULL, ARM64_WIDTH_64);\n' for r in dead)
            text = text.replace(marker, marker + writes, 1)
    # A joined scalar address input keeps its native bits and full width.
    # Use one scalar expression for subsequent reads on each predecessor path.
    for body in functions.values():
        predecessors = {}
        for index, insn in enumerate(body):
            if insn.mnemonic not in {'ret', 'b', 'br'} and index + 1 < len(body):
                predecessors.setdefault(body[index + 1].addr, set()).add(insn.addr)
            if insn.mnemonic == 'b' or insn.mnemonic.startswith('b.') or insn.mnemonic in {'cbz', 'cbnz', 'tbz', 'tbnz'}:
                target = isa.branch_target(insn.operands[-1])
                predecessors.setdefault(target, set()).add(insn.addr)
        for index, insn in enumerate(body):
            if (insn.mnemonic != 'add' or len(insn.operands) != 3 or index + 2 >= len(body) or
                    not re.fullmatch(r'x(?:[0-9]|[12][0-9]|30)', insn.operands[1]) or
                    not insn.operands[2].startswith('#')):
                continue
            guard, load = body[index + 1:index + 3]
            if (guard.mnemonic != 'tbz' or len(guard.operands) != 3 or
                    guard.operands[0] != insn.operands[0] or isa.parse_imm(guard.operands[1]) != 63 or
                    load.mnemonic != 'ldr' or len(load.operands) != 2 or
                    load.operands[1] != f'[{insn.operands[0]}]'):
                continue
            reg = isa.reg_const(insn.operands[1])
            # Liveness writes may separate a join label from its instruction.
            match = re.search(
                rf'(arm64_l_{insn.addr:x}:\n)'
                r'((?:\tARM64_SIM_L_WRITE_REG_WIDTH\(ARM64_X\d+, 0ULL, ARM64_WIDTH_64\);\n)*)'
                rf'(\t/\* 0x{insn.addr:x}:)', text)
            if match is None:
                continue
            marker = match[0]
            canonical = ('#if defined(__bpf__) || defined(__BPF__)\n'
                f'\tif (ARM64_SIM_L_REG_TAG({reg}) == ARM64_SIM_TAG_SCALAR) {{\n'
                f'\t\t__u64 __a64_join_value = ARM64_SIM_L_READ_REG({reg});\n'
                '\t\tasm volatile("%0 |= 0" : "+r"(__a64_join_value));\n'
                f'\t\tARM64_SIM_L_WRITE_REG_WIDTH({reg}, __a64_join_value, ARM64_WIDTH_64);\n'
                '\t}\n#endif\n')
            if len(predecessors.get(insn.addr, ())) >= 2:
                text = text.replace(marker, match[1] + match[2] + canonical + match[3], 1)
            # At the field-load diamond, retain all NZCV bits and branch on Z.
            # Materializing Z keeps predecessor operand identities out of the
            # branch representation without changing architectural values.
            if index + 6 < len(body):
                compare, branch = body[index + 5:index + 7]
                if (compare.mnemonic == 'cmp' and len(compare.operands) == 2 and
                        compare.operands[0] == insn.operands[1] and
                        re.fullmatch(r'x(?:[0-9]|[12][0-9]|30)', compare.operands[1]) and
                        branch.mnemonic in {'b.eq', 'b.ne'}):
                    lhs, rhs = map(isa.reg_const, compare.operands)
                    cond = 'ARM64_COND_' + branch.mnemonic[2:].upper()
                    label = isa.label(isa.branch_target(branch.operands[-1]))
                    fused = (f'\tARM64_SIM_A64_CMP_BRANCH(ARM64_OP_CMP_REG, {lhs}, {rhs}, '
                        f'ARM64_WIDTH_64, ARM64_AUX_ALU(0, ARM64_MOD_NONE, 0), 0, {cond}, {label});')
                    flag_branch = ('#if defined(__bpf__) || defined(__BPF__)\n'
                        '\tdo {\n'
                        f'\t\tARM64_SIM_L_SET_SUB_FLAGS(ARM64_SIM_L_READ_REG({lhs}), '
                        f'ARM64_SIM_L_READ_REG({rhs}), ARM64_WIDTH_64);\n'
                        '\t\t__u64 __a64_join_z = __a64_z;\n'
                        '\t\tasm volatile("%0 |= 0" : "+r"(__a64_join_z));\n'
                        '\t\t__a64_z = __a64_join_z;\n'
                        f'\t\tif (ARM64_SIM_L_EVAL_COND({cond})) goto {label};\n'
                        '\t} while (0);\n#else\n' + fused + '\n#endif')
                    text = text.replace(fused, flag_branch, 1)
    original = text
    for body in functions.values():
        if any(i.mnemonic in {'br', 'blr'} for i in body):
            continue
        incoming = set()
        for i in body:
            if i.mnemonic in {'b', 'bl'} or i.mnemonic.startswith('b.'):
                incoming.add(isa.branch_target(i.operands[0]))
            elif i.mnemonic in {'cbz', 'cbnz', 'tbz', 'tbnz'}:
                incoming.add(isa.branch_target(i.operands[-1]))
        for maskop, cmp, branch, shift in zip(body, body[1:], body[2:], body[3:]):
            if ([i.mnemonic for i in (maskop, cmp, branch, shift)] !=
                    ['and', 'cmp', 'b.cc', 'ubfiz'] or
                    any(i.addr in incoming for i in (cmp, branch, shift)) or
                    [len(i.operands) for i in (maskop, cmp, shift)] != [3, 2, 4]):
                continue
            dst, source, immediate = maskop.operands
            if (not dst.startswith('w') or not source.startswith('w') or
                    dst == source or cmp.operands[0] != dst or
                    shift.operands[:2] != (source, source) or
                    not all(v.startswith('#') for v in
                        (immediate, cmp.operands[1], *shift.operands[2:]))):
                continue
            mask, limit, count, width = map(isa.parse_imm,
                (immediate, cmp.operands[1], *shift.operands[2:]))
            full = mask | 1
            if (mask <= 0 or mask & 1 or full & (full + 1) or
                    limit <= 0 or limit > mask or limit & 1 or
                    count <= 0 or width <= 0 or count + width > 32 or full >= 1 << width):
                continue
            position = body.index(maskop)
            if position < 4:
                continue
            load, highmask, highcmp, highbranch = body[position-4:position]
            if ([i.mnemonic for i in (load, highmask, highcmp, highbranch)] !=
                    ['ldrb', 'and', 'cmp', 'b.ne'] or
                    any(i.addr in incoming for i in (highmask, highcmp, highbranch, maskop)) or
                    load.operands[0] != source or len(highmask.operands) != 3 or
                    highmask.operands[:2] != (dst, source) or
                    highcmp.operands[0] != dst or
                    not all(v.startswith('#') for v in (highmask.operands[2], highcmp.operands[1]))):
                continue
            upper_mask = isa.parse_imm(highmask.operands[2])
            high = isa.parse_imm(highcmp.operands[1])
            if upper_mask != (255 ^ full) or high & ~upper_mask:
                continue
            target = isa.branch_target(branch.operands[0])
            high_target = isa.branch_target(highbranch.operands[0])
            reg, compared = isa.reg_const(source), isa.reg_const(dst)
            high_guard = (f'	ARM64_SIM_A64_CMP_BRANCH(ARM64_OP_CMP_IMM, {compared}, '
                          f'ARM64_REG_NONE, ARM64_WIDTH_32, ARM64_AUX_ALU(0, ARM64_MOD_NONE, 0), '
                          f'{high}ULL, ARM64_COND_NE, arm64_l_{high_target:x});')
            if high_guard not in text:
                continue
            guard = (f'\tARM64_SIM_A64_CMP_BRANCH(ARM64_OP_CMP_IMM, {compared}, '
                     f'ARM64_REG_NONE, ARM64_WIDTH_32, ARM64_AUX_ALU(0, ARM64_MOD_NONE, 0), '
                     f'{limit}ULL, ARM64_COND_CC, arm64_l_{target:x});')
            operation = (f'\tARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_BITFIELD, {reg}, {reg}, '
                         f'ARM64_REG_NONE, ARM64_REG_NONE, ARM64_WIDTH_32, '
                         f'ARM64_AUX_BITFIELD(ARM64_BITFIELD_UBFIZ, {count}, {width}), 0);')
            if guard not in text or operation not in text:
                continue
            variable = f'__a64_masked_{branch.addr:x}'
            replacement = '\n'.join([
                '	{',
                f'		__u32 {variable} = ARM64_SIM_L_READ_REG({reg});',
                f'		asm volatile("%0 = %0" : "+r"({variable}));',
                f'		ARM64_SIM_L_SET_SUB_FLAGS(ARM64_SIM_L_READ_REG({compared}), {high}U, ARM64_WIDTH_32);',
                f'		if ({variable} < {high}U) goto arm64_l_{high_target:x};',
                f'		asm volatile("" : : "r"({variable}));',
                f'		if ({variable} > {high | full}U) goto arm64_l_{high_target:x};',
            ])
            text = text.replace(high_guard, replacement, 1)
            replacement = '\n'.join([
                f'		{variable} &= {full}U;',
                f'		ARM64_SIM_L_SET_SUB_FLAGS(ARM64_SIM_L_READ_REG({compared}), {limit}U, ARM64_WIDTH_32);',
                f'		if ({variable} < {limit}U) goto arm64_l_{target:x};',
            ])
            text = text.replace(guard, replacement, 1)
            value = f'({(high & ((1 << width) - 1)) << count}U | ({variable} << {count}))'
            replacement = f'		ARM64_SIM_L_WRITE_REG_WIDTH({reg}, {value}, ARM64_WIDTH_32);\n\t}}'
            begin = text.index(f'arm64_l_{shift.addr:x}:')
            stop = text.find('\narm64_l_', begin + 1)
            if stop < 0: stop = len(text)
            text = text[:begin] + text[begin:stop].replace(operation, replacement, 1) + text[stop:]
    if text != original:
        declarations = [
            '#if defined(__bpf__) || defined(__BPF__)',
            '#undef KPROG_ARM64_APPLY_WIDTH',
            '#define KPROG_ARM64_APPLY_WIDTH(VALUE, WIDTH) '
            '((WIDTH)==ARM64_WIDTH_32 ? '
            '({ __u32 __a64_word=(VALUE); asm volatile("%0 = %0" : "+w"(__a64_word)); (__u64)__a64_word; }) : '
            '((VALUE) & KPROG_ARM64_WIDTH_MASK(WIDTH)))',
            '#endif',
        ]
        marker = '#include "../arm64_sim_local_bpf.h"'
        text = text.replace(marker, marker + '\n' + '\n'.join(declarations), 1)
    return text


def x86_dead_reload_upper_bits(insns, *, isa):
    """Prove a full reload's upper half unobserved before its next definition.

    Instruction effects come from the linked native image. Calls, returns,
    indirect control flow and missing effects are observation boundaries.
    """
    by = {i.addr: i for i in insns}
    following = {a.addr: b.addr for a, b in zip(insns, insns[1:])}
    result = set()
    for reload in insns:
        if reload.mnemonic != 'mov' or len(reload.operands) != 2:
            continue
        dst = isa.reg_info(reload.operands[0])
        if (not dst or dst[1:] != (64, 0) or dst[0] == 'X86_RSP' or
                not isa.is_mem(reload.operands[1])):
            continue
        pending = [(following.get(reload.addr), 0xffffffff00000000)]
        seen = set()
        valid = True
        while pending and valid:
            pc, bits = pending.pop()
            if (pc, bits) in seen:
                continue
            seen.add((pc, bits))
            i = by.get(pc)
            if (i is None or i.effects is None or i.mnemonic in {'call', 'ret'} or
                    isa.is_indirect_branch(i)):
                valid = False
                break
            if dict(i.effects.reads).get(dst[0], 0) & bits:
                valid = False
                break
            bits &= ~dict(i.effects.writes).get(dst[0], 0)
            if not bits:
                continue
            children = [] if i.mnemonic == 'jmp' else [following.get(pc)]
            if i.mnemonic.startswith('j'):
                if not i.operands or not isa.has_direct_branch_target(i.operands[0]):
                    valid = False
                    break
                children.append(i.reloc_target if i.reloc_target is not None
                                else isa.branch_target(i.operands[0]))
            pending.extend((child, bits) for child in children)
        if valid:
            result.add(reload.addr)
    return result


def append_x86_fixed_stack_load(lines, insn, states, *, isa, stack_bytes,
                                scalar_low_word=False, stack_value_words=None,
                                scalar_value_words=None):
    """Use an agreed native RSP coordinate; retain the cell value and tag."""
    if (insn.mnemonic != 'mov' or len(insn.operands) != 2 or
            insn.reloc_symbol or not states or not isa.is_mem(insn.operands[1])):
        return False
    dst = isa.reg_info(insn.operands[0])
    if not dst or dst[1:] != (64, 0) or dst[0] == 'X86_RSP' or isa.operand_width(insn.operands[1]) != 64:
        return False
    base, index, _, disp = isa.parse_mem_terms(insn.operands[1])
    if base != 'X86_RSP' or index != 'X86_REG_NONE':
        return False
    regs = tuple(dict.fromkeys(r[0] for r in isa.REGS.values()))
    origins = [s.aliases[regs.index(base)] for s in states]
    if not all(type(v) is int and v == origins[0] for v in origins):
        return False
    offset = origins[0] + disp
    if offset < -stack_bytes or offset + 8 > 0:
        return False
    # This is precisely MOV_LOAD's STACK arm, with the proven coordinate
    # substituted before LLVM. The RSP recovery arm is always disabled.
    # Keep the raw read first, the saved-value read second and both tag arms.
    # STACK_VALUES_READ checks that its cell is at or above the current RSP.
    # At an aligned, allocated fixed coordinate that follows from the same
    # incoming RSP fact used for the effective address. Select the one cell
    # with the same saved-value tag filter.
    allocated = disp >= 0 and offset % 8 == 0 and stack_bytes % 8 == 0
    saved_read = [
        f'\t\tstruct x86_sim_stack_value __x86_fixed_saved = X86_SIM_L_STACK_VALUES_READ(X86_SIM_L_STACK_INDEX({offset}), X86_WIDTH_64);']
    sv_declared = False
    sv_in_scalar = False
    if allocated:
        cell = (offset + stack_bytes) // 8
        sv_declared = stack_value_words is None or cell in stack_value_words
        sv_in_scalar = sv_declared and (scalar_value_words is None or cell in scalar_value_words)
        if sv_declared:
            # Tag bits are simulator bookkeeping. No store separates these reads;
            # sample the one cell once and retain the original full-width filter.
            sv_read = [
                '\t\tstruct x86_sim_stack_value __x86_fixed_saved = {0};',
                f'\t\t__u8 __x86_fixed_tag = X86_SIM_L_SV_TAG_GET({cell});',
                '\t\tif ((__x86_fixed_tag != X86_SIM_TAG_SCALAR && __x86_fixed_tag < X86_SIM_TAG_SPILLED_U8) || __x86_fixed_tag == X86_SIM_TAG_RODATA) {',
                '\t\t\t__x86_fixed_saved.tag = __x86_fixed_tag;',
                f'\t\t\t__x86_fixed_saved.pointer = X86_SIM_L_SV_PTR({cell});',
                '\t\t}']
            if sv_in_scalar:
                saved_read = sv_read
            else:
                saved_read = [
                    '#ifndef KPROG_X86_SCALAR_CELL_STORAGE',
                    *sv_read,
                    '#else',
                    '\t\tstruct x86_sim_stack_value __x86_fixed_saved = {0};',
                    '#endif']
        else:
            # Cell is omitted from X86_SIM_STACK_VALUE_WORDS (no saved pointer/narrow
            # tag can inhabit it), so X86_SIM_L_STACK_VALUES_READ yields {0}.
            saved_read = ['\t\tstruct x86_sim_stack_value __x86_fixed_saved = {0};']
    # Exact reaching full-width native stores can prove a pointer cell.
    # Select its existing saved-pointer arm without introducing a scalar join.
    cell_tags = [dict(getattr(state, 'cell_tags', ())).get(offset) for state in states]
    pointer_tags = {2: 1, 4: 2, 8: 3, 16: 4, 32: 5, 64: 6}
    if sv_in_scalar and cell_tags[0] in pointer_tags and all(tag == cell_tags[0] for tag in cell_tags):
        tag = pointer_tags[cell_tags[0]]
        lines.extend([f'x86_l_{insn.addr:x}:',
            f'\t/* 0x{insn.addr:x}: {isa.c_comment(insn.raw)} */',
            '\t{',
            f'\t\t__u64 __x86_fixed_value = X86_SIM_L_STACK_READ({offset}, X86_WIDTH_64);',
            f'\t\tX86_SIM_L_WRITE_REG_PTR_TAG({dst[0]}, X86_SIM_L_SV_PTR({cell}), {tag}U);',
            '\t}'])
        return True
    lines.extend([f'x86_l_{insn.addr:x}:',
        f'\t/* 0x{insn.addr:x}: {isa.c_comment(insn.raw)} */',
        '\t{',
        f'\t\t__u64 __x86_fixed_value = X86_SIM_L_STACK_READ({offset}, X86_WIDTH_64);',
        *saved_read,
        '\t\tX86_SIM_L_SAVED_NARROW_INTO(__x86_fixed_value, __x86_fixed_saved, X86_OP_MOV_LOAD, X86_WIDTH_64);',
        *([ '\t\tif (__x86_fixed_saved.tag == X86_SIM_TAG_SPILLED_SCALAR)',
            f'\t\t\tX86_SIM_L_WRITE_REG_WIDTH({dst[0]}, (__u64)(long)__x86_fixed_saved.pointer, X86_WIDTH_32);',
            '\t\telse'] if scalar_low_word else []),
        '\t\tif (__x86_fixed_saved.tag != X86_SIM_TAG_SCALAR)',
        f'\t\t\tX86_SIM_L_WRITE_REG_PTR_TAG({dst[0]}, __x86_fixed_saved.pointer, __x86_fixed_saved.tag == X86_SIM_TAG_SPILLED_SCALAR ? X86_SIM_TAG_SCALAR : __x86_fixed_saved.tag);',
        '\t\telse',
        f'\t\t\tX86_SIM_L_WRITE_REG_WIDTH({dst[0]}, __x86_fixed_value, X86_WIDTH_{32 if scalar_low_word else 64});',
        '\t}'])
    return True


def x86_address_provenance_declarations():
    """Pass 2: a scale-one index can supply the effective address's pointer."""
    return [
        '#if defined(__bpf__) || defined(__BPF__)',
        '#undef X86_SIM_L_STORE_ADDRESS_TAG',
        '#define X86_SIM_L_STORE_ADDRESS_TAG(BASE, AUX) '
        '((X86_SIM_L_REG_TAG(BASE) == X86_SIM_TAG_SCALAR && '
        'KPROG_X86_MEM_INDEX_PRESENT(X86_MEM_AUX_INDEX(AUX)) && '
        'X86_MEM_AUX_SCALE_LOG2(AUX) == 0 && '
        'X86_SIM_L_MEMORY_TAG(X86_SIM_L_REG_TAG(X86_MEM_AUX_INDEX(AUX)))) ? '
        'X86_SIM_L_REG_TAG(X86_MEM_AUX_INDEX(AUX)) : X86_SIM_L_REG_TAG(BASE))',
        '#endif', '',
    ]


def fault_recovered_load(insn, indent, *, isa, scalar_only=False):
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
        name = 'x86_sim_inline_scalar_fault_load' if scalar_only else 'x86_sim_inline_fault_load'
        expression = (f"{name}(&__x86_inline_bindings, "
                      f"{dst}, {isa.mem_base_reg(memory)}, {isa.WIDTH_CONST[isa.operand_width(memory)]}, "
                      f"{isa.WIDTH_CONST[width]}, {shift}, {signed}, {isa.mem_aux(memory)}, "
                      f"x86_simm({isa.c_u64(isa.mem_disp(memory))}))")
        return f"{indent}{expression};" if scalar_only else f"{indent}if (!{expression}) {{"

    return None


def scalar_recovered_load(insn, states, *, isa, scalar_tag):
    """Select the existing recovered scalar read on unanimous native tags."""
    if not states or insn.reloc_symbol or len(insn.operands) != 2 or not isa.is_mem(insn.operands[1]):
        return None
    base = isa.mem_base_reg(insn.operands[1])
    regs = tuple(dict.fromkeys(r[0] for r in isa.REGS.values()))
    if base == 'X86_RSP' or base not in regs:
        return None
    n = regs.index(base)
    if any(not s.tags or s.tags[n] != scalar_tag for s in states):
        return None
    return fault_recovered_load(insn, '\t', isa=isa, scalar_only=True)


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


def color_stack_words(accesses, words, live_after=None):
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
    if live_after is not None:
        live_after.update({pc: {word for word in words if live & bits[word]}
                           for pc, live in after.items()})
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

_PURE_DEF_OP = re.compile(
    r'\s*(?:dead )?\$[rw](\d+) = (?:'
    r'COPY|FI_ri|LD_imm64|'
    r'MOV_(?:rr|rr_32|ri|ri_32|32_64)|'
    r'(?:ADD|SUB|MUL|AND|OR|XOR|SLL|SRL|SRA)_(?:rr|ri|rr_32|ri_32)|'
    r'NEG_(?:64|32)|'
    r'(?:BE|LE)(?:16|32|64)|'
    r'BSWAP(?:16|32|64)'
    r')\b'
)


def remove_dead_pure_definitions(document):
    """Drop block-local dead pure register definitions before BPF PEI.

    Rematerializing private frame spills removes spill stores after LLVM
    register allocation, when MachineDCE will not run again. Hoisted pure
    pointer/scalar arithmetic left behind can remain dead yet still trigger
    verifier errors (such as pointer += pointer) on paths where the input
    register carries a different tag.
    """
    head, body = document.split('body:             |', 1)
    blocks = machine_blocks(body)
    removed = []
    for number, block in blocks.items():
        if block['successors']:
            live = set().union(*(blocks[n]['liveins'] for n in block['successors']))
        else:
            live = {0}
        kept = []
        for line in reversed(block['lines']):
            if not line.strip() or line.lstrip().startswith(('DBG_', 'successors:', 'liveins:')):
                kept.append(line)
                continue
            used, definitions = register_effects(line)
            if (definitions and definitions.issubset(range(10))
                    and not (definitions & live)
                    and ' :: ' not in line
                    and 'volatile' not in line
                    and 'atomic' not in line
                    and _PURE_DEF_OP.match(line)):
                removed.append(dict(block=number, instruction=line.strip()))
                continue
            live = (live - definitions) | used
            kept.append(line)
        block['lines'] = list(reversed(kept))
    if not removed:
        return document, removed
    return head + 'body:             |\n' + '\n'.join(
        b['label'] + '\n' + '\n'.join(b['lines']) for b in blocks.values()) + '\n', removed



def lower(path, low, high):
    return lower_text(path.read_text(), low, high)


def packed_half_lifetimes(blocks, accesses, low, high):
    """Prove live halves and whole-word initialization from scalar accesses.

    An access is (is_store, original_slot). A store need not preserve a half
    that no subsequent source load observes before its next definition.
    """
    parents = {n: set() for n in blocks}
    effects, generated, killed, stores = {}, {}, {}, {}
    for n, block in blocks.items():
        for target in block['successors']:
            parents[target].add(n)
        generated[n] = killed[n] = 0
        stores[n] = False
        effects[n] = []
        for i in range(len(block['lines'])):
            if (n, i) not in accesses:
                continue
            write, slot = accesses[n, i]
            bit = 1 if slot == low else 2
            effects[n].append((i, write, bit))
            if write:
                killed[n] |= bit
                stores[n] = True
            else:
                generated[n] |= bit & ~killed[n]
    live = dict.fromkeys(blocks, 0)
    queue, queued = deque(blocks), set(blocks)
    while queue:
        n = queue.popleft()
        queued.remove(n)
        outgoing = 0
        for target in blocks[n]['successors']:
            outgoing |= live[target]
        incoming = generated[n] | (outgoing & ~killed[n])
        if incoming != live[n]:
            live[n] = incoming
            for parent in parents[n] - queued:
                queue.append(parent)
                queued.add(parent)
    preserve = {}
    for n, block in blocks.items():
        current = 0
        for target in block['successors']:
            current |= live[target]
        for i, write, bit in reversed(effects[n]):
            if write:
                preserve[n, i] = bool(current & (3 ^ bit))
                current &= ~bit
            else:
                current |= bit

    # Each packed STD defines the complete physical word. Keep the entry
    # initializer whenever a generated LDD could precede the first such STD.
    entry = next(iter(blocks))
    initialized = dict.fromkeys(blocks, True)
    queue, queued = deque(blocks), set(blocks)
    while queue:
        n = queue.popleft()
        queued.remove(n)
        incoming = n != entry and bool(parents[n]) and all(initialized[p] for p in parents[n])
        outgoing = incoming or stores[n]
        if outgoing != initialized[n]:
            initialized[n] = outgoing
            for target in set(blocks[n]['successors']) - queued:
                queue.append(target)
                queued.add(target)
    needs_entry = False
    for n in blocks:
        current = n != entry and bool(parents[n]) and all(initialized[p] for p in parents[n])
        for i, write, _ in effects[n]:
            if (not write or preserve[n, i]) and not current:
                needs_entry = True
            current |= write
    return preserve, needs_entry



def sink_compared_spills(blocks, slots):
    """Refresh a private scalar spill on its compared taken edge.

    The refreshed value is identical to the original store. A shared successor
    gets a separate edge block so other incoming values remain unchanged.
    """
    parents = {n: set() for n in blocks}
    for n, block in blocks.items():
        for target in block['successors']:
            parents[target].add(n)
    changes = []
    for n, block in list(blocks.items()):
        if len(block['successors']) != 2:
            continue
        instructions = [(i, line) for i, line in enumerate(block['lines'])
                        if line.strip() and not line.lstrip().startswith(
                            ('successors:', 'liveins:', 'DBG_'))]
        if len(instructions) < 2:
            continue
        (_, store), (branch_index, branch) = instructions[-2:]
        match = re.fullmatch(r'\s*STW32 (?:killed )?\$w(\d+), %stack\.(\d+), 0(?:, debug-location !\d+)?', store)
        if not match or int(match[2]) not in slots:
            continue
        source = int(match[1])
        if not re.match(r'\s*J(?:EQ|NE|ULT|ULE|UGT|UGE|SLT|SLE|SGT|SGE)_(?:rr|ri)_32 ', branch):
            continue
        used, defined = register_effects(branch)
        if source not in used or defined:
            continue
        target_match = re.search(r'%bb\.(\d+)', branch)
        if target_match is None:
            continue
        target = int(target_match[1])
        if target not in block['successors'] or target == n:
            continue
        edge = target
        split = parents[target] != {n}
        if split:
            edge = max(blocks) + 1
            liveins = blocks[target]['liveins'] | {source}
            lanes = ', '.join(f'$r{r}' for r in sorted(liveins))
            blocks[edge] = dict(label=f'  bb.{edge}:', successors=[target],
                                liveins=liveins, lines=[f'    successors: %bb.{target}',
                                f'    liveins: {lanes}', store, f'    JMP %bb.{target}'])
            block['successors'] = [edge if t == target else t for t in block['successors']]
            block['lines'] = [re.sub(r'%bb\.'+str(target)+r'(?!\d)', f'%bb.{edge}', line)
                              if line.lstrip().startswith('successors:') else line
                              for line in block['lines']]
            branch = re.sub(r'%bb\.'+str(target)+r'(?!\d)', f'%bb.{edge}', branch)
        else:
            successor = blocks[target]
            successor['liveins'].add(source)
            lines = successor['lines']
            livein = next((i for i, line in enumerate(lines) if line.lstrip().startswith('liveins:')), None)
            if livein is None:
                lines.insert(0, f'    liveins: $w{source}')
            elif source not in registers(lines[livein]):
                lines[livein] += f', $w{source}'
            start = next((i for i, line in enumerate(lines) if line.strip() and
                          not line.lstrip().startswith(('successors:', 'liveins:'))), len(lines))
            lines.insert(start, store)
        block['lines'][branch_index] = re.sub(r'killed (\$w' + str(source) + r')(?!\d)', r'\1', branch)
        changes.append(dict(block=n, slot=int(match[2]), source=source,
                            successor=target, edge=edge, split=split))
    if any(change['split'] for change in changes):
        # The YAML document end belongs after every machine block, including
        # newly appended edges, rather than inside the old final block.
        terminators = []
        for block in blocks.values():
            terminators += [line for line in block['lines'] if line.strip() == '...']
            block['lines'] = [line for line in block['lines'] if line.strip() != '...']
        blocks[next(reversed(blocks))]['lines'].extend(terminators)
    return changes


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
    compared_spills = sink_compared_spills(blocks, {low, high})
    access_pattern = r'\s*(?:STW32 (?:killed )?\$w\d+, |(?:dead )?\$w\d+ = LDW32 )%stack\.(\d+), 0(?:, debug-location !(?:\d+|DILocation\([^\n]*\)))?'
    accesses = {}
    for n, block in blocks.items():
        for i, line in enumerate(block['lines']):
            selected = set(map(int, re.findall(r'%stack\.(\d+)', line))) & {low, high}
            if not selected:
                continue
            match = re.fullmatch(access_pattern, line)
            if not match or len(selected) != 1:
                raise ValueError(f'Unsupported selected spill access: {line}')
            accesses[n, i] = line.lstrip().startswith('ST'), int(match[1])
    preserve, needs_entry = packed_half_lifetimes(blocks, accesses, low, high)
    changes = [dict(compared_spills=compared_spills)] if compared_spills else []
    for block, data in blocks.items():
        live = set().union(*(blocks[n]['liveins'] for n in data['successors']))
        rewritten = []
        for index in range(len(data['lines']) - 1, -1, -1):
            line = data['lines'][index]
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
            store = re.fullmatch(r'\s*STW32 (?:killed )?\$w(\d+), %stack\.(\d+), 0(?:, debug-location !(?:\d+|DILocation\([^\n]*\)))?', line)
            load = re.fullmatch(r'\s*(?:dead )?\$w(\d+) = LDW32 %stack\.(\d+), 0(?:, debug-location !(?:\d+|DILocation\([^\n]*\)))?', line)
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
                if preserve[block, index]:
                    replacement.append(f'$r{first} = LDD %stack.{low}, 0')
                else:
                    replacement.append(f'$r{first} = MOV_ri 0')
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
                record = dict(block=block, original=line.strip(), scratch=[first, second],
                              preserves_other_half=preserve[block, index],
                              entry_initializer=needs_entry)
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
    if needs_entry:
        entry = blocks[next(iter(blocks))]
        free = sorted(set(range(10)) - entry['liveins'])
        if not free:
            raise ValueError('No dead entry register for initializing private packed word')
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


def local_u32_stores(body, *, individual=False, scalar_loads=True, known_u32_cells=()):
    """Prove zero upper halves from local machine definitions, never live-ins."""
    known = set()
    stores = {}
    proved = set()
    for index, line in enumerate(body.splitlines()):
        if re.match(r'  bb\.\d+', line):
            known.clear()
        if line.lstrip().startswith('DBG_'):
            continue
        store = re.match(r'\s*STD (?:killed )?\$r(\d+), %stack\.(\d+), 0(?:,|\s*$)', line)
        if store:
            register, slot = map(int, store.groups())
            stores[slot] = stores.get(slot, True) and register in known
            if register in known:
                proved.add(index)
        if re.search(r"\b(?:CALL|JAL)\w*\b", line):
            known.difference_update(range(6))
        before = set(known)
        for register in re.findall(r'(?:implicit-def|\bdef|early-clobber) (?:dead )?\$[rw](\d+)', line):
            known.discard(int(register))
        lhs = line.split('=',1)[0] if '=' in line else ''
        known.difference_update(int(n) for n in re.findall(r'\$[rw](\d+)',lhs))
        defined = re.match(r'\s*(?:dead )?\$([rw])(\d+) = (?:(?:nuw|nsw) )*(\w+)(?: (.*))?', line)
        if not defined:
            # The native scalar barrier emits exactly a 32-bit self move.
            # Recognize its tied operand, rather than any general inline asm.
            identity = re.fullmatch(r'\s*INLINEASM &"\$0 = \$0", 1 /\* sideeffect attdialect \*/, '
                r'65546 /\* regdef:GPR32 \*/, def \$w(\d+), '
                r'2147483657 /\* reguse tiedto:\$0 \*/, \$w\1\(tied-def 3\), '
                r'!\d+, implicit killed \$r\1, implicit-def \$r\1'
                r'(?:, debug-location !\d+)?', line)
            if individual and identity:
                known.add(int(identity[1]))
            continue
        lane, register, operation, operands = defined.groups()
        operands = operands or ''
        register = int(register)
        known.discard(register)
        sources = [int(n) for n in re.findall(r'\$[rw](\d+)', operands.split(', debug-location')[0])]
        scalar = lane == 'w' and (operation.endswith('_32') or operation in {'LDW32','LDH','LDB'})
        if not scalar_loads and operation.startswith('LD'):
            scalar = False
            private = re.match(r'%stack\.(\d+)(?:\.[\w.]+)?, (\d+)(?:,|\s*$)', operands)
            if private:
                scalar = operation in {'LDW32', 'LDH32', 'LDB32', 'LDH', 'LDB'} or (
                    operation == 'LDD' and int(private[2]) == 0 and
                    int(private[1]) in known_u32_cells)
        if operation in {'COPY', 'MOV_rr'} and sources:
            scalar = sources[0] in before or (individual and lane == 'w' and operation == 'COPY')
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
    return proved if individual else {slot for slot, scalar in stores.items() if scalar}


def narrow_scalar_storage(document, *, indexed_uses=False):
    """Discard unobserved or locally proven-zero upper scalar halves.

    Unknown full-width, partial-offset and address-taking slots stay intact.
    Proven u32 slots expose the same shape the existing packer handles.
    """
    head, body = document.split('body:             |', 1)
    scalar_stores = local_u32_stores(body)
    from scalar_payload_layout import low_byte_discriminator_loads
    protected_loads = low_byte_discriminator_loads(body, machine_blocks, register_effects)
    protected = {int(re.search(r'%stack\.(\d+)', line)[1])
                 for position, line in enumerate(body.splitlines())
                 if position in protected_loads}
    slots = {int(i) for i in re.findall(
        r'  - \{ id: (\d+),[^\n]*type: spill-slot,[^\n]*size: 8, alignment: 8,', head)}
    uses_by_slot = None
    if indexed_uses:
        uses_by_slot = {}
        for line in body.splitlines():
            for slot in set(map(int, re.findall(r'%stack\.(\d+)', line))):
                uses_by_slot.setdefault(slot, []).append(line)
    narrowed = []
    for slot in sorted(slots - protected):
        declaration = r'^  - \{ id: '+str(slot)+r','
        if len(re.findall(declaration, head, re.M)) != 1:
            continue
        operand = re.compile(r'%stack\.'+str(slot)+r'(?!\d)')
        uses = (uses_by_slot.get(slot, []) if uses_by_slot is not None else
                [line for line in body.splitlines() if operand.search(line)])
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


def fold_zero_frame_storage(document):
    """Forward zero from direct private cells with definite initialization."""
    head, body = document.split('body:             |', 1)
    declarations = {int(m[1]): m[0] for m in re.finditer(
        r'^  - \{ id: (\d+),[^\n]*type: (?:default|spill-slot), offset: 0, size: 8, alignment: 8,[^\n]*\n(?:[^\n]*\n)*?[^\n]*\}\n', head, re.M)}
    token = r'%stack\.(\d+)(?:\.[\w.]+)?'
    access = re.compile(r'\s*(?:STD_imm 0, '+token+
                        r', 0|(?:dead )?\$r\d+ = LDD '+token+
                        r', 0)(?:, debug-location !\d+)?(?: :: .*)?')
    eligible = set(declarations)
    for line in body.splitlines():
        refs = set(map(int, re.findall(r'%stack\.(\d+)', line)))
        if refs and not access.fullmatch(line):
            eligible -= refs
    if not eligible:
        return document, []
    bits = {slot: 1 << i for i, slot in enumerate(sorted(eligible))}
    blocks = machine_blocks(body)
    parents = {n: set() for n in blocks}
    effects = {}
    for number, block in blocks.items():
        for target in block['successors']:
            parents[target].add(number)
        effects[number] = []
        for line in block['lines']:
            match = access.fullmatch(line)
            if match:
                slot = int(match[1] or match[2])
                if slot in bits:
                    effects[number].append((match[1] is not None, bits[slot]))
    full = (1 << len(bits)) - 1
    initialized = dict.fromkeys(blocks, full)
    entry = next(iter(blocks))
    queue = deque(blocks); queued = set(queue)
    while queue:
        number = queue.popleft(); queued.remove(number)
        incoming = full if parents[number] and number != entry else 0
        for parent in parents[number]:
            incoming &= initialized[parent]
        outgoing = incoming
        for store, bit in effects[number]:
            if store:
                outgoing |= bit
        if outgoing != initialized[number]:
            initialized[number] = outgoing
            for target in set(blocks[number]['successors']) - queued:
                queue.append(target); queued.add(target)
    unknown = 0
    for number, operations in effects.items():
        current = full if parents[number] and number != entry else 0
        for parent in parents[number]:
            current &= initialized[parent]
        for store, bit in operations:
            if store:
                current |= bit
            elif not current & bit:
                unknown |= bit
    folded = [slot for slot, bit in bits.items() if not unknown & bit]
    for slot in folded:
        head = head.replace(declarations[slot], '', 1)
    lines = []
    for line in body.splitlines():
        match = access.fullmatch(line)
        if match and int(match[1] or match[2]) in folded:
            if match[1]:
                continue
            line = re.sub(r'LDD %stack\.\d+(?:\.[\w.]+)?, 0(?:, debug-location !\d+)?(?: :: .*)?',
                          'MOV_ri 0', line)
        lines.append(line)
    return head+'body:             |'+'\n'.join(lines)+'\n', folded


def split_local_word_lifetimes(document):
    """Separate word lifetimes bounded by full stores in the same block.

    The value never leaves its block: every relocated access follows the defining
    store and precedes its next complete overwrite. Other lifetimes keep their
    storage, including the last definition that may reach a successor.
    """
    head, body = document.split('body:             |', 1)
    declarations = {int(m[1]): m[0] for m in re.finditer(
        r'^  - \{ id: (\d+),[^\n]*type: (?:default|spill-slot), offset: 0, size: 8, alignment: 8,[^\n]*\n(?:[^\n]*\n)*?[^\n]*\}\n', head, re.M)}
    access = re.compile(r'\s*(?:((?:STD|STW32|STH32|STB32) (?:killed )?\$[rw]\d+|(?:STD_imm|STW_imm|STH_imm|STB_imm) -?\d+), %stack\.(\d+), ([0-7])|(?:dead )?\$[rw]\d+ = (?:LDD|LDW32|LDH32|LDB32) %stack\.(\d+), ([0-7]))(?:, debug-location !\d+)?(?: :: .*)?')
    blocks = machine_blocks(body)
    eligible = set(declarations)
    references = {}
    for n, block in blocks.items():
        for i, line in enumerate(block['lines']):
            slots = set(map(int, re.findall(r'%stack\.(\d+)', line)))
            if not slots:
                continue
            match = access.fullmatch(line)
            if not match or re.search(r'\b(?:volatile|atomic)\b', line):
                eligible -= slots
                continue
            opcode = re.search(r'\b(?:ST[DWHB](?:32|_imm)?|LD[DWHB](?:32)?)\b', line)[0]
            width = {'D':8, 'W':4, 'H':2, 'B':1}[opcode[2]]
            if int(match[3] or match[5]) + width > 8:
                eligible -= slots
                continue
            slot = int(match[2] or match[4])
            complete = bool(match[1] and match[1].startswith(('STD ', 'STD_imm ')) and match[3] == '0')
            references.setdefault(slot, {}).setdefault(n, []).append((i, complete))
    next_slot = max(map(int, re.findall(r'\bid: (\d+)', head)), default=-1) + 1
    changes = []
    for slot in sorted(eligible & references.keys()):
        additions = []
        for n, accesses in references[slot].items():
            pending = []
            for i, store in accesses:
                if store:
                    if len(pending) > 1:
                        target = next_slot
                        next_slot += 1
                        additions.append(declarations[slot].replace(f'id: {slot},', f'id: {target},', 1))
                        pattern = re.compile(r'%stack\.' + str(slot) + r'(?!\d)')
                        for index in pending:
                            blocks[n]['lines'][index] = pattern.sub(f'%stack.{target}', blocks[n]['lines'][index])
                        changes.append(dict(slot=slot, storage=target, block=n,
                                            store=pending[0], accesses=pending[1:], overwrite=i))
                    pending = [i]
                elif pending:
                    pending.append(i)
        if additions:
            head = head.replace(declarations[slot], declarations[slot] + ''.join(additions), 1)
    if not changes:
        return document, []
    body = '\n' + '\n'.join(b['label'] + '\n' + '\n'.join(b['lines']) for b in blocks.values()) + '\n'
    return head + 'body:             |' + body, changes


def split_word_lifetime_webs(document, *, live_byte_ranges=False):
    """Separate complete definitions whose contents never meet at an access.

    Each store defines only its written bytes. Reads at joins unite every
    definition supplying the bytes they observe, including untouched bytes.
    Incoming contents, address-taken objects and observable accesses stay put.
    """
    head, body = document.split('body:             |', 1)
    declarations = {int(m[1]): m[0] for m in re.finditer(
        r'^  - \{ id: (\d+),[^\n]*type: (?:default|spill-slot), offset: 0, size: 8, alignment: 8,[^\n]*\n(?:[^\n]*\n)*?[^\n]*\}\n', head, re.M)}
    byte_load = '|LDB' if live_byte_ranges else ''
    access = re.compile(r'\s*(?:((?:STD|STW32|STH32|STB32) (?:killed )?\$[rw]\d+|(?:STD_imm|STW_imm|STH_imm|STB_imm) -?\d+), %stack\.(\d+), ([0-7])|(?:dead )?\$[rw]\d+ = (?:LDD|LDW32|LDH32|LDB32' + byte_load + r') %stack\.(\d+), ([0-7]))(?:, debug-location !\d+)?(?: :: .*)?')
    blocks = machine_blocks(body)
    parents = {n: set() for n in blocks}
    for n, block in blocks.items():
        for target in block['successors']:
            parents[target].add(n)
    eligible = set(declarations)
    references = {}
    for n, block in blocks.items():
        for i, line in enumerate(block['lines']):
            slots = set(map(int, re.findall(r'%stack\.(\d+)', line)))
            if not slots:
                continue
            match = access.fullmatch(line)
            if not match or re.search(r'\b(?:volatile|atomic)\b', line):
                eligible -= slots
                continue
            opcode = re.search(r'\b(?:ST[DWHB](?:32|_imm)?|LD[DWHB](?:32)?)\b', line)[0]
            width = {'D': 8, 'W': 4, 'H': 2, 'B': 1}[opcode[2]]
            if int(match[3] or match[5]) + width > 8:
                eligible -= slots
                continue
            slot = int(match[2] or match[4])
            offset = int(match[3] or match[5])
            references.setdefault(slot, {}).setdefault(n, []).append(
                (i, match[1] is not None, offset, width))
    next_slot = max(map(int, re.findall(r'\bid: (\d+)', head)), default=-1) + 1
    changes = []
    entry = next(iter(blocks))
    roots = {entry} | {n for n in blocks if not parents[n]}
    for slot in sorted(eligible & references.keys()):
        sites = [(n, i) for n, seq in references[slot].items()
                 for i, store, _, _ in seq if store]
        if len(sites) < 2:
            continue
        definitions = {site: k + 1 for k, site in enumerate(sites)}
        # Pack eight independent reaching-definition sets into one integer.
        # Partial stores kill just their own lanes; untouched lanes keep their
        # definitions until a read actually observes them together.
        stride = len(sites) + 1
        lane_mask = (1 << stride) - 1
        incoming_bytes = sum(1 << (lane * stride) for lane in range(8))
        last = {}
        for n, seq in references[slot].items():
            killed = generated = 0
            for i, store, offset, width in seq:
                if not store:
                    continue
                mask = sum(lane_mask << (lane * stride)
                           for lane in range(offset, offset + width))
                value = sum(1 << (definitions[n, i] + lane * stride)
                            for lane in range(offset, offset + width))
                killed |= mask
                generated = (generated & ~mask) | value
            if killed:
                last[n] = killed, generated
        live_after = None
        if live_byte_ranges:
            # Reaching definitions are observed only at reads. Keep each byte
            # until its next read or complete overwrite, including backedges.
            used, written = {}, {}
            for n, seq in references[slot].items():
                reads = stores = 0
                for _, store, offset, width in seq:
                    lanes = ((1 << width) - 1) << offset
                    if store:
                        stores |= lanes
                    else:
                        reads |= lanes & ~stores
                used[n], written[n] = reads, stores
            live_before = dict.fromkeys(blocks, 0)
            pending = deque(n for n, mask in used.items() if mask)
            scheduled = set(pending)
            while pending:
                n = pending.popleft()
                scheduled.remove(n)
                after = 0
                for target in blocks[n]['successors']:
                    after |= live_before[target]
                value = used.get(n, 0) | (after & ~written.get(n, 0))
                if value != live_before[n]:
                    live_before[n] = value
                    for parent in parents[n] - scheduled:
                        pending.append(parent)
                        scheduled.add(parent)
            live_after = {}
            expanded = {}
            for n in blocks:
                lanes = 0
                for target in blocks[n]['successors']:
                    lanes |= live_before[target]
                if lanes not in expanded:
                    expanded[lanes] = sum(lane_mask << (lane * stride)
                                          for lane in range(8) if lanes & (1 << lane))
                live_after[n] = expanded[lanes]
        outgoing = dict.fromkeys(blocks, 0)
        queue = deque(roots | last.keys())
        queued = set(queue)
        while queue:
            n = queue.popleft()
            queued.remove(n)
            incoming = incoming_bytes if n in roots else 0
            for parent in parents[n]:
                incoming |= outgoing[parent]
            killed, generated = last.get(n, (0, 0))
            value = (incoming & ~killed) | generated
            if live_after is not None:
                value &= live_after[n]
            if value != outgoing[n]:
                outgoing[n] = value
                for target in blocks[n]['successors']:
                    if target not in queued:
                        queue.append(target)
                        queued.add(target)
        representatives = list(range(len(sites) + 1))
        def root(k):
            while representatives[k] != k:
                representatives[k] = representatives[representatives[k]]
                k = representatives[k]
            return k
        accesses = []
        for n, seq in references[slot].items():
            current = incoming_bytes if n in roots else 0
            for parent in parents[n]:
                current |= outgoing[parent]
            current = current or incoming_bytes
            for i, store, offset, width in seq:
                if store:
                    definition = definitions[n, i]
                    mask = sum(lane_mask << (lane * stride)
                               for lane in range(offset, offset + width))
                    value = sum(1 << (definition + lane * stride)
                                for lane in range(offset, offset + width))
                    current = (current & ~mask) | value
                    accesses.append((n, i, definition))
                    continue
                observed = 0
                for lane in range(offset, offset + width):
                    observed |= ((current >> (lane * stride)) & lane_mask) or 1
                first = (observed & -observed).bit_length() - 1
                remaining = observed & (observed - 1)
                while remaining:
                    bit = remaining & -remaining
                    remaining -= bit
                    a, b = root(first), root(bit.bit_length() - 1)
                    representatives[max(a, b)] = min(a, b)
                accesses.append((n, i, first))
        components = {root(definition) for _, _, definition in accesses}
        if len(components) < 2:
            continue
        retained = root(0) if root(0) in components else min(components)
        storage = {retained: slot}
        pattern = re.compile(r'%stack\.' + str(slot) + r'(?!\d)')
        additions = []
        for n, i, definition in accesses:
            component = root(definition)
            if component not in storage:
                storage[component] = next_slot
                next_slot += 1
                additions.append(declarations[slot].replace(f'id: {slot},', f'id: {storage[component]},', 1))
            target = storage[component]
            if target != slot:
                blocks[n]['lines'][i] = pattern.sub(f'%stack.{target}', blocks[n]['lines'][i])
        if additions:
            head = head.replace(declarations[slot], declarations[slot] + ''.join(additions), 1)
            changes.append(dict(slot=slot, storage=sorted(set(storage.values()) - {slot}), definitions=len(sites)))
    if not changes:
        return document, []
    body = '\n' + '\n'.join(b['label'] + '\n' + '\n'.join(b['lines']) for b in blocks.values()) + '\n'
    return head + 'body:             |' + body, changes


def reuse_frame_storage(document, *, full_width_bytes=False):
    """Reuse private words and bytes while preserving each initialized lifetime."""
    head, body = document.split('body:             |', 1)
    declarations = {int(m[1]): m[0] for m in re.finditer(
        r'^  - \{ id: (\d+),[^\n]*type: (?:default|spill-slot), offset: 0, size: [148], alignment: [148],[^\n]*\n(?:[^\n]*\n)*?[^\n]*\}\n',head,re.M)}
    byte_load = '|LDB' if full_width_bytes else ''
    access = re.compile(r'\s*(?:(?:(?:STD|STW32|STB32) (?:killed )?\$[rw]\d+|(?:STD_imm|STW_imm|STB_imm) -?\d+), %stack\.(\d+), ([04])|(?:dead )?\$[rw]\d+ = (?:LDD|LDW32|LDB32' + byte_load + r') %stack\.(\d+), ([04]))(?:, debug-location !\d+)?(?: :: .*)?')
    def access_width(line):
        if re.search(r'\b(?:STD|STD_imm|LDD)\b', line):return 8
        if re.search(r'\b(?:STB32|STB_imm|LDB32)\b', line) or full_width_bytes and re.search(r'\bLDB\b', line):return 1
        return 4
    eligible = set(declarations)
    observed = set()
    sizes={slot:int(re.search(r'size: (\d+)',declaration)[1]) for slot,declaration in declarations.items()}
    for line in body.splitlines():
        refs = set(map(int,re.findall(r'%stack\.(\d+)',line)))
        if not refs:continue
        match = access.fullmatch(line)
        width = access_width(line)
        offset = int(match[2] or match[4]) if match else 0
        if match and offset % width == 0 and all(sizes.get(slot, 0) >= offset + width and (width == 1) == (sizes.get(slot) == 1) for slot in refs):observed |= refs
        else:eligible -= refs
    slots = sorted(eligible & observed)
    if not slots:return document,[]
    bits={slot:1<<i for i,slot in enumerate(slots)}
    half_count=len(slots)
    cell_mask=(1<<half_count)-1
    blocks=machine_blocks(body)
    effects={};positions={};uses={};kills={};parents={n:set() for n in blocks}
    for number,b in blocks.items():
        sequence=[];positions[number]=[];read=written=0
        for index,line in enumerate(b['lines']):
            match=access.fullmatch(line)
            if not match:continue
            slot=int(match[1] or match[3]);bit=bits.get(slot,0)
            if not bit:continue
            store=match[1] is not None
            width = access_width(line)
            offset = int(match[2] or match[4])
            # A byte may share a word only when both word halves are dead:
            # partial stores also affect the checker's complete spill metadata.
            halves = (bit | (bit << half_count)) if width in (1, 8) else bit << (half_count if offset else 0)
            sequence.append((store,halves,bit))
            positions[number].append(index)
            if store:written|=halves
            else:read|=halves & ~written
        effects[number]=sequence;uses[number]=read;kills[number]=written
        for target in b['successors']:parents[target].add(number)
    before=dict.fromkeys(blocks,0);after=dict(before);queue=deque(blocks);queued=set(queue)
    while queue:
        number=queue.popleft();queued.remove(number)
        live=0
        for target in blocks[number]['successors']:live|=before[target]
        after[number]=live;incoming=uses[number]|(live & ~kills[number])
        if incoming!=before[number]:
            before[number]=incoming
            for parent in parents[number]-queued:queue.append(parent);queued.add(parent)
    neighbors=[0]*len(slots)
    def connect(bit,others):
        others &= ~bit;neighbors[bit.bit_length()-1]|=others
        while others:
            other=others & -others;others-=other
            neighbors[other.bit_length()-1]|=bit
    dead_stores=[]
    for number,sequence in effects.items():
        live=after[number]
        for operation,(store,halves,bit) in reversed(list(enumerate(sequence))):
            # Only accesses to overlapping halves can clobber an observed value.
            overlapping = 0
            if halves & cell_mask:overlapping |= live & cell_mask
            if halves >> half_count:overlapping |= live >> half_count
            index=positions[number][operation]
            observable=re.search(r'::.*\b(?:volatile|atomic)\b',blocks[number]['lines'][index])
            if store and not halves & live and not observable:
                # A private store with no observed written half contributes
                # neither a value nor an interference edge.
                dead_stores.append(dict(slot=slots[bit.bit_length()-1],
                                        removed_store=dict(block=number,index=index)))
                blocks[number]['lines'][index]=''
            else:
                connect(bit,overlapping)
            live=(live & ~halves) if store else (live|halves)
    # Each observed half needs its own reaching definition on every path.
    full_mask=(1<<(2*half_count))-1
    initialized=dict.fromkeys(blocks,full_mask)
    queue=deque(blocks);queued=set(queue)
    entry=next(iter(blocks))
    while queue:
        number=queue.popleft();queued.remove(number)
        incoming=full_mask if parents[number] and number!=entry else 0
        for parent in parents[number]:incoming &= initialized[parent]
        outgoing=incoming|kills[number]
        if outgoing!=initialized[number]:
            initialized[number]=outgoing
            for target in set(blocks[number]['successors'])-queued:queue.append(target);queued.add(target)
    unknown=0
    for number,sequence in effects.items():
        current=full_mask if parents[number] and number!=entry else 0
        for parent in parents[number]:current &= initialized[parent]
        for store,halves,bit in sequence:
            if store:current|=halves
            elif halves & ~current:unknown|=bit
    while unknown:
        bit=unknown & -unknown;unknown-=bit;connect(bit,cell_mask)
    word_indices=[i for i,slot in enumerate(slots) if sizes[slot]!=1]
    word_mask=sum(1<<i for i in word_indices)
    colors={}
    for i in sorted(word_indices,key=lambda i:(-(neighbors[i]&word_mask).bit_count(),i)):
        unavailable={colors[j] for j in colors if neighbors[i] & (1<<j)}
        color=0
        while color in unavailable:color+=1
        colors[i]=color
    # Saturation ordering can avoid extra words introduced by degree ordering.
    # Keep the smaller coloring; neither order changes the interference graph.
    saturated={}
    remaining=set(word_indices)
    while remaining:
        def priority(i):
            used={saturated[j] for j in saturated if neighbors[i] & (1<<j)}
            return len(used),(neighbors[i]&word_mask).bit_count(),-i
        i=max(remaining,key=priority);remaining.remove(i)
        unavailable={saturated[j] for j in saturated if neighbors[i] & (1<<j)}
        color=0
        while color in unavailable:color+=1
        saturated[i]=color
    if len(set(saturated.values()))<len(set(colors.values())):colors=saturated
    representatives={};mapping={};offsets={}
    for i in sorted(range(len(slots)), key=lambda i:-sizes[slots[i]]):
        if sizes[slots[i]]==1:continue
        slot=slots[i];mapping[slot]=representatives.setdefault(colors[i],slot)
    occupied={color:[(i,None) for i in word_indices if colors[i]==color] for color in representatives}
    extents={color:sizes[target] for color,target in representatives.items()}
    for i in sorted((i for i,slot in enumerate(slots) if sizes[slot]==1),key=lambda i:(-neighbors[i].bit_count(),i)):
        choice=None
        for color in sorted(occupied):
            for offset in range(extents[color]):
                if all(not neighbors[i] & (1<<j) or other is not None and other!=offset for j,other in occupied[color]):
                    choice=color,offset;break
            if choice is not None:break
        if choice is None:
            color=max(occupied,default=-1)+1;choice=color,0
            occupied[color]=[];extents[color]=8;representatives[color]=slots[i]
        color,offset=choice;occupied[color].append((i,offset))
        mapping[slots[i]]=representatives[color];offsets[slots[i]]=offset
    for color,target in representatives.items():
        if sizes[target]!=1:continue
        extent=max(offset for _,offset in occupied[color])+1
        if extent>1:
            head=head.replace(declarations[target],declarations[target].replace('size: 1,',f'size: {extent},'),1)
    changed=[dict(slot=slot,storage=target,**({'offset':offsets[slot]} if offsets.get(slot) else {})) for slot,target in mapping.items() if slot!=target or offsets.get(slot)]
    for change in changed:head=head.replace(declarations[change['slot']],'',1)
    if dead_stores:
        body='\n'+'\n'.join(b['label']+'\n'+'\n'.join(b['lines']) for b in blocks.values())+'\n'
    def relocate_access(match):
        slot,offset,tail=int(match[1]),int(match[2]),match[3]
        displacement=offsets.get(slot,0)
        # Discard stale frame-relative memory annotations when the access moves
        # within a cell. The instruction and its debug location remain intact.
        if displacement:tail=tail.split(' :: ')[0]
        return '%stack.'+str(slot)+', '+str(offset+displacement)+tail
    body=re.sub(r'%stack\.(\d+), ([04])([^\n]*)',relocate_access,body)
    body=re.sub(r'%stack\.(\d+)',lambda m:'%stack.'+str(mapping.get(int(m[1]),int(m[1]))),body)
    referenced=set(map(int,re.findall(r'%stack\.(\d+)',body)))
    for slot,declaration in declarations.items():
        if slot not in referenced:head=head.replace(declaration,'',1)
    return head+'body:             |'+body,changed+dead_stores


def pack_byte_frame_storage(document):
    """Place a private byte in the unused upper half of a u32 spill cell."""
    head, body = document.split('body:             |', 1)
    declaration = r'^  - \{ id: (\d+),[^\n]*type: %s, offset: 0, size: %s, alignment: %s,[^\n]*\n(?:[^\n]*\n)*?[^\n]*\}\n'
    byteslots=list(re.finditer(declaration % ('default','1','1'),head,re.M))
    halves=list(re.finditer(declaration % ('spill-slot','4','8'),head,re.M))
    def refs(slot):
        return [l for l in body.splitlines() if re.search(r'%stack\.'+slot+r'(?!\d)',l)]
    blocks = machine_blocks(body)
    def overlaps(target, source):
        # Partial writes and helper outputs clear the checker's scalar spill
        # history for the whole word. Share padding only while its spill is dead.
        incoming = {n: False for n in blocks}
        target_ref = re.compile(r'%stack\.'+target+r'(?!\d)')
        source_ref = re.compile(r'%stack\.'+source+r'(?!\d)')
        while True:
            changed = False
            for n, block in reversed(list(blocks.items())):
                live = any(incoming[k] for k in block['successors'])
                for line in reversed(block['lines']):
                    if live and (source_ref.search(line) or
                                 re.search(r'\b(?:JAL|CALL)\b', line)):
                        return True
                    if target_ref.search(line):
                        live = not line.lstrip().startswith('STW32 ')
                if live != incoming[n]:
                    incoming[n] = live
                    changed = True
            if not changed:
                return False
    for low in halves:
        target=low[1]
        if not all(re.fullmatch(r'\s*(?:STW32 (?:killed )?\$w\d+, |(?:dead )?\$w\d+ = LDW32 )%stack\.'+target+r', 0(?:, debug-location !\d+)?',l) for l in refs(target)):continue
        for byte in byteslots:
            source=byte[1];uses=refs(source)
            if any(re.search(r'\b(?:volatile|atomic)\b',l) for l in uses):continue
            address=r'(\s*(?:dead )?\$r\d+ = )MOV_rr %stack\.'+source+r'((?:, debug-location !\d+)?(?: :: [^\n]*)?)'
            access=r'(\s*(?:STB_imm -?\d+, |(?:dead )?\$w\d+ = LDB32 ))%stack\.'+source+r', 0((?:, implicit-def \$r\d+)?(?:, debug-location !\d+)?(?: :: [^\n]*)?)'
            address += '$'; access += '$'
            if not uses or not all(re.fullmatch(address,l) or re.fullmatch(access,l) for l in uses):continue
            if overlaps(target, source):continue
            head=head.replace(byte[0],'',1).replace(low[0],low[0].replace('size: 4,','size: 8,'),1)
            body=re.sub(address,r'\g<1>FI_ri %stack.'+target+r', 4\g<2>',body,flags=re.M)
            body=re.sub(access,r'\g<1>%stack.'+target+r', 4\g<2>',body,flags=re.M)
            return head+'body:             |'+body,[dict(byte=int(source),storage=int(target),offset=4)]
    return document,[]


def narrow_byte_frame_lifetimes(document, *, full_width=False,
                                preserve_discriminators=False):
    """Give independently initialized byte-valued low-word lifetimes a byte cell.

    Other lifetimes retain their original storage. Every affected read is
    reached only by selected stores. full_width also admits complete scalar
    words proved to contain a byte, with zero-extending full-register reloads.
    Discriminator preservation keeps each complete reaching store component
    when a reload selects a pointer or stack representation.
    """
    head, body = document.split('body:             |', 1)
    declarations = {int(m[1]): m[0] for m in re.finditer(
        r'^  - \{ id: (\d+),[^\n]*type: spill-slot, offset: 0, size: [48], alignment: [48],[^\n]*\n(?:[^\n]*\n)*?[^\n]*\}\n', head, re.M)}
    access = re.compile(r'\s*(?:(STD|STW32) (?:killed )?\$[rw](\d+), %stack\.(\d+), 0|(?:dead )?\$[rw]\d+ = (LDD|LDW32) %stack\.(\d+), 0)(?:, debug-location !\d+)?(?: :: .*)?')
    blocks = machine_blocks(body)
    parents = {n: set() for n in blocks}
    refs, candidates = {}, {}
    eligible = set(declarations)
    for n, block in blocks.items():
        for target in block['successors']:
            parents[target].add(n)
        known = set()
        for i, line in enumerate(block['lines']):
            slots = set(map(int, re.findall(r'%stack\.(\d+)', line)))
            match = access.fullmatch(line)
            if slots:
                if not match or re.search(r'\b(?:volatile|atomic)\b', line):
                    eligible -= slots
                else:
                    slot = int(match[3] or match[5])
                    refs.setdefault(slot, []).append((n, i, match))
                    if (match[1] == 'STW32' or full_width and match[1] == 'STD') and int(match[2]) in known:
                        candidates.setdefault(slot, set()).add((n, i))
            # Facts are local scalar bounds; incoming registers and unknown
            # definitions never establish a byte value.
            before = set(known)
            known -= register_effects(line)[1]
            if re.search(r'\b(?:CALL|JAL)\w*\b', line):
                known -= set(range(6))
            defined = re.fullmatch(r'\s*(?:dead )?\$([rw])(\d+) = (\w+) (.*)', line)
            if not defined:
                continue
            lane, reg, op, args = defined.groups()
            args = args.split(', debug-location')[0].split(' :: ')[0]
            sources = list(map(int, re.findall(r'\$[rw](\d+)', args)))
            immediate = re.fullmatch(r'(-?\d+)', args)
            mask = re.fullmatch(r'(?:killed )?\$[rw]\d+, (-?\d+)', args)
            byte = op in {'MOV_ri', 'MOV_ri_32', 'LD_imm64'} and immediate is not None and 0 <= int(immediate[1]) <= 255
            if full_width and op in {'LDB', 'LDB32'}:
                byte = True
            if op in {'COPY', 'MOV_rr'} and sources:
                byte = sources[0] in before
            elif op in {'AND_ri', 'AND_ri_32'} and mask:
                byte = 0 <= int(mask[1]) <= 255 or bool(sources) and sources[0] in before
            elif op in {'AND_rr', 'AND_rr_32', 'OR_rr', 'OR_rr_32', 'XOR_rr', 'XOR_rr_32'} and len(sources) >= 2:
                byte = (any(r in before for r in sources[:2]) if op.startswith('AND') else all(r in before for r in sources[:2]))
                byte |= op.startswith('XOR') and sources[0] == sources[1]
            if byte and 'undef ' not in args:
                known.add(int(reg))
    discriminator_sites = set()
    if preserve_discriminators and eligible & candidates.keys():
        from scalar_payload_layout import low_byte_discriminator_loads
        positions = low_byte_discriminator_loads(
            body, machine_blocks, register_effects, include_byte_loads=True)
        current, index = None, 0
        for position, line in enumerate(body.splitlines()):
            label = re.match(r'  bb\.(\d+)[^:]*:', line)
            if label:
                current, index = int(label[1]), 0
            elif current is not None:
                if position in positions:
                    discriminator_sites.add((current, index))
                index += 1
    replacements, changes = {}, []
    next_slot = max(map(int, re.findall(r'\bid: (\d+)', head)), default=-1) + 1
    entry = next(iter(blocks))
    for slot in sorted(eligible & candidates.keys()):
        uses = refs[slot]
        if not any(m[4] == 'LDW32' or full_width and m[4] == 'LDD' for _, _, m in uses):
            continue
        stores = {(n, i): 1 << (j + 1) for j, (n, i, m) in enumerate(uses) if m[1]}
        selected = sum(stores[site] for site in candidates[slot])
        last = {}
        for n, i, m in uses:
            if m[1]:
                last[n] = stores[n, i]
        outgoing = dict.fromkeys(blocks, 0)
        outgoing.update(last)
        queue, queued = deque(blocks), set(blocks)
        while queue:
            n = queue.popleft(); queued.remove(n)
            value = last.get(n)
            if value is None:
                value = 1 if n == entry or not parents[n] else 0
                for parent in parents[n]:
                    value |= outgoing[parent]
            if value != outgoing[n]:
                outgoing[n] = value
                for target in set(blocks[n]['successors']) - queued:
                    queue.append(target); queued.add(target)
        reads, current = [], {}
        for n, i, m in uses:
            if n not in current:
                value = 1 if n == entry or not parents[n] else 0
                for parent in parents[n]:
                    value |= outgoing[parent]
                current[n] = value
            if m[1]:
                current[n] = stores[n, i]
            else:
                reads.append((n, i, m[4], current[n]))
        # Removing a store from a join can make its other incoming stores
        # unsuitable too. Resolve the entire connected set before rewriting.
        while True:
            retained = selected
            for n, i, opcode, reaching in reads:
                if ((n, i) in discriminator_sites or
                        (opcode != 'LDW32' and not (full_width and opcode == 'LDD')) or
                        reaching & ~selected):
                    retained &= ~reaching
            if retained == selected:
                break
            selected = retained
        observed = 0
        for _, _, _, reaching in reads:
            observed |= reaching
        selected &= observed
        if not selected:
            continue
        target = next_slot; next_slot += 1
        declaration = declarations[slot]
        declaration = re.sub(r'id: \d+', f'id: {target}', declaration, count=1)
        declaration = re.sub(r'size: [48], alignment: [48]', 'size: 1, alignment: 1', declaration, count=1)
        head = head.replace(declarations[slot], declarations[slot] + declaration, 1)
        sites, reloads = [], []
        selected_reads = {(n, i) for n, i, _, reaching in reads if reaching & selected}
        for n, i, m in uses:
            is_store = m[1] is not None
            if is_store:
                applies = bool(stores[n, i] & selected)
            else:
                applies = (n, i) in selected_reads
            if not applies:
                continue
            line = blocks[n]['lines'][i].split(' :: ')[0]
            line = re.sub(r'%stack\.' + str(slot) + r'(?!\d)', f'%stack.{target}', line)
            if is_store:
                line = re.sub(r'\b(?:STD|STW32) ((?:killed )?)\$[rw](\d+)', r'STB32 \g<1>$w\g<2>', line)
                sites.append(dict(block=n, index=i))
            else:
                line = line.replace('LDW32', 'LDB32')
                if full_width:
                    line = line.replace('LDD', 'LDB')
                reloads.append(dict(block=n, index=i))
            replacements[n, i] = line
        changes.append(dict(slot=slot, byte_storage=target, stores=sites, reloads=reloads))
    if not changes:
        return document, []
    body = '\n'.join(block['label'] + '\n' + '\n'.join(replacements.get((n, i), line) for i, line in enumerate(block['lines'])) for n, block in blocks.items())
    return head + 'body:             |\n' + body + '\n', changes


def automatic(path, normalizations=None, *, comparison_spills=False,
              preserve_access_widths=False, live_byte_ranges=False, byte_roots=False,
              word_roots=False, separate_discriminator_slots=False, shared_fields=None):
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
        if comparison_spills:
            document, comparisons = rematerialize_comparison_spills(document)
            if normalizations is not None and comparisons:
                normalizations.append(dict(document=index, comparison_spills=comparisons))
            document, lifetimes = rematerialize_frame_values(document, lifetimes=True, byte_roots=byte_roots, word_roots=word_roots)
            if normalizations is not None and lifetimes:
                normalizations.append(dict(document=index, frame_lifetimes=lifetimes))
            document, addresses = rematerialize_frame_values(document, lifetimes=True, global_addresses=True, byte_roots=byte_roots, word_roots=word_roots)
            if normalizations is not None and addresses:
                normalizations.append(dict(document=index, frame_addresses=addresses))
            if lifetimes or addresses:
                document, dead_pure = remove_dead_pure_definitions(document)
                if normalizations is not None and dead_pure:
                    normalizations.append(dict(document=index, dead_pure_definitions=dead_pure))
                document, narrowed = narrow_scalar_storage(document)
                if normalizations is not None and narrowed:
                    normalizations.append(dict(document=index, reconstructed_scalar_slots=narrowed))
        if comparison_spills:
            document, byte_lifetimes = narrow_byte_frame_lifetimes(
                document, preserve_discriminators=separate_discriminator_slots)
            if normalizations is not None and byte_lifetimes:
                normalizations.append(dict(document=index, byte_frame_lifetimes=byte_lifetimes))
        head = document.split('body:             |', 1)[0]
        slots = {int(i): (int(n), int(a)) for i, n, a in re.findall(
            r'  - \{ id: (\d+),[^\n]*type: spill-slot,[^\n]*size: (\d+), alignment: (\d+),', head)}
        eligible = sorted(slot for slot, shape in slots.items() if shape == (4, 8))
        for low, high in zip(eligible[-2::-2], eligible[::-2]):
            document, changes = lower_text(document, low, high, require_final=False,
                                          reuse_dead_source=True, save_live_scratch=True)
            records.append(dict(document=index, low=low, high=high, changes=changes))
        if comparison_spills:
            # Packing has now exposed complete-word definitions for the proved
            # half lifetimes. Allocate those words with the other private cells
            # before PEI assigns concrete stack offsets.
            document, local_lifetimes = split_local_word_lifetimes(document)
            if normalizations is not None and local_lifetimes:
                normalizations.append(dict(document=index, local_word_lifetimes=local_lifetimes))
            document, webs = split_word_lifetime_webs(document, live_byte_ranges=live_byte_ranges)
            if normalizations is not None and webs:
                normalizations.append(dict(document=index, word_lifetime_webs=webs))
            document, reused = reuse_frame_storage(document)
            if normalizations is not None and reused:
                normalizations.append(dict(document=index, reused_frame_cells=reused))


        from frame_webs import pack_frame_webs
        document, web_layout = pack_frame_webs(
            document, preserve_access_widths=preserve_access_widths,
            live_byte_ranges=live_byte_ranges,
            separate_discriminator_slots=separate_discriminator_slots, shared_fields=shared_fields)
        if normalizations is not None and web_layout:
            normalizations.append(dict(document=index, frame_value_webs=web_layout))
        documents[index] = document
    return '\n---\n'.join(documents), records


def rematerialize_frame_constants(document, *, narrow_cells=False):
    """Recompute immutable reaching values and remove unused private stores."""
    head, body = document.split('body:             |', 1)
    blocks = machine_blocks(body)
    declared = set(map(int, re.findall(
        r'^  - \{ id: (\d+),[^\n]*type: (?:default|spill-slot), offset: 0, size: 8, alignment: 8,', head, re.M)))
    load = re.compile(r'\s*(?:dead )?\$r(\d+) = LDD %stack\.(\d+), 0(?:, debug-location !\d+)?(?: :: .*)?')
    store = re.compile(r'\s*STD (?:killed )?\$r(\d+), %stack\.(\d+), 0(?:, debug-location !\d+)?(?: :: .*)?')
    immediate = re.compile(r'\s*STD_imm (-?\d+), %stack\.(\d+), 0(?:, debug-location !\d+)?(?: :: .*)?')
    sizes = {}
    if narrow_cells:
        sizes = {int(m[1]): int(m[2]) for m in re.finditer(
            r'^  - \{ id: (\d+),[^\n]*type: (?:default|spill-slot), offset: 0, size: ([148]), alignment: [148],', head, re.M)}
        declared = set(sizes)
        load = re.compile(r'\s*(?:dead )?\$[rw](\d+) = (?:LDD|LDW32|LDB32|LDB) %stack\.(\d+), 0(?:, implicit-def \$r\1)?(?:, debug-location !\d+)?(?: :: .*)?')
        store = re.compile(r'\s*(?:STD|STW32|STB32) (?:killed )?\$[rw](\d+), %stack\.(\d+), 0(?:, debug-location !\d+)?(?: :: .*)?')
        immediate = re.compile(r'\s*(?:STD_imm|STW_imm|STB_imm) (-?\d+), %stack\.(\d+), 0(?:, debug-location !\d+)?(?: :: .*)?')
    def access_width(text):
        if not (load.fullmatch(text) or store.fullmatch(text) or immediate.fullmatch(text)):
            return None
        opcode = re.search(r'\b(LDD|LDW32|LDB32|LDB|STD_imm|STW_imm|STB_imm|STD|STW32|STB32)\b', text)[1]
        return 8 if opcode in {'LDD', 'STD', 'STD_imm'} else 4 if opcode in {'LDW32', 'STW32', 'STW_imm'} else 1

    def complete_access(slot, text):
        width = access_width(text)
        return width is not None and (not narrow_cells or sizes[slot] == width)

    def stored_expression(slot, expression):
        if not narrow_cells or sizes[slot] == 8 or expression is None:
            return expression
        _, value, offsets = expression
        if not re.fullmatch(r'-?\d+', value):
            return None
        value = (int(value) + sum(offsets)) & ((1 << (sizes[slot] * 8)) - 1)
        return ('MOV_ri' if value < (1 << 31) else 'LD_imm64'), str(value), ()

    refs = {}
    for n, block in blocks.items():
        for i, line in enumerate(block['lines']):
            for slot in map(int, re.findall(r'%stack\.(\d+)', line)):
                refs.setdefault(slot, []).append((n, i, line))
    if narrow_cells:
        # A physical spill cell can contain padding that no operation observes.
        # Recover the value at its uniform access width, retaining every cell
        # with a wider, shifted, escaping or otherwise unrecognized reference.
        for slot in declared & refs.keys():
            widths = {access_width(text) for _, _, text in refs[slot]}
            if None not in widths and len(widths) == 1:
                width = next(iter(widths))
                if width <= sizes[slot]:
                    sizes[slot] = width
    eligible = {s for s in declared & refs.keys() if all(
        not re.search(r'\b(?:volatile|atomic|undef)\b', text) and
        complete_access(s, text)
        for _, _, text in refs[s])}
    if not eligible:
        return document, []
    parents = {n: set() for n in blocks}
    events = {n: [] for n in blocks}
    for n, block in blocks.items():
        for target in block['successors']:
            parents[target].add(n)
    memo = {}

    def definition(key):
        n, end, reg = key
        for i in range(end - 1, -1, -1):
            text = blocks[n]['lines'][i]
            if narrow_cells and reg <= 5 and re.search(r'\b(?:CALL|JAL)\w*\b', text):
                return None, (), None
            if reg not in register_effects(text)[1]:
                continue
            constant = re.fullmatch(r'\s*\$r\d+ = (LD_imm64|MOV_ri) (@[A-Za-z_.$][A-Za-z_.$0-9]*|-?\d+)(?:, debug-location !\d+)?', text)
            constant32 = re.fullmatch(r'\s*\$w(\d+) = MOV_ri_32 (-?\d+)(?:, implicit-def \$r\1)?(?:, debug-location !\d+)?', text)
            copy = re.fullmatch(r'\s*\$r\d+ = (?:COPY|MOV_rr) (?:killed )?\$r(\d+)(?:, debug-location !\d+)?', text)
            add = re.fullmatch(r'\s*\$r\d+ = ADD_ri (?:killed )?\$r(\d+), (-?\d+)(?:, debug-location !\d+)?', text)
            if constant:
                return (constant[1], constant[2], ()), (), None
            if constant32:
                value = int(constant32[2]) & 0xffffffff
                return ('MOV_ri' if value < (1 << 31) else 'LD_imm64', str(value), ()), (), None
            if copy or add:
                match = copy or add
                return None, ((n, i, int(match[1])),), int(add[2]) if add else None
            return None, (), None
        dependencies = tuple((parent, len(blocks[parent]['lines']), reg)
                             for parent in parents[n]) if n != next(iter(blocks)) else ()
        return None, dependencies, None

    def trace(n, end, reg):
        # Walk reaching definitions explicitly: large CFGs exceed Python's
        # call-stack depth. A cyclic dependency remains unknown, as before.
        root = n, end, reg
        pending = [(root, None, None, None)]
        active = set()
        while pending:
            key, dependencies, values, addition = pending[-1]
            if dependencies is None:
                if key in memo:
                    pending.pop()
                    continue
                value, dependencies, addition = definition(key)
                if not dependencies:
                    memo[key] = value
                    pending.pop()
                    continue
                active.add(key)
                values = []
                pending[-1] = key, dependencies, values, addition
            if len(values) < len(dependencies):
                child = dependencies[len(values)]
                if child in active:
                    values.append(None)
                elif child in memo:
                    values.append(memo[child])
                else:
                    pending.append((child, None, None, None))
                continue
            value = values[0] if values[0] is not None and all(v == values[0] for v in values) else None
            if value is not None and addition is not None:
                value = value[0], value[1], value[2] + (addition,)
            memo[key] = value
            active.remove(key)
            pending.pop()
        return memo[root]

    for n, block in blocks.items():
        for i, text in enumerate(block['lines']):
            ld, st, imm = load.fullmatch(text), store.fullmatch(text), immediate.fullmatch(text)
            if ld and int(ld[2]) in eligible:
                events[n].append((i, int(ld[2]), False, None))
            elif st and int(st[2]) in eligible:
                events[n].append((i, int(st[2]), True, stored_expression(int(st[2]), trace(n, i, int(st[1])))))
            elif imm and int(imm[2]) in eligible:
                value = int(imm[1])
                expression = ('MOV_ri', str(value), ()) if -(1 << 31) <= value < (1 << 31) else None
                events[n].append((i, int(imm[2]), True, stored_expression(int(imm[2]), expression)))
    entry = next(iter(blocks))
    outgoing = {n: {} for n in blocks}
    incoming = {n: {} for n in blocks}
    queue, queued = deque(blocks), set(blocks)
    while queue:
        n = queue.popleft(); queued.remove(n)
        predecessors = list(parents[n])
        state = dict(outgoing[predecessors[0]]) if predecessors and n != entry else {}
        for parent in predecessors[1:]:
            state = {s: e for s, e in state.items() if outgoing[parent].get(s) == e}
        incoming[n] = dict(state)
        for _, slot, writing, expression in events[n]:
            if writing:
                state.pop(slot, None)
                if expression is not None:
                    state[slot] = expression
        if state != outgoing[n]:
            outgoing[n] = state
            for target in blocks[n]['successors']:
                if target not in queued:
                    queue.append(target); queued.add(target)
    replacements, changes = {}, []
    remaining = {n: [] for n in blocks}
    for n in blocks:
        state = dict(incoming[n])
        for i, slot, writing, expression in events[n]:
            if writing:
                state.pop(slot, None)
                if expression is not None:
                    state[slot] = expression
            elif slot in state:
                opcode, value, offsets = state[slot]
                text = blocks[n]['lines'][i]
                reg = load.fullmatch(text)[1]
                debug = re.search(r', debug-location !\d+', text)
                suffix = debug[0] if debug else ''
                implicit = re.search(r', implicit-def \$r\d+', text)
                definition = implicit[0] if implicit else ''
                if narrow_cells and sizes[slot] < 8 and re.search(r'= (?:LDW32|LDB32) ', text):
                    word = int(value)
                    if word >= (1 << 31):
                        word -= 1 << 32
                    lines = [f'    $w{reg} = MOV_ri_32 {word}{definition}{suffix}']
                else:
                    lines = [f'    $r{reg} = {opcode} {value}{definition}{suffix}']
                lines.extend(f'    $r{reg} = ADD_ri $r{reg}, {offset}{suffix}' for offset in offsets)
                replacements[n, i] = '\n'.join(lines)
                changes.append(dict(slot=slot, block=n, instruction=i, opcode=opcode, value=value, offsets=offsets))
                continue
            remaining[n].append((i, slot, writing))
    bits = {s: 1 << i for i, s in enumerate(sorted(eligible))}
    uses, kills = {}, {}
    for n in blocks:
        read = written = 0
        for _, slot, writing in remaining[n]:
            if writing:
                written |= bits[slot]
            else:
                read |= bits[slot] & ~written
        uses[n], kills[n] = read, written
    before, after = dict.fromkeys(blocks, 0), dict.fromkeys(blocks, 0)
    queue, queued = deque(blocks), set(blocks)
    while queue:
        n = queue.popleft(); queued.remove(n)
        after[n] = 0
        for target in blocks[n]['successors']:
            after[n] |= before[target]
        value = uses[n] | (after[n] & ~kills[n])
        if value != before[n]:
            before[n] = value
            for parent in parents[n] - queued:
                queue.append(parent); queued.add(parent)
    removed = 0
    for n in blocks:
        live = after[n]
        for i, slot, writing in reversed(remaining[n]):
            if writing:
                if not live & bits[slot]:
                    replacements[n, i] = ''; removed += 1
                    changes.append(dict(kind='dead_store', slot=slot, block=n, instruction=i))
                live &= ~bits[slot]
            else:
                live |= bits[slot]
    if not changes:
        return document, []
    for (n, i), text in replacements.items():
        blocks[n]['lines'][i] = text
    body = '\n'.join(block['label'] + '\n' + '\n'.join(block['lines']) for block in blocks.values())
    for slot in eligible:
        if not re.search(r'%stack\.' + str(slot) + r'(?!\d)', body):
            head = re.sub(r'^  - \{ id: ' + str(slot) + r',.*?\}\n', '', head, flags=re.M | re.S)
    return head + 'body:             |\n' + body + '\n', changes


def rematerialize_fixed_frame_values(document):
    """Rebuild identical immutable definitions of a private spill at its uses."""
    head, body = document.split('body:             |', 1)
    blocks = machine_blocks(body)
    eligible = set(map(int, re.findall(
        r"^  - \{ id: (\d+),[^\n]*type: (?:default|spill-slot), offset: 0, size: 8, alignment: 8,", head, re.M)))
    refs = {}
    for number, block in blocks.items():
        for index, line in enumerate(block['lines']):
            for slot in map(int, re.findall(r'%stack\.(\d+)', line)):
                refs.setdefault(slot, []).append((number, index, line))
    load = re.compile(r'\s*(?:dead )?\$r(\d+) = LDD %stack\.(\d+), 0(?:, debug-location !\d+)?(?: :: .*)?')
    store = re.compile(r'\s*STD (?:killed )?\$r(\d+), %stack\.(\d+), 0(?:, debug-location !\d+)?(?: :: .*)?')
    replacements, removed, changes = {}, set(), []
    for slot, accesses in refs.items():
        if slot not in eligible or any("volatile" in l for _, _, l in accesses):
            continue
        stores = [(n, i, l) for n, i, l in accesses if store.fullmatch(l)]
        loads = [(n, i, l) for n, i, l in accesses if load.fullmatch(l)]
        if not stores or not loads or len(stores) + len(loads) != len(accesses):
            continue
        expressions = []
        for number, index, text in stores:
            reg = int(store.fullmatch(text)[1])
            additions = []
            expression = None
            for line in reversed(blocks[number]['lines'][:index]):
                if line.strip().startswith(('liveins:', 'successors:', 'DBG_')):
                    continue
                if reg not in register_effects(line)[1]:
                    continue
                add = re.fullmatch(r'\s*\$r(\d+) = ADD_ri (?:killed )?\$r(\d+), (-?\d+)(?:, debug-location !\d+)?', line)
                copy = re.fullmatch(r'\s*\$r(\d+) = (?:COPY|MOV_rr) (?:killed )?\$r(\d+)(?:, debug-location !\d+)?', line)
                constant = re.fullmatch(r'\s*\$r\d+ = (LD_imm64|MOV_ri) (@[A-Za-z_.$][A-Za-z_.$0-9]*|-?\d+)(?:, debug-location !\d+)?', line)
                if add:
                    additions.append(int(add[3])); reg = int(add[2])
                elif copy:
                    reg = int(copy[2])
                else:
                    if constant:
                        expression = constant[1], constant[2], list(reversed(additions))
                    break
            expressions.append(expression)
        expression = expressions[0]
        if expression is None or any(other != expression for other in expressions):
            continue
        # A load is eligible only if every entry path has executed the store.
        pending, seen, valid = [next(iter(blocks))], set(), True
        reloads = {(n, i) for n, i, _ in loads}
        definitions = {(n, i) for n, i, _ in stores}
        while pending and valid:
            n = pending.pop()
            if n in seen:
                continue
            seen.add(n)
            for i, line in enumerate(blocks[n]['lines']):
                if (n, i) in reloads:
                    valid = False; break
                if (n, i) in definitions:
                    break
            else:
                pending.extend(blocks[n]['successors'])
        if not valid:
            continue
        opcode, value, offsets = expression
        for n, i, line in loads:
            reg = load.fullmatch(line)[1]
            lines = [f'    $r{reg} = {opcode} {value}']
            lines.extend(f'    $r{reg} = ADD_ri $r{reg}, {offset}' for offset in offsets)
            replacements[n, i] = '\n'.join(lines)
        removed.update(definitions)
        changes.append(dict(slot=slot, opcode=opcode, value=value, offsets=offsets, loads=len(loads), stores=len(stores)))
    for n, block in blocks.items():
        for i, line in enumerate(block['lines']):
            if (n, i) in removed:
                block['lines'][i] = ''
            elif (n, i) in replacements:
                block['lines'][i] = replacements[n, i]
    for change in changes:
        head = re.sub(r'^  - \{ id: ' + str(change['slot']) + r',.*?\}\n', '', head, flags=re.M | re.S)
    body = '\n'.join(block['label'] + '\n' + '\n'.join(block['lines']) for block in blocks.values())
    return head + 'body:             |\n' + body + '\n', changes


def rematerialize_comparison_spills(document):
    """Rebuild signed predicates from their unchanged scalar operand snapshots."""
    head, body = document.split('body:             |', 1)
    blocks = machine_blocks(body)
    parents = {n: set() for n in blocks}
    refs = {}
    for n, block in blocks.items():
        for target in block['successors']:
            parents[target].add(n)
        for i, line in enumerate(block['lines']):
            for slot in map(int, re.findall(r'%stack\.(\d+)', line)):
                refs.setdefault(slot, []).append((n, i, line))
    load = re.compile(r'\s*\$w(\d+) = LDW32 %stack\.(\d+), 0(?:, debug-location !\d+)?(?: :: .*)?')
    store = re.compile(r'\s*STW32 (?:killed )?\$w(\d+), %stack\.(\d+), 0(?:, debug-location !\d+)?(?: :: .*)?')

    slot_stores = {}
    for slot, uses in refs.items():
        for n, i, line in uses:
            if line.lstrip().startswith('ST'):
                slot_stores.setdefault(slot, {}).setdefault(n, []).append(i)

    @cache
    def reaching(n, end, kind, value):
        queue, seen, definitions = [(n, end)], set(), set()
        while queue:
            block, stop = queue.pop()
            if (block, stop) in seen:
                continue
            seen.add((block, stop))
            if kind == 'slot':
                writes = slot_stores.get(value, {}).get(block, ())
                indices = (i for i in reversed(writes) if i < stop)
            else:
                indices = range(stop - 1, -1, -1)
            for i in indices:
                text = blocks[block]['lines'][i]
                if kind == 'reg':
                    writes = value in register_effects(text)[1]
                    # Calls may carry a register mask instead of explicit defs.
                    writes |= value <= 5 and bool(re.search(r'\b(?:CALL|JAL)\w*\b', text))
                else:
                    writes = True
                if writes:
                    definitions.add((block, i))
                    break
            else:
                if not parents[block]:
                    definitions.add((block, -1))
                queue.extend((p, len(blocks[p]['lines'])) for p in parents[block])
        # Only register reconstruction extends live-ins along visited paths.
        # Slot callers need definitions alone; retain no per-query CFG copy.
        return frozenset(definitions), frozenset(seen) if kind == 'reg' else frozenset()

    def instructions(n):
        return [(i, l.strip()) for i, l in enumerate(blocks[n]['lines'])
                if l.strip() and not l.strip().startswith(('liveins:', 'successors:'))]

    direct = re.compile(r'\s*(?:(?:dead )?\$[rw]\d+ = LD\w+ |ST\w+ (?:killed )?(?:\$[rw]\d+|-?\d+), )%stack\.\d+, 0(?:, debug-location !\d+)?(?: :: .*)?')
    private = {s for s, uses in refs.items()
               if all(direct.fullmatch(line) and not re.search(r'\b(?:volatile|atomic)\b', line)
                      for _, _, line in uses)}

    def memory_unchanged(n, end, slot, definition):
        queue, seen = [(n, end)], set()
        while queue:
            block, stop = queue.pop()
            if (block, stop) in seen:
                continue
            seen.add((block, stop))
            for j in range(stop - 1, -1, -1):
                if (block, j) == definition:
                    break
                text = blocks[block]['lines'][j]
                # Every direct write, including partial-width stores, changes
                # the saved eight-byte operand for this proof.
                if text.lstrip().startswith('ST') and re.search(r'%stack\.' + str(slot) + r'(?!\d)', text):
                    return False
            else:
                if not parents[block]:
                    return False
                queue.extend((p, len(blocks[p]['lines'])) for p in parents[block])
        return True

    def snapshot(root, index, reg):
        for j in range(index - 1, -1, -1):
            text = blocks[root]['lines'][j]
            match = re.fullmatch(r'\s*STD (?:killed )?\$r' + str(reg) + r', %stack\.(\d+), 0(?:, debug-location !\d+)?(?: :: .*)?', text)
            if (match and int(match[1]) in private and
                    not any(re.search(r'\b(?:volatile|atomic)\b', line)
                            for _, _, line in refs[int(match[1])])):
                return int(match[1]), (root, j)
            if (reg in register_effects(text)[1] or
                re.search(r'\b(?:CALL|JAL)\w*\b', text)):
                break
        return None

    def loaded_snapshot(n, end, reg, seen=frozenset()):
        """Recover the exact scalar recipe rooted in a private word load."""
        key = n, end, reg
        if key in seen:
            return None
        origins, _ = reaching(n, end, 'reg', reg)
        if len(origins) != 1:
            return None
        block, index = next(iter(origins))
        if index < 0:
            return None
        text = blocks[block]['lines'][index]
        match = re.fullmatch(r'\s*\$r' + str(reg) + r' = LDD %stack\.(\d+), 0(?:, debug-location !\d+)?(?: :: .*)?', text)
        if (match and int(match[1]) in private and
                not any(re.search(r'\b(?:volatile|atomic)\b', line)
                        for _, _, line in refs[int(match[1])])):
            result = int(match[1]), (block, index), ()
        else:
            add = re.fullmatch(r'\s*\$r' + str(reg) + r' = ADD_ri (?:killed )?\$r(\d+), (-?\d+)(?:, debug-location !\d+)?', text)
            if not add:
                return None
            result = loaded_snapshot(block, index, int(add[1]), seen | {key})
            if result:
                result = result[0], result[1], (*result[2], ('ADD_ri', int(add[2])))
        if result and memory_unchanged(n, end, result[0], result[1]):
            return result
        return None

    def predicate(n, i, reg):
        # The boolean can travel through several blocks before its spill.
        # Find both defining constants rather than assuming an adjacent join.
        values, _ = reaching(n, i, 'reg', reg)
        if len(values) != 2 or any(index < 0 for _, index in values):
            return None
        for branch, one_index in values:
            false, zero_index = next(iter(values - {(branch, one_index)}))
            code, zero = instructions(branch), instructions(false)
            if not code or len(zero) != 1 or parents[false] != {branch}:
                continue
            if zero[0][1] != f'$w{reg} = MOV_ri_32 0':
                continue
            test = re.fullmatch(r'(JSLT|JSGT)_ri (?:killed )?\$r(\d+), (-?\d+), %bb\.(\d+)', code[-1][1])
            if not test:
                continue
            join = int(test[4])
            if (set(blocks[branch]['successors']) != {join, false} or
                blocks[false]['successors'] != [join] or parents[join] != {branch, false}):
                continue
            definitions = [(j, text) for j, text in code[:-1] if reg in register_effects(text)[1]]
            if (not definitions or definitions[-1] != (one_index, f'$w{reg} = MOV_ri_32 1') or
                zero[0][0] != zero_index):
                continue
            comparison, source, bound = test[1], int(test[2]), int(test[3])
            if source == reg:
                continue
            origin, _ = reaching(branch, code[-1][0], 'reg', source)
            if len(origin) != 1:
                continue
            root, index = next(iter(origin))
            if index < 0:
                continue
            if comparison == 'JSGT':
                saved = loaded_snapshot(branch, code[-1][0], source)
                if (saved and -(1 << 31) <= bound < (1 << 31) and
                        memory_unchanged(n, i, saved[0], (branch, code[-1][0]))):
                    return source, bound, origin, saved, False, comparison
                continue
            shift = re.fullmatch(r'\s*\$r' + str(source) + r' = SRA_ri (?:killed )?\$r(\d+), (\d+)(?:, debug-location !\d+)?', blocks[root]['lines'][index])
            if not shift or not 1 <= int(shift[2]) <= 63:
                continue
            # A signed right shift bounds x by [-2**(63-k),2**(63-k)-1].
            # These limits prove x-bound cannot overflow signed subtraction.
            limit = 1 << (63 - int(shift[2]))
            if not -(1 << 31) <= -bound < (1 << 31):
                continue
            if not -(1 << 63) <= -limit - bound or limit - 1 - bound >= (1 << 63):
                continue
            saved = snapshot(root, index, int(shift[1]))
            if saved:
                saved = *saved, (('SRA_ri', int(shift[2])),)
            else:
                saved = loaded_snapshot(root, index, int(shift[1]))
                if saved:
                    saved = saved[0], saved[1], (*saved[2], ('SRA_ri', int(shift[2])))
            if saved and (not memory_unchanged(branch, code[-1][0], saved[0], saved[1]) or
                          not memory_unchanged(n, i, saved[0], (branch, code[-1][0]))):
                saved = None
            register_valid = unchanged(n, i, source, (branch, code[-1][0]))
            if register_valid or saved:
                return source, bound, origin, saved, register_valid, comparison
        return None

    def unchanged(n, end, source, definition):
        # Check the interval from the selected store to this reload directly.
        # Matching static reaching definitions alone does not distinguish
        # executions of the same definition on different loop iterations.
        queue, seen = [(n, end)], set()
        while queue:
            block, stop = queue.pop()
            if (block, stop) in seen:
                continue
            seen.add((block, stop))
            for i in range(stop - 1, -1, -1):
                if (block, i) == definition:
                    break
                text = blocks[block]['lines'][i]
                if (source in register_effects(text)[1] or
                    (source <= 5 and re.search(r'\b(?:CALL|JAL)\w*\b', text))):
                    return False
            else:
                if not parents[block]:
                    return False
                queue.extend((p, len(blocks[p]['lines'])) for p in parents[block])
        return True

    changes, replacements, removed, extended = [], {}, set(), {}

    def snapshot_reload(n, i, destination, root, recipe, bound, comparison):
        lines = [f'    $r{destination} = LDD %stack.{root}, 0']
        lines.extend(f'    $r{destination} = {opcode} killed $r{destination}, {amount}'
                     for opcode, amount in recipe)
        if comparison in {'JSGT', 'JEQ'}:
            # Successor live-ins and the local suffix conservatively
            # bound every register whose value the new instructions use.
            live = set().union(*(blocks[t]['liveins'] for t in blocks[n]['successors']))
            for suffix in reversed(blocks[n]['lines'][i + 1:]):
                if suffix.lstrip().startswith(('liveins:', 'successors:', 'DBG_')):
                    continue
                reads, writes = register_effects(suffix)
                live = (live - writes) | reads
            free = sorted(set(range(10)) - live - {destination} -
                          set().union(*extended.values()))
            if not free:
                return None
            scratch = free[0]
            if comparison == 'JEQ':
                # x-bound is zero exactly when the full-width values
                # agree, including wraparound. x|-x has its sign bit
                # set for every nonzero two's-complement word.
                lines.extend([
                    f'    $r{destination} = ADD_ri killed $r{destination}, {-bound}',
                    f'    $r{scratch} = MOV_ri 0',
                    f'    $r{scratch} = SUB_rr killed $r{scratch}, $r{destination}',
                    f'    $r{destination} = OR_rr killed $r{destination}, killed $r{scratch}',
                    f'    $r{destination} = SRA_ri killed $r{destination}, 63',
                    f'    $w{destination} = AND_ri_32 killed $w{destination}, 1',
                    f'    $w{destination} = XOR_ri_32 killed $w{destination}, 1'])
            else:
                combine = 'OR_rr' if bound >= 0 else 'AND_rr'
                lines.extend([
                    f'    $r{scratch} = MOV_rr $r{destination}',
                    f'    $r{scratch} = SRA_ri killed $r{scratch}, 63',
                    f'    $r{destination} = ADD_ri killed $r{destination}, {-bound - 1}',
                    f'    $r{destination} = SRA_ri killed $r{destination}, 63',
                    f'    $r{destination} = {combine} killed $r{destination}, killed $r{scratch}',
                    f'    $w{destination} = AND_ri_32 killed $w{destination}, 1',
                    f'    $w{destination} = XOR_ri_32 killed $w{destination}, 1'])
        else:
            lines.extend([f'    $r{destination} = ADD_ri killed $r{destination}, {-bound}',
                          f'    $r{destination} = SRA_ri killed $r{destination}, 63',
                          f'    $w{destination} = AND_ri_32 killed $w{destination}, 1'])
        return '\n'.join(lines)

    for slot, uses in sorted(refs.items()):
        loads = [(n, i, l) for n, i, l in uses if load.fullmatch(l)]
        stores = [(n, i, l) for n, i, l in uses if store.fullmatch(l)]
        if not loads or not stores or len(loads) + len(stores) != len(uses):
            continue
        expressions = {(n, i): predicate(n, i, int(store.fullmatch(l)[1])) for n, i, l in stores}
        if not all(expressions.values()):
            continue
        pending = []
        for n, i, line in loads:
            definitions, _ = reaching(n, i, 'slot', slot)
            if len(definitions) != 1 or next(iter(definitions)) not in expressions:
                break
            source, bound, origin, saved, register_valid, comparison = expressions[next(iter(definitions))]
            actual, paths = reaching(n, i, 'reg', source)
            destination = int(load.fullmatch(line)[1])
            if (not register_valid or actual != origin or destination == source or
                not unchanged(n, i, source, next(iter(definitions)))):
                break
            pending.append((n, i, destination, source, bound, paths))
        else:
            for n, i, destination, source, bound, paths in pending:
                replacements[n, i] = '\n'.join([
                    f'    $r{destination} = MOV_rr $r{source}',
                    f'    $r{destination} = ADD_ri killed $r{destination}, {-bound}',
                    f'    $r{destination} = SRA_ri killed $r{destination}, 63',
                    f'    $w{destination} = AND_ri_32 killed $w{destination}, 1'])
                for block, stop in paths:
                    if not any(source in register_effects(text)[1]
                               for text in blocks[block]['lines'][:stop]):
                        extended.setdefault(block, set()).add(source)
            removed.update((n, i) for n, i, _ in stores)
            changes.append(dict(slot=slot, reloads=[dict(block=n, index=i, source=source, bound=bound)
                                                   for n, i, _, source, bound, _ in pending]))
    # Mixed-width frame cells may hold a scalar comparison for one lifetime.
    # Rewrite only that lifetime; other values and wider reads keep the cell.
    for slot, uses in sorted(refs.items()):
        if slot not in private:
            continue
        for n, i, text in uses:
            match = store.fullmatch(text)
            if not match or (n, i) in removed:
                continue
            expression = predicate(n, i, int(match[1]))
            if not expression or not expression[3]:
                continue
            _, bound, origin, saved, _, comparison = expression
            root, definition, recipe = saved
            if root == slot:
                continue
            pending = []
            for a, b, line in uses:
                if line.lstrip().startswith('ST'):
                    continue
                definitions, _ = reaching(a, b, 'slot', slot)
                if (n, i) not in definitions:
                    continue
                reload = load.fullmatch(line)
                if (definitions != frozenset({(n, i)}) or not reload or
                    not memory_unchanged(a, b, root, (n, i))):
                    break
                replacement = snapshot_reload(a, b, int(reload[1]), root, recipe, bound, comparison)
                if replacement is None:
                    break
                pending.append((a, b, replacement))
            else:
                if not pending:
                    continue
                for a, b, replacement in pending:
                    replacements[a, b] = replacement
                removed.add((n, i))
                changes.append(dict(slot=slot, snapshot_root=root, store=dict(block=n, index=i),
                                    reloads=[dict(block=a, index=b, bound=bound) for a, b, _ in pending]))
    # A branch may spill its provisional true value before testing, then
    # overwrite it on the false edge. Rebuild only reads reached by both
    # members of this complete diamond, after checking the operand snapshot.
    for slot, uses in sorted(refs.items()):
        if slot not in private or any(re.search(r'\b(?:volatile|atomic)\b', line)
                                      for _, _, line in uses):
            continue
        stores = [(n, i, l) for n, i, l in uses if store.fullmatch(l)]
        loads = [(n, i, l) for n, i, l in uses if load.fullmatch(l)]
        if not loads or not stores:
            continue
        for branch, index, text in stores:
            if (branch, index) in removed:
                continue
            code = instructions(branch)
            test = re.fullmatch(r'(JSLT|JSGT|JEQ)_ri (?:killed )?\$r(\d+), (-?\d+), %bb\.(\d+)', code[-1][1])
            if not test or len(code) < 3:
                continue
            position = next((j for j, (i, _) in enumerate(code) if i == index), -1)
            reg = int(store.fullmatch(text)[1])
            if position < 1 or code[position - 1][1] != f'$w{reg} = MOV_ri_32 1':
                continue
            alternatives = [x for x in stores if x[0] in blocks[branch]['successors']
                            and x[0] != int(test[4]) and x[:2] not in removed]
            if len(alternatives) != 1:
                continue
            false, false_index, false_text = alternatives[0]
            zero = instructions(false)
            join = int(test[4])
            if (len(zero) != 2 or zero[0][1] != f'$w{reg} = MOV_ri_32 0' or
                    zero[1][0] != false_index or int(store.fullmatch(false_text)[1]) != reg or
                    parents[false] != {branch} or blocks[false]['successors'] != [join] or
                    set(blocks[branch]['successors']) != {false, join} or
                    parents[join] != {branch, false}):
                continue
            comparison, source, bound = test[1], int(test[2]), int(test[3])
            origins, _ = reaching(branch, code[-1][0], 'reg', source)
            if len(origins) != 1 or source == reg:
                continue
            block, shift_index = next(iter(origins))
            if shift_index < 0:
                continue
            if comparison == 'JSGT':
                # Replay the exact operand, including wrapping immediate adds.
                # The sign of the original operand corrects subtraction overflow.
                if not -(1 << 31) <= bound < (1 << 31):
                    continue
                saved = loaded_snapshot(branch, code[-1][0], source)
                if not saved or saved[0] == slot:
                    continue
                root, definition, recipe = saved
            else:
                shift = re.fullmatch(r'\s*\$r' + str(source) + r' = SRA_ri (?:killed )?\$r(\d+), (\d+)(?:, debug-location !\d+)?', blocks[block]['lines'][shift_index])
                if not shift or not 1 <= int(shift[2]) <= 63:
                    continue
                limit = 1 << (63 - int(shift[2]))
                if (not -(1 << 31) <= -bound < (1 << 31) or
                        not -(1 << 63) <= -limit - bound or limit - 1 - bound >= (1 << 63)):
                    continue
                saved = snapshot(block, shift_index, int(shift[1]))
                if saved:
                    saved = *saved, ()
                else:
                    saved = loaded_snapshot(block, shift_index, int(shift[1]))
                if not saved or saved[0] == slot:
                    continue
                root, definition, recipe = saved
                recipe = *recipe, ('SRA_ri', int(shift[2]))
            barrier = branch, code[-1][0]
            if not memory_unchanged(branch, barrier[1], root, definition):
                continue
            sites = frozenset({(branch, index), (false, false_index)})
            pending = []
            for n, i, line in uses:
                if line.lstrip().startswith('ST'):
                    continue
                definitions, _ = reaching(n, i, 'slot', slot)
                if not definitions & sites:
                    continue
                if (definitions != sites or not load.fullmatch(line) or
                        not memory_unchanged(n, i, root, barrier)):
                    break
                destination = int(load.fullmatch(line)[1])
                replacement = snapshot_reload(n, i, destination, root, recipe, bound, comparison)
                if replacement is None:
                    break
                pending.append((n, i, replacement))
            else:
                if not pending:
                    continue
                replacements.update({(n, i): line for n, i, line in pending})
                removed.update(sites)
                changes.append(dict(slot=slot, snapshot_root=root, split_stores=True, comparison=comparison,
                                    reloads=[dict(block=n, index=i, bound=bound)
                                             for n, i, _ in pending]))
    if not changes:
        return document, []
    for n, block in blocks.items():
        for i, line in enumerate(block['lines']):
            if (n, i) in removed:
                line = ''
            elif (n, i) in replacements:
                line = replacements[n, i]
            for source in extended.get(n, ()):
                line = re.sub(r'killed (\$[rw]' + str(source) + r')(?!\d)', r'\1', line)
            if line.strip().startswith('liveins:'):
                missing = extended.get(n, set()) - registers(line)
                line += ''.join(f', $r{reg}' for reg in sorted(missing))
            block['lines'][i] = line
    for change in changes:
        if not all((n, i) in removed or (n, i) in replacements for n, i, _ in refs[change['slot']]):
            continue
        head = re.sub(r'^  - \{ id: ' + str(change['slot']) + r',.*?\}\n', '', head, flags=re.M | re.S)
    body = '\n'.join(b['label'] + '\n' + '\n'.join(b['lines']) for b in blocks.values())
    return head + 'body:             |\n' + body + '\n', changes



def rematerialize_frame_lifetimes(head, blocks, private, refs, trace, load, store, *, symbols_only=False, byte_root_slots=(), word_root_slots=()):
    """Reconstruct full-width lifetimes without changing other cell contents."""
    parents = {n: set() for n in blocks}
    for n, block in blocks.items():
        for target in block['successors']:
            parents[target].add(n)

    # Frame references already identify each cell's direct accesses. Reuse
    # that index when walking predecessors instead of rescanning instructions.
    writes = {}
    for slot, uses in refs.items():
        indexed = {}
        for n, i, line in uses:
            match = re.match(r'\s*ST([DWHB])', line)
            if line.lstrip().startswith('ST'):
                mask = (1 << {'D': 8, 'W': 4, 'H': 2, 'B': 1}[match[1]]) - 1 if match else 0
                indexed.setdefault(n, []).append((i, mask))
        writes[slot] = indexed

    @cache
    def definition_index(slot):
        sites = sorted({(n, i) for n, seq in writes[slot].items() for i, _ in seq} |
                       {(n, -1) for n in blocks if not parents[n]})
        return sites, {site: 1 << i for i, site in enumerate(sites)}

    @cache
    def boundary_definitions(slot, lane):
        # All queries for a byte lane share the same block-end fixed point.
        # A direct write kills incoming definitions only for the lanes it sets.
        _, bits = definition_index(slot)
        fixed = {}
        for n, seq in writes[slot].items():
            for i, mask in reversed(seq):
                if mask & lane:
                    fixed[n] = bits[n, i]
                    break
        for n in blocks:
            if not parents[n] and n not in fixed:
                fixed[n] = bits[n, -1]
        outgoing = dict(fixed)

        def boundary(n):
            # Resolve predecessor components once. A cycle has the union of
            # its external definitions, including the empty rootless case.
            if n in outgoing:
                return outgoing[n]
            indices, low, values = {n: 0}, {n: 0}, {n: 0}
            active, members = [n], {n}
            stack = [(n, iter(parents[n]))]
            while stack:
                block, predecessors = stack[-1]
                parent = next(predecessors, None)
                if parent is not None:
                    if parent in outgoing:
                        values[block] |= outgoing[parent]
                    elif parent not in indices:
                        indices[parent] = low[parent] = len(indices)
                        values[parent] = 0
                        active.append(parent)
                        members.add(parent)
                        stack.append((parent, iter(parents[parent])))
                    elif parent in members:
                        low[block] = min(low[block], indices[parent])
                    continue
                stack.pop()
                if low[block] == indices[block]:
                    component, value = [], 0
                    while True:
                        member = active.pop()
                        members.remove(member)
                        component.append(member)
                        value |= values[member]
                        if member == block:
                            break
                    outgoing.update((member, value) for member in component)
                if stack:
                    caller = stack[-1][0]
                    if block in outgoing:
                        values[caller] |= outgoing[block]
                    else:
                        low[caller] = min(low[caller], low[block])
            return outgoing[n]

        return boundary

    @cache
    def definitions(n, end, slot, mask):
        sites, bits = definition_index(slot)
        result = 0
        # Direct stores cover prefixes of 1, 2, 4 or 8 bytes, so lanes
        # 2..3 and 4..7 respectively have identical reaching definitions.
        for lane in (1, 2, 4, 16):
            if not mask & lane:
                continue
            for j, written in reversed(writes[slot].get(n, ())):
                if j < end and written & lane:
                    result |= bits[n, j]
                    break
            else:
                outgoing = boundary_definitions(slot, lane)
                if not parents[n]:
                    result |= bits[n, -1]
                for parent in parents[n]:
                    result |= outgoing(parent)
        return frozenset(sites[i] for i in range(result.bit_length()) if result & (1 << i))

    def unchanged(n, end, root, definition, mask=None):
        def preserves(block, index):
            # Adding a multiple of 2**k preserves every selected bit below k,
            # including across unsigned wraparound and repeated loop updates.
            if mask is None or mask < 0:
                return False
            match = store.fullmatch(blocks[block]['lines'][index])
            value = trace(block, index, int(match[1]), set()) if match else None
            return (value is not None and len(value) == 3 and
                    value[0] == root and value[2] == 64 and
                    value[1] & ((1 << mask.bit_length()) - 1) == 0)

        queue, seen = [(n, end)], set()
        while queue:
            block, stop = queue.pop()
            if (block, stop) in seen:
                continue
            seen.add((block, stop))
            boundary = definition[1] if block == definition[0] and definition[1] < stop else -1
            if any(boundary < j < stop and not preserves(block, j)
                   for j, _ in writes[root].get(block, ())):
                return False
            if boundary < 0:
                if not parents[block]:
                    return False
                queue.extend((p, len(blocks[p]['lines'])) for p in parents[block])
        return True

    plans = []
    for slot in sorted(private):
        # Every cell is handled once; boundary summaries are shared within
        # that cell and released before analyzing the next one.
        definitions.cache_clear()
        boundary_definitions.cache_clear()
        definition_index.cache_clear()
        uses = refs[slot]
        if any(l.lstrip().startswith('ST') and not re.match(r'\s*ST[DWHB]', l)
               for _, _, l in uses):
            continue
        # Ordinary full-width spills may have several independent lifetimes,
        # just like mixed-width cells. Keep every observable access in place.
        if any(re.search(r'\b(?:volatile|atomic)\b', l) for _, _, l in uses):
            continue
        reads = [(n, i, l) for n, i, l in uses if not l.lstrip().startswith('ST')]
        for n, i, line in uses:
            match = store.fullmatch(line)
            if not match:
                continue
            expression = trace(n, i, int(match[1]), set())
            if not expression:
                continue
            if symbols_only and len(expression) != 5:
                continue
            root, offset, bits = expression[:3]
            expression_mask = expression[3] if len(expression) == 4 else None
            symbol = expression[4] if len(expression) == 5 else None
            if root == slot or not -(1 << 31) <= offset < (1 << 31):
                continue
            pending = []
            for a, b, text in reads:
                width = re.search(r'= LD([DWHB])', text)
                if not width:
                    break
                mask = (1 << {'D': 8, 'W': 4, 'H': 2, 'B': 1}[width[1]]) - 1
                reaching = definitions(a, b, slot, mask)
                if (n, i) not in reaching:
                    continue
                reload = load.fullmatch(text)
                if (reaching != frozenset({(n, i)}) or not reload or
                        not unchanged(a, b, root, (n, i), expression_mask)):
                    break
                reg = reload[1]
                debug = re.search(r', debug-location !\d+', text)
                suffix = debug[0] if debug else ''
                lane, opcode = ('w', 'LDW32') if bits == 32 else ('r', 'LDD')
                if root in byte_root_slots:
                    opcode = 'LDB32' if bits == 32 else 'LDB'
                elif root in word_root_slots:
                    opcode = 'LDW32' if bits == 32 else 'LDW'
                operand = reg
                if symbol:
                    live = set().union(*(blocks[t]['liveins'] for t in blocks[a]['successors']))
                    for following in reversed(blocks[a]['lines'][b + 1:]):
                        if following.lstrip().startswith(('liveins:', 'successors:', 'DBG_')):
                            continue
                        read_regs, write_regs = register_effects(following)
                        live = (live - write_regs) | read_regs
                    free = sorted(set(range(10)) - live - {int(reg)})
                    if not free:
                        break
                    operand = str(free[0])
                lines = [f'    ${lane}{operand} = {opcode} %stack.{root}, 0{suffix}']
                if offset:
                    opcode = 'ADD_ri_32' if bits == 32 else 'ADD_ri'
                    lines.append(f'    ${lane}{operand} = {opcode} killed ${lane}{operand}, {offset}{suffix}')
                if symbol:
                    lines.extend([f'    $r{reg} = LD_imm64 {symbol}{suffix}',
                                  f'    $r{reg} = ADD_rr killed $r{reg}, killed $r{operand}{suffix}'])
                if expression_mask is not None:
                    opcode = 'AND_ri_32' if bits == 32 else 'AND_ri'
                    immediate = (expression_mask + (1 << 31)) % (1 << 32) - (1 << 31) if bits == 32 else expression_mask
                    lines.append(f'    ${lane}{reg} = {opcode} killed ${lane}{reg}, {immediate}{suffix}')
                pending.append((a, b, '\n'.join(lines)))
            else:
                if pending:
                    change = dict(slot=slot, root=root, offset=offset, bits=bits,
                                        store=dict(block=n, index=i), reloads=len(pending),
                                        **({'symbol': symbol} if symbol else {}),
                                        **({'root_bytes': 1} if root in byte_root_slots else {}),
                                        **({'root_bytes': 4} if root in word_root_slots else {}),
                                        **({"mask": expression_mask} if expression_mask is not None else {}))
                    plans.append((change, pending))
    # Retain the original contents of every reconstruction root. A dependent
    # candidate keeps its store without discarding independent lifetimes.
    roots = {change['root'] for change, _ in plans}
    changes, replacements, removed = [], {}, set()
    for change, pending in plans:
        if change['slot'] in roots:
            continue
        changes.append(change)
        removed.add((change['store']['block'], change['store']['index']))
        replacements.update({(a, b): text for a, b, text in pending})
    for n, block in blocks.items():
        for i, line in enumerate(block['lines']):
            block['lines'][i] = '' if (n, i) in removed else replacements.get((n, i), line)
    # Mixed-width cells retain declarations and all unrelated lifetimes.
    body = '\n'.join(b['label'] + '\n' + '\n'.join(b['lines']) for b in blocks.values())
    return head + 'body:             |\n' + body + '\n', changes


def rematerialize_frame_values(document, *, lifetimes=False, global_addresses=False,
                               sparse_root_walk=False, byte_roots=False, word_roots=False):
    """Rebuild a private spill from an unchanged root, offset and optional symbol.

    Symbol recipes run after scalar lifetimes so their roots already use the
    retained snapshots. They keep a full-width scalar and a constant address.
    byte_roots additionally permits complete zero-extended values from private
    byte cells while retaining the arithmetic width and root write checks.
    word_roots extends the same access contract to complete four-byte cells.
    """
    head, body = document.split('body:             |', 1)
    blocks = machine_blocks(body)
    parents = {n: set() for n in blocks}
    refs = {}
    for n, block in blocks.items():
        for target in block['successors']:
            parents[target].add(n)
        for i, line in enumerate(block['lines']):
            for slot in map(int, re.findall(r'%stack\.(\d+)', line)):
                refs.setdefault(slot, []).append((n, i, line))
    direct = re.compile(r'\s*(?:(?:dead )?\$[rw]\d+ = LD[DWHB]\w* |ST\w+ (?:killed )?(?:\$[rw]\d+|-?\d+), )%stack\.(\d+), 0(?:, debug-location !\d+)?(?: :: .*)?')
    private = {s for s, uses in refs.items() if all(direct.fullmatch(l) for _, _, l in uses)}
    load = re.compile(r'\s*(?:dead )?\$r(\d+) = LDD %stack\.(\d+), 0(?:, debug-location !\d+)?(?: :: .*)?')
    store = re.compile(r'\s*STD (?:killed )?\$r(\d+), %stack\.(\d+), 0(?:, debug-location !\d+)?(?: :: .*)?')
    byte_load = re.compile(r'\s*(?:dead )?\$([rw])(\d+) = (LDB32|LDB) %stack\.(\d+), 0(?:, implicit-def \$r(\d+))?(?:, debug-location !\d+)?')
    byte_store = re.compile(r'\s*(?:STB32 (?:killed )?\$w\d+|STB_imm -?\d+), %stack\.(\d+), 0(?:, debug-location !\d+)?')
    byte_root_slots = set()
    if byte_roots:
        declared_bytes = set(map(int, re.findall(
            r'^  - \{ id: (\d+),[^\n]*type: spill-slot, offset: 0, size: 1, alignment: 1,', head, re.M)))
        def byte_access(text, slot):
            written = byte_store.fullmatch(text)
            if written:
                return int(written[1]) == slot
            read = byte_load.fullmatch(text)
            return (read is not None and int(read[4]) == slot and
                    (read[1], read[3]) in {('r', 'LDB'), ('w', 'LDB32')} and
                    (read[5] is None or read[5] == read[2]))
        byte_root_slots = {slot for slot in declared_bytes & refs.keys()
                           if all(byte_access(text, slot) for _, _, text in refs[slot])}
        private |= byte_root_slots

    word_load = re.compile(r'\s*(?:dead )?\$([rw])(\d+) = (LDW32|LDW) %stack\.(\d+), 0(?:, implicit-def \$r(\d+))?(?:, debug-location !\d+)?')
    word_store = re.compile(r'\s*(?:STW32 (?:killed )?\$w\d+|STW_imm -?\d+), %stack\.(\d+), 0(?:, debug-location !\d+)?')
    word_root_slots = set()
    if word_roots:
        declared_words = set(map(int, re.findall(
            r'^  - \{ id: (\d+),[^\n]*type: spill-slot, offset: 0, size: 4, alignment: 4,', head, re.M)))
        def word_access(text, slot):
            written = word_store.fullmatch(text)
            if written:
                return int(written[1]) == slot
            read = word_load.fullmatch(text)
            return (read is not None and int(read[4]) == slot and
                    (read[1], read[3]) in {('r', 'LDW'), ('w', 'LDW32')} and
                    (read[5] is None or read[5] == read[2]))
        word_root_slots = {slot for slot in declared_words & refs.keys()
                           if all(word_access(text, slot) for _, _, text in refs[slot])}
        private |= word_root_slots

    def global_operand(n, end, reg):
        # Restrict symbol recovery to a local, full-width definition. The
        # address itself is constant; no memory contents are replayed.
        for line in reversed(blocks[n]['lines'][:end]):
            if reg <= 5 and re.search(r'\b(?:CALL|JAL)\w*\b', line):
                return None
            if reg in register_effects(line)[1]:
                match = re.fullmatch(r'\s*\$r' + str(reg) + r' = LD_imm64 (@[A-Za-z_.$][\w.$]*)(?:, debug-location !\d+)?', line)
                return match[1] if match else None
        return None

    trace_cache = {}

    def trace_step(n, end, reg):
        writes = set()
        result = None
        for i in range(end - 1, -1, -1):
            line = blocks[n]['lines'][i]
            if line.lstrip().startswith('ST'):
                writes.update(map(int, re.findall(r'%stack\.(\d+)', line)))
            if reg <= 5 and re.search(r'\b(?:CALL|JAL)\w*\b', line):
                return None
            if reg not in register_effects(line)[1]:
                continue
            match = load.fullmatch(line)
            byte_match = byte_load.fullmatch(line) if byte_root_slots else None
            word_match = word_load.fullmatch(line) if word_root_slots else None
            copy = re.match(r'\s*\$([rw])(\d+) = (?:COPY|MOV_rr) (?:killed )?\$([rw])(\d+)\b', line)
            add = re.fullmatch(r'\s*\$([rw])(\d+) = ADD_ri(_32)? (?:killed )?\$[rw](\d+), (-?\d+)(?:, debug-location !\d+)?', line)
            joined = re.fullmatch(r'\s*\$r\d+ = ADD_rr (?:killed )?\$r(\d+), (?:killed )?\$r(\d+)(?:, debug-location !\d+)?', line)
            masked = re.fullmatch(r'\s*\$([rw])(\d+) = AND_ri(_32)? (?:killed )?\$[rw](\d+), (-?\d+)(?:, debug-location !\d+)?', line)
            if match and int(match[2]) in private:
                result = int(match[2]), 0, 64
            elif (byte_match and int(byte_match[2]) == reg and
                  int(byte_match[4]) in byte_root_slots):
                # A complete private byte load zero-extends to the full value.
                # Keep arithmetic width separate from the root's storage width.
                result = int(byte_match[4]), 0, 64
            elif (word_match and int(word_match[2]) == reg and
                  int(word_match[4]) in word_root_slots):
                result = int(word_match[4]), 0, 64
            elif copy:
                result = yield n, i, int(copy[4])
                if result and (copy[1] == 'w' or copy[3] == 'w'):
                    result = (*result[:2], 32, *result[3:]) if len(result) != 5 else None
            elif add:
                result = yield n, i, int(add[4])
                if result and len(result) == 3 and (add[3] or result[2] == 64):
                    root, offset, bits = result
                    result = root, offset + int(add[5]), 32 if add[3] else bits
                elif result and len(result) == 5 and not add[3]:
                    result = result[0], result[1] + int(add[5]), *result[2:]
                else:
                    result = None
            elif lifetimes and global_addresses and joined:
                for address, scalar in (joined.groups(), joined.groups()[::-1]):
                    symbol = global_operand(n, i, int(address))
                    if not symbol:
                        continue
                    value = yield n, i, int(scalar)
                    if (value and len(value) == 3 and value[2] == 64 and
                            not any(re.search(r'\b(?:volatile|atomic)\b', text)
                                    for _, _, text in refs[value[0]])):
                        result = *value, None, symbol
                        break
            elif lifetimes and masked:
                result = yield n, i, int(masked[4])
                if result and len(result) != 5:
                    root, offset, bits = result[:3]
                    bits = 32 if masked[3] else bits
                    mask = int(masked[5])
                    if len(result) == 4:
                        mask &= result[3]
                    result = root, offset, bits, mask
                else:
                    result = None
            elif ('INLINEASM &"$0 = $0"' in line and
                  register_effects(line)[1] == {reg}):
                result = yield n, i, reg
                if result and 'regdef:GPR32' in line and result[2] != 32:
                    result = None
            break
        else:
            # A join preserves a reconstruction only when every incoming
            # path supplies the same full-width root and operations. Cache
            # shared predecessor walks so diamonds do not multiply work.
            if parents[n]:
                for parent in sorted(parents[n]):
                    incoming = yield parent, len(blocks[parent]['lines']), reg
                    if not incoming or (result is not None and incoming != result):
                        result = None
                        break
                    result = incoming
        result = result if result and result[0] not in writes else None
        return result

    def trace(n, end, reg, seen):
        # Keep predecessor and register-definition walks on an explicit stack.
        # The active path detects cycles without copying its set at every edge.
        key = n, end, reg
        if key in seen:
            return None
        if key in trace_cache:
            return trace_cache[key]
        active = set(seen)
        active.add(key)
        pending = [(key, trace_step(*key))]
        value = None
        while pending:
            key, frame = pending[-1]
            try:
                dependency = frame.send(value)
            except StopIteration as completed:
                value = completed.value
                trace_cache[key] = value
                active.remove(key)
                pending.pop()
                continue
            if dependency in active:
                value = None
            elif dependency in trace_cache:
                value = trace_cache[dependency]
            else:
                active.add(dependency)
                pending.append((dependency, trace_step(*dependency)))
                value = None
        return value

    if lifetimes:
        return rematerialize_frame_lifetimes(head, blocks, private, refs, trace, load, store,
                                            symbols_only=global_addresses, byte_root_slots=byte_root_slots,
                                            word_root_slots=word_root_slots)

    changes, replacements, removed = [], {}, set()
    for slot in sorted(private):
        uses = refs[slot]
        stores = [(n, i, l) for n, i, l in uses if store.fullmatch(l)]
        loads = [(n, i, l) for n, i, l in uses if load.fullmatch(l)]
        if len(stores) != 1 or not loads or len(stores) + len(loads) != len(uses):
            continue
        n, i, line = stores[0]
        expression = trace(n, i, int(store.fullmatch(line)[1]), set())
        if not expression:
            continue
        root, offset, bits = expression
        if root == slot or not -(1 << 31) <= offset < (1 << 31):
            continue
        # Every path to a reload must pass the spill and retain its frame root.
        reloads = {(n, i) for n, i, _ in loads}
        if sparse_root_walk:
            from arm64_frame_layout import frame_root_lifetime_valid
            valid = frame_root_lifetime_valid(blocks, (n, i), root, refs[root], reloads)
        else:
            entry = next(iter(blocks))
            queue, seen, valid = deque([(entry, 0)]), set(), True
            reloads = {(n, i) for n, i, _ in loads}
            while queue and valid:
                block, state = queue.popleft()
                if (block, state) in seen:
                    continue
                seen.add((block, state))
                for j, text in enumerate(blocks[block]['lines']):
                    if (block, j) == (n, i):
                        state = 1
                    elif text.lstrip().startswith('ST') and re.search(r'%stack\.' + str(root) + r'(?!\d)', text):
                        if state:
                            state = 2
                    if (block, j) in reloads and state != 1:
                        valid = False
                        break
                queue.extend((target, state) for target in blocks[block]['successors'])
        if not valid:
            continue
        removed.add((n, i))
        for block, j, text in loads:
            reg = load.fullmatch(text)[1]
            debug = re.search(r', debug-location !\d+', text)
            suffix = debug[0] if debug else ''
            width = 'w' if bits == 32 else 'r'
            opcode = 'LDW32' if bits == 32 else 'LDD'
            if root in byte_root_slots:
                opcode = 'LDB32' if bits == 32 else 'LDB'
            elif root in word_root_slots:
                opcode = 'LDW32' if bits == 32 else 'LDW'
            replacement = [f'    ${width}{reg} = {opcode} %stack.{root}, 0{suffix}']
            if offset:
                opcode = 'ADD_ri_32' if bits == 32 else 'ADD_ri'
                replacement.append(f'    ${width}{reg} = {opcode} killed ${width}{reg}, {offset}{suffix}')
            replacements[block, j] = '\n'.join(replacement)
        changes.append(dict(slot=slot, root=root, offset=offset, bits=bits,
                            **({'root_bytes': 1} if root in byte_root_slots else {}),
                            **({'root_bytes': 4} if root in word_root_slots else {})))
    # Keep declarations until after rewriting: other reconstructed values may
    # use a retained cell as their root.
    roots = {c['root'] for c in changes}
    if roots & {c['slot'] for c in changes}:
        return document, []
    for block, data in blocks.items():
        for i in range(len(data['lines']) - 1, -1, -1):
            if (block, i) in removed:
                data['lines'][i] = ''
            elif (block, i) in replacements:
                data['lines'][i] = replacements[block, i]
    for change in changes:
        head = re.sub(r'^  - \{ id: ' + str(change['slot']) + r',.*?\}\n', '', head, flags=re.M | re.S)
    body = '\n'.join(data['label'] + '\n' + '\n'.join(data['lines']) for data in blocks.values())
    return head + 'body:             |\n' + body + '\n', changes


def split_strided_eq_branches(document):
    """Split strided-induction JEQ_rr/JNE_rr by stride-aligned step bounds.

    For any 64-bit pair (bound, ind) and stride K in {2, 4, 8, 16}, testing
    (bound != ind) is bit-for-bit identical to:
      1. if bound < ind -> ne_target
      2. if ind + K >= ind (no wrap) and bound >= ind + K -> ne_target
      3. if bound != ind -> ne_target
      4. else -> eq_target
    When `bound` has aligned var_off (e.g. {4, 8, 12}) and `ind` steps by +K,
    branch (2) tightens `bound.umin` directly to `ind + K` (e.g. 8, then 12)
    instead of `ind + 1` (5), preventing the verifier from mis-intersecting
    [5..7] with var_off=(0x0; 0xc) and looping past the bound.
    """
    if 'body:             |' not in document:
        return document, []
    head, body = document.split('body:             |', 1)
    lines = body.splitlines()
    bb_re = re.compile(r'^  bb\.(\d+)([^:]*):(.*)$')
    add_re = re.compile(
        r'^\s*(?:renamable )?\$r(\d+) = (?:(?:nuw|nsw|exact|disjoint|nneg) )*ADD_ri '
        r'(?:(?:killed|undef|renamable) )*\$r(\d+), (\d+)(?:,| ::|$)')
    ldd_re = re.compile(
        r'^\s*(?:(?:dead|renamable) )*\$r(\d+) = LDD %stack\.\d+, 0(?:,| ::|$)')
    br_re = re.compile(
        r'^(\s*)J(EQ|NE)_rr '
        r'(?:(?:killed|undef|renamable) )*\$r(\d+), '
        r'(?:(?:killed|undef|renamable) )*\$r(\d+), %bb\.(\d+)(.*)$')
    jmp_re = re.compile(r'^(\s*)JMP %bb\.(\d+)(.*)$')
    livein_re = re.compile(r'^\s*liveins:\s*(.*)$')

    prefix = []
    blocks = []
    cur_num = None
    cur_lines = []
    for line in lines:
        m = bb_re.match(line)
        if m:
            if cur_num is None:
                prefix = cur_lines
            else:
                blocks.append((cur_num, cur_lines))
            cur_num = int(m[1])
            cur_lines = [line]
        else:
            cur_lines.append(line)
    if cur_num is None:
        return document, []
    blocks.append((cur_num, cur_lines))

    bb_liveins = {}
    max_bb = max(num for num, _ in blocks)
    for num, blines in blocks:
        regs = set()
        for l in blines[1:4]:
            ml = livein_re.match(l)
            if ml:
                for rm in re.finditer(r'\$[rw](\d+)', ml[1]):
                    regs.add(int(rm.group(1)))
        bb_liveins[num] = regs

    new_blocks = []
    changes = []
    for idx, (num, blines) in enumerate(blocks):
        end = len(blines) - 1
        while end > 0 and not blines[end].strip():
            end -= 1
        trailing_jmp = jmp_re.match(blines[end]) if end > 0 else None
        br_pos = end - 1 if trailing_jmp else end
        bm = br_re.match(blines[br_pos]) if br_pos > 0 else None
        if not bm:
            new_blocks.append((num, blines))
            continue
        indent, kind, r1, r2, target_s, rest = bm.groups()
        r1, r2, target = int(r1), int(r2), int(target_s)
        if r1 == r2:
            new_blocks.append((num, blines))
            continue
        if trailing_jmp:
            fall = int(trailing_jmp[2])
        elif idx + 1 < len(blocks):
            fall = blocks[idx + 1][0]
        else:
            new_blocks.append((num, blines))
            continue

        strided = {}
        reloaded = set()
        for l in blines[1:br_pos]:
            if re.search(r'\b(?:JALX?|CALL)\b', l):
                strided.clear()
                reloaded.clear()
                continue
            am = add_re.match(l)
            if am and int(am[1]) == int(am[2]) and int(am[3]) in (2, 4, 8, 16):
                strided[int(am[1])] = int(am[3])
            lm = ldd_re.match(l)
            if lm:
                reloaded.add(int(lm[1]))

        if r1 in strided and r2 in reloaded:
            ind_reg, bnd_reg, stride = r1, r2, strided[r1]
        elif r2 in strided and r1 in reloaded:
            ind_reg, bnd_reg, stride = r2, r1, strided[r2]
        else:
            new_blocks.append((num, blines))
            continue

        if kind == 'NE':
            ne_target, eq_target = target, fall
        else:
            eq_target, ne_target = target, fall

        live_out = set(bb_liveins.get(ne_target, set())) | set(bb_liveins.get(eq_target, set()))
        live_out.add(ind_reg)
        live_out.add(bnd_reg)
        dead_regs = [r for r in range(10) if r not in live_out]
        if not dead_regs:
            new_blocks.append((num, blines))
            continue
        tmp = dead_regs[0]

        b_nowrap = max_bb + 1
        b_ge = max_bb + 2
        b_ne = max_bb + 3
        max_bb += 3

        live_base_str = ', '.join(f'$r{rn}' for rn in sorted(live_out))
        live_tmp_str = ', '.join(f'$r{rn}' for rn in sorted(live_out | {tmp}))

        updated = list(blines[:br_pos])
        succ_updated = False
        for li in range(1, min(len(updated), 5)):
            if updated[li].lstrip().startswith('successors:'):
                updated[li] = f'    successors: %bb.{ne_target}(0x40000000), %bb.{b_nowrap}(0x40000000)'
                succ_updated = True
                break
        if not succ_updated:
            updated.insert(1, f'    successors: %bb.{ne_target}(0x40000000), %bb.{b_nowrap}(0x40000000)')
        updated.append(f'{indent}JULT_rr $r{bnd_reg}, $r{ind_reg}, %bb.{ne_target}{rest}')
        updated.append(f'{indent}JMP %bb.{b_nowrap}')

        l_nowrap = [
            f'  bb.{b_nowrap}:',
            f'    successors: %bb.{b_ne}(0x40000000), %bb.{b_ge}(0x40000000)',
            f'    liveins: {live_base_str}',
            f'{indent}$r{tmp} = MOV_rr $r{ind_reg}',
            f'{indent}$r{tmp} = ADD_ri $r{tmp}, {stride}',
            f'{indent}JULT_rr $r{tmp}, $r{ind_reg}, %bb.{b_ne}',
            f'{indent}JMP %bb.{b_ge}',
        ]
        l_ge = [
            f'  bb.{b_ge}:',
            f'    successors: %bb.{ne_target}(0x40000000), %bb.{b_ne}(0x40000000)',
            f'    liveins: {live_tmp_str}',
            f'{indent}JUGE_rr $r{bnd_reg}, killed $r{tmp}, %bb.{ne_target}{rest}',
            f'{indent}JMP %bb.{b_ne}',
        ]
        l_ne = [
            f'  bb.{b_ne}:',
            f'    successors: %bb.{ne_target}(0x40000000), %bb.{eq_target}(0x40000000)',
            f'    liveins: {live_base_str}',
            f'{indent}JNE_rr $r{bnd_reg}, $r{ind_reg}, %bb.{ne_target}{rest}',
            f'{indent}JMP %bb.{eq_target}',
        ]
        if end < len(blines) - 1:
            l_ne.extend(blines[end + 1:])
        new_blocks.append((num, updated))
        new_blocks.append((b_nowrap, l_nowrap))
        new_blocks.append((b_ge, l_ge))
        new_blocks.append((b_ne, l_ne))
        changes.append(dict(block=num, ind=ind_reg, bnd=bnd_reg, stride=stride, tmp=tmp, ne=ne_target, eq=eq_target))

    if not changes:
        return document, []
    out_lines = list(prefix)
    for _, blines in new_blocks:
        out_lines.extend(blines)
    return head + 'body:             |' + '\n'.join(out_lines) + ('\n' if body.endswith('\n') else ''), changes


def clear_dead_iter_next_state(document):
    """Zero dead BPF registers and dead 8-byte spill cells right before bpf_iter_num_next."""
    if 'body:             |' not in document or 'JAL @bpf_iter_num_next' not in document:
        return document, []
    head, body = document.split('body:             |', 1)
    decl_pat = re.compile(
        r'^  - \{ id: (\d+),[^\n]*type: (?:default|spill-slot), offset: 0, '
        r'size: (\d+), alignment: (\d+),[^\n]*\n(?:[^\n]*\n)*?[^\n]*\}\n', re.M)
    slot_sizes = {}
    for m in decl_pat.finditer(head):
        sid, sz, align = int(m[1]), int(m[2]), int(m[3])
        if sz >= 8 and align >= 8:
            slot_sizes[sid] = sz
    eligible_slots = set(slot_sizes)
    lines = body.splitlines()
    load_pat = re.compile(r'\$[rw](\d+) = (LDD|LDW32|LDH32|LDB32|LDW|LDH|LDB|LDBSX|LDHSX|LDWSX) %stack\.(\d+), (\d+)(?:,|$)')
    store_pat = re.compile(r'\b(STD|STW32|STH32|STB32|STD_imm|STW_imm|STH_imm|STB_imm) (?:(?:killed|undef|renamable) )*(?:\$[rw](\d+)|-?\d+), %stack\.(\d+), (\d+)(?:,|$)')
    stored_cells = set()
    for line in lines:
        code = line.split(' :: ', 1)[0]
        refs = set(map(int, re.findall(r'%stack\.(\d+)', code)))
        if not refs:
            continue
        ml = load_pat.search(code)
        ms = store_pat.search(code)
        if (ml or ms) and not re.search(r'\b(?:volatile|atomic|undef)\b', code):
            if ms and ms[1] in ('STD', 'STD_imm', 'STW32', 'STW_imm'):
                s, off = int(ms[3]), int(ms[4])
                cell_off = off & ~7
                if s in eligible_slots and cell_off + 8 <= slot_sizes[s]:
                    stored_cells.add((s, cell_off))
        else:
            eligible_slots -= refs
    cell_list = sorted(c for c in stored_cells if c[0] in eligible_slots)
    # Two bits per 8-byte cell: low 32-bit half (11 + 2*i) and high 32-bit half (11 + 2*i + 1)
    cell_lo = {c: 11 + 2 * i for i, c in enumerate(cell_list)}
    cell_hi = {c: 11 + 2 * i + 1 for i, c in enumerate(cell_list)}
    blocks = machine_blocks(body)
    parents = {n: set() for n in blocks}
    for n, b in blocks.items():
        for t in b['successors']:
            if t in parents:
                parents[t].add(n)
    b_lines = {}
    cur = None
    for idx, line in enumerate(lines):
        ml = re.match(r'  bb\.(\d+)[^:]*:', line)
        if ml:
            cur = int(ml[1])
            b_lines[cur] = []
        elif cur is not None:
            b_lines[cur].append((idx, line))
    # Detect packed 32-bit RMW sequences in each block:
    # Low-write (keeps hi):  $rA = LDD %stack.S, off ; $rA = SRL_ri $rA, 32 ; $rA = SLL_ri $rA, 32 ; ... ; $rA = OR_rr $rA, $rB ; STD $rA, %stack.S, off
    # High-write (keeps lo): $rA = LDD %stack.S, off ; $rA = SLL_ri $rA, 32 ; $rA = SRL_ri $rA, 32 ; ... ; $rA = OR_rr $rA, $rB ; STD $rA, %stack.S, off
    # For these, the LDD only needs the preserved half if that half is live after the STD, and the STD kills only the written half.
    rmw_ldd_ignore = {}   # line_idx -> (cell, 'lo'|'hi') half written (only other half read if live after STD)
    rmw_std_half = {}     # line_idx -> (cell, 'lo'|'hi') half killed by STD
    for n, items in b_lines.items():
        for pos in range(len(items) - 3):
            idx0, l0 = items[pos]
            c0 = l0.split(' :: ', 1)[0]
            ml = load_pat.search(c0)
            if not ml or ml[2] != 'LDD':
                continue
            rA, s, off = int(ml[1]), int(ml[3]), int(ml[4])
            if (s, off) not in cell_lo:
                continue
            c1 = items[pos + 1][1].split(' :: ', 1)[0]
            c2 = items[pos + 2][1].split(' :: ', 1)[0]
            keep_half = None
            if (re.search(rf'\$r{rA} = (?:\w+ )*SRL_ri (?:killed )?\$r{rA}, 32\b', c1) and
                    re.search(rf'\$r{rA} = (?:\w+ )*SLL_ri (?:killed )?\$r{rA}, 32\b', c2)):
                keep_half = 'hi'
            elif (re.search(rf'\$r{rA} = (?:\w+ )*SLL_ri (?:killed )?\$r{rA}, 32\b', c1) and
                    re.search(rf'\$r{rA} = (?:\w+ )*SRL_ri (?:killed )?\$r{rA}, 32\b', c2)):
                keep_half = 'lo'
            if keep_half is None:
                continue
            # Check if within next 6 insns $rA is only OR'd and stored back to (s, off) without other reads of $rA
            for k in range(pos + 3, min(len(items), pos + 10)):
                idxk, lk = items[k]
                ck = lk.split(' :: ', 1)[0]
                ms = store_pat.search(ck)
                if ms and ms[1] == 'STD' and ms[2] is not None and int(ms[2]) == rA and int(ms[3]) == s and int(ms[4]) == off:
                    written_half = 'lo' if keep_half == 'hi' else 'hi'
                    rmw_ldd_ignore[idx0] = ((s, off), written_half, keep_half)
                    rmw_std_half[idxk] = ((s, off), written_half)
                    break
                if re.search(rf'\$[rw]{rA}\b', ck) and not re.search(rf'\$r{rA} = (?:\w+ )*OR_rr (?:killed )?\$r{rA},', ck):
                    break
    live_in = dict.fromkeys(blocks, 0)
    queue = deque(blocks)
    queued = set(queue)
    def step_line(live, idx, line):
        code = line.split(' :: ', 1)[0]
        ms = store_pat.search(code)
        if ms:
            op, src_r, s, off = ms[1], ms[2], int(ms[3]), int(ms[4])
            if idx in rmw_std_half:
                cell, wh = rmw_std_half[idx]
                bit = cell_lo[cell] if wh == 'lo' else cell_hi[cell]
                live &= ~(1 << bit)
            elif op in ('STD', 'STD_imm') and (s, off) in cell_lo:
                live &= ~(1 << cell_lo[(s, off)])
                live &= ~(1 << cell_hi[(s, off)])
            elif op in ('STW32', 'STW_imm') and (s, (off // 8) * 8) in cell_lo:
                cell = (s, (off // 8) * 8)
                bit = cell_lo[cell] if (off % 8) == 0 else cell_hi[cell]
                live &= ~(1 << bit)
            if src_r is not None:
                live |= 1 << int(src_r)
            return live
        ml = load_pat.search(code)
        if ml:
            dst_r, op, s, off = int(ml[1]), ml[2], int(ml[3]), int(ml[4])
            live &= ~(1 << dst_r)
            aligned = (off // 8) * 8
            if idx in rmw_ldd_ignore:
                # Preserved half is already in live if needed after the matching STD; do not force it live!
                return live
            if (s, aligned) in cell_lo:
                if op == 'LDD':
                    live |= (1 << cell_lo[(s, aligned)]) | (1 << cell_hi[(s, aligned)])
                elif (off % 8) < 4:
                    live |= 1 << cell_lo[(s, aligned)]
                else:
                    live |= 1 << cell_hi[(s, aligned)]
            return live
        if re.search(r'\b(?:JALX?|CALL)\b', code):
            for r in range(6):
                live &= ~(1 << r)
            for r in range(1, 6):
                if re.search(rf'implicit\s+(?:killed\s+)?\$[rw]{r}\b', code):
                    live |= 1 << r
            return live
        used, defined = register_effects(code)
        for r in defined:
            live &= ~(1 << r)
        for r in used:
            live |= 1 << r
        return live
    while queue:
        n = queue.popleft()
        queued.remove(n)
        live = 0
        for t in blocks[n]['successors']:
            live |= live_in.get(t, 0)
        for idx, line in reversed(b_lines.get(n, [])):
            live = step_line(live, idx, line)
        if live != live_in[n]:
            live_in[n] = live
            for p_blk in parents[n]:
                if p_blk not in queued:
                    queue.append(p_blk)
                    queued.add(p_blk)
    insertions = {}
    changes = []
    for n, items in b_lines.items():
        live = 0
        for t in blocks[n]['successors']:
            live |= live_in.get(t, 0)
        for idx, line in reversed(items):
            if 'JAL @bpf_iter_num_next' in line:
                live_after = live
                dead_callee = [r for r in (6, 7, 8, 9) if not (live_after & (1 << r))]
                dead_caller = [r for r in (2, 3, 4, 5)
                               if not re.search(rf'implicit\s+(?:killed\s+)?\$[rw]{r}\b', line)]
                dead_cells = [c for c in cell_list
                              if not (live_after & ((1 << cell_lo[c]) | (1 << cell_hi[c])))]
                ins_lines = []
                for r in dead_callee + dead_caller:
                    ins_lines.append(f'    $r{r} = MOV_ri 0')
                for s, off in dead_cells:
                    ins_lines.append(f'    STD_imm 0, %stack.{s}, {off}')
                if ins_lines:
                    insertions[idx] = ins_lines
                    changes.append(dict(block=n, dead_regs=dead_callee + dead_caller, dead_cells=len(dead_cells)))
            live = step_line(live, idx, line)
    if not insertions:
        return document, []
    out_lines = []
    for idx, line in enumerate(lines):
        if idx in insertions:
            out_lines.extend(insertions[idx])
        out_lines.append(line)
    return head + 'body:             |' + '\n'.join(out_lines) + '\n', changes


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
        from scalar_payload_layout import layout_scalar_payloads
        documents, payloads = layout_scalar_payloads(
            before.read_text().split('\n---\n'), machine_blocks, register_effects)
        if payloads:
            before.write_text('\n---\n'.join(documents))
            changes.append(dict(scalar_payload_layout=payloads))
        run([sys.executable, ROOT / 'kprog/verifier_shaping.py', before, shaped, '--source', source])
        documents = shaped.read_text().split('\n---\n')
        for index, document in enumerate(documents):
            if 'body:             |' not in document:
                continue
            documents[index], fixed = rematerialize_fixed_frame_values(document)
            if fixed:
                changes.append(dict(document=index, fixed_frame_values=fixed))
            from paired_scalar_reloads import recover_paired_scalar_reloads
            documents[index], paired = recover_paired_scalar_reloads(
                documents[index], machine_blocks, module_documents=documents)
            if paired:
                changes.append(dict(document=index, paired_scalar_reloads=paired))
            documents[index], rematerialized = rematerialize_frame_values(documents[index])
            if rematerialized:
                changes.append(dict(document=index, rematerialized_frame_cells=rematerialized))
            documents[index], constants = rematerialize_frame_constants(documents[index])
            if constants:
                changes.append(dict(document=index, rematerialized_frame_constants=constants))
            documents[index], reused = reuse_frame_storage(documents[index])
            if reused:
                changes.append(dict(document=index, reused_frame_cells=reused))
            documents[index], strided_splits = split_strided_eq_branches(documents[index])
            if strided_splits:
                changes.append(dict(document=index, strided_eq_splits=strided_splits))
            documents[index], iter_cleared = clear_dead_iter_next_state(documents[index])
            if iter_cleared:
                changes.append(dict(document=index, iter_next_cleared=iter_cleared))
        shaped.write_text('\n---\n'.join(documents))
        backend = ['-O1']
    else:
        shaped = source.with_suffix('.ordered.mir')
        documents = before.read_text().split('\n---\n')
        for index, document in enumerate(documents):
            if 'body:             |' not in document:
                continue
            document, zeros = fold_zero_frame_storage(document)
            if zeros:
                changes.append(dict(document=index, zero_frame_cells=zeros))
            document, narrowed = narrow_scalar_storage(document)
            if narrowed:
                changes.append(dict(document=index, narrowed_frame_cells=narrowed))
            document, rematerialized = rematerialize_frame_values(document, sparse_root_walk=True)
            if rematerialized:
                changes.append(dict(document=index, rematerialized_frame_cells=rematerialized))
            document, reused = reuse_frame_storage(document)
            if reused:
                changes.append(dict(document=index, reused_frame_cells=reused))
            documents[index], layout = prefer_loop_exit_fallthrough(document)
            if layout:
                changes.append(dict(document=index, loop_exit_layout=layout))
        shaped.write_text(compact_mir_debug('\n---\n'.join(documents)))
        packed, packing = automatic(shaped, changes)
        changes.extend(packing)
        documents = packed.split('\n---\n')
        for index, document in enumerate(documents):
            if 'body:             |' not in document:
                continue
            documents[index], cells = pack_byte_frame_storage(document)
            if cells:
                changes.append(dict(document=index, byte_frame_cells=cells))
        shaped.write_text('\n---\n'.join(documents))
        backend = ['-O2']
    llc = shutil.which('llc-18') or str(ROOT / 'llc-18')
    if compiler_state is not None:
        llc = 'llc-18'
    command = [llc, *backend, '-march=bpf', '-mcpu=v4', '-bpf-stack-size=4096']
    if arch == 'arm64':
        # MIR's embedded IR can have collision suffixes beyond LLVM's name limit.
        # Preserve the full local names when parsing it back.
        command.extend(['-basic-block-sections=labels',
                        '-non-global-value-max-name-size=4294967295'])
        from arm64_frame_layout import compact_large_frame, compact_arm64_mir_locations
        compact_large_frame(source, before, shaped, command, tool, changes)
        documents = shaped.read_text().split('\n---\n')
        for index, document in enumerate(documents):
            if 'body:             |' not in document:
                continue
            documents[index], dead_pure = remove_dead_pure_definitions(documents[index])
            if dead_pure:
                changes.append(dict(document=index, dead_pure_definitions=dead_pure))
            documents[index], iter_cleared = clear_dead_iter_next_state(documents[index])
            if iter_cleared:
                changes.append(dict(document=index, iter_next_cleared=iter_cleared))
        shaped.write_text(compact_arm64_mir_locations('\n---\n'.join(documents)))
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


def eliminate_redundant_private_zero_stores(document):
    """Remove full-width spill clears proved redundant on every CFG path.

    Non-addressed spill slots have no observers except their direct accesses.
    A partial or nonzero write forgets the zero fact; joins intersect facts.
    """
    if 'body:             |' not in document:
        return document, []
    head, body = document.split('body:             |', 1)
    slots = set(map(int, re.findall(
        r'  - \{ id: (\d+),[^\n]*type: spill-slot,[^\n]*size: 8, alignment: 8,', head)))
    blocks = machine_blocks(body)
    accesses = {}
    widths = {'LDD': 8, 'LDW32': 4, 'LDH32': 2, 'LDB32': 1,
              'STD_imm': 8, 'STD': 8, 'STW32': 4, 'STH32': 2, 'STB32': 1}
    for n, block in blocks.items():
        for i, line in enumerate(block['lines']):
            refs = set(map(int, re.findall(r'%stack\.(\d+)', line))) & slots
            if not refs:
                continue
            match = re.fullmatch(r'\s*(?:(?:dead )?\$[rw]\d+ = )?'
                r'(LDD|LDW32|LDH32|LDB32|STD_imm|STD|STW32|STH32|STB32) '
                r'(?:.*?, )?%stack\.(\d+), (-?\d+)(?:, debug-location !\d+)?(?: ::.*)?', line)
            if not match or refs != {int(match[2])}:
                slots -= refs
                continue
            if int(match[3]) < 0 or int(match[3]) + widths[match[1]] > 8:
                slots -= refs
                continue
            accesses[n, i] = (int(match[2]), match[1].startswith('ST'),
                bool(re.match(r'\s*STD_imm 0, %stack\.\d+, 0(?:,|$)', line)))
    if not slots or not blocks:
        return document, []
    masks = {slot: 1 << i for i, slot in enumerate(sorted(slots))}
    universe = (1 << len(slots)) - 1
    parents = {n: set() for n in blocks}
    keep, generate = {}, {}
    for n, block in blocks.items():
        k, g = universe, 0
        for i, _ in enumerate(block['lines']):
            access = accesses.get((n, i))
            if access and access[0] in slots and access[1]:
                bit = masks[access[0]]
                k &= ~bit
                g = g | bit if access[2] else g & ~bit
        keep[n], generate[n] = k, g
        for target in block['successors']:
            parents[target].add(n)
    first = next(iter(blocks))
    before = {n: 0 if n == first or not parents[n] else universe for n in blocks}
    after = {n: (before[n] & keep[n]) | generate[n] for n in blocks}
    queue = deque(blocks)
    queued = set(queue)
    while queue:
        n = queue.popleft(); queued.remove(n)
        incoming = 0 if n == first or not parents[n] else universe
        if n != first:
            for parent in parents[n]:
                incoming &= after[parent]
        before[n] = incoming
        outgoing = (incoming & keep[n]) | generate[n]
        if outgoing != after[n]:
            after[n] = outgoing
            for target in blocks[n]['successors']:
                if target not in queued:
                    queue.append(target); queued.add(target)
    removed = []
    for n, block in blocks.items():
        known = before[n]
        lines = []
        for i, line in enumerate(block['lines']):
            access = accesses.get((n, i))
            if access and access[0] in slots and access[1]:
                slot, _, zero = access
                bit = masks[slot]
                if zero and known & bit:
                    removed.append(dict(block=n, slot=slot, redundant_zero=True))
                    continue
                known = known | bit if zero else known & ~bit
            lines.append(line)
        block['lines'] = lines
    if not removed:
        return document, []
    return head + 'body:             |' + '\n'.join(
        '\n' + b['label'] + '\n' + '\n'.join(b['lines']) for b in blocks.values()) + '\n', removed



def split_zero_extended_private_stores(document):
    """Store a locally proved u32 spill as its exact low and zero high words.

    The cell retains eight initialized bytes and the original frame size.
    Addressed, partial, volatile and atomic accesses keep their prior lowering.
    """
    if 'body:             |' not in document:
        return document, []
    head, body = document.split('body:             |', 1)
    slots = set(map(int, re.findall(
        r'  - \{ id: (\d+),[^\n]*type: spill-slot,[^\n]*size: 8, alignment: 8,', head)))
    lines = body.splitlines()
    direct = re.compile(r'\s*(?:(?:dead )?\$r\d+ = LDD |'
        r'STD (?:killed )?\$r\d+, |STD_imm -?\d+, )'
        r'%stack\.(\d+), 0(?:, debug-location !\d+)?(?: ::.*)?')
    for line in lines:
        refs = set(map(int, re.findall(r'%stack\.(\d+)', line))) & slots
        if refs and (not direct.fullmatch(line) or
                     re.search(r'\b(?:volatile|atomic)\b', line)):
            slots -= refs
    from scalar_payload_layout import low_byte_discriminator_loads
    for pos in low_byte_discriminator_loads(body, machine_blocks, register_effects):
        slots -= set(map(int, re.findall(r'%stack\.(\d+)', lines[pos])))
    # Interval metadata is needed only by lifetimes reaching a displacement
    # reload. Other lifetimes in the same private cell keep exact word stores.
    # A split cell must be reloaded as u32 only when every reaching store
    # proves its high word zero. Keep full-width loads on all other paths.
    blocks = machine_blocks(body)
    accesses = {}
    parents = {n: set() for n in blocks}
    masks = {slot: 1 << i for i, slot in enumerate(sorted(slots))}
    universe = (1 << len(slots)) - 1
    keep, generate = {}, {}
    line_keys = {}
    for n, block in blocks.items():
        proved_here = local_u32_stores('\n'.join(block['lines']), individual=True)
        k, g = universe, 0
        for i, line in enumerate(block['lines']):
            refs = set(map(int, re.findall(r'%stack\.(\d+)', line))) & slots
            if not refs:
                continue
            slot = next(iter(refs))
            store = line.lstrip().startswith('STD')
            immediate = re.match(r'\s*STD_imm (-?\d+),', line)
            zero_high = i in proved_here or (immediate is not None and
                                             0 <= int(immediate[1]) < 2**32)
            accesses[n, i] = slot, store, zero_high
            if store:
                bit = masks[slot]
                k &= ~bit
                g = g | bit if zero_high else g & ~bit
        keep[n], generate[n] = k, g
        for target in block['successors']:
            parents[target].add(n)
    protected_loads, protected_stores = set(), set()
    add_rr_seeds = {}
    for index, line in enumerate(lines):
        add_rr = re.match(
            r'\s*(?:dead )?\$r\d+ = (?:(?:nuw|nsw|exact|disjoint|nneg) )*ADD_rr '
            r'(?:killed )?\$r(\d+), (?:killed )?\$r(\d+)(?:,| ::|$)', line)
        if add_rr:
            add_rr_seeds[index] = (1 << int(add_rr[1])) | (1 << int(add_rr[2]))
            continue
        inline_add = re.search(
            r'INLINEASM &"\$0 \+= \$1",[^\n]*'
            r'/\* regdef:GPR \*/, def (?:dead )?\$r(\d+),[^\n]*'
            r'/\* reguse:GPR \*/, (?:killed )?\$r(\d+),', line)
        if inline_add:
            add_rr_seeds[index] = (1 << int(inline_add[1])) | (1 << int(inline_add[2]))
            continue
        cmp_rr = re.match(
            r'\s*J(?:LT|LE|GT|GE|SLT|SLE|SGT|SGE|ULT|ULE|UGT|UGE)_rr(?:_32)? '
            r'(?:killed )?\$[rw](\d+), (?:killed )?\$[rw](\d+),', line)
        if cmp_rr:
            add_rr_seeds[index] = (1 << int(cmp_rr[1])) | (1 << int(cmp_rr[2]))
    from scalar_payload_layout import pointer_offset_loads
    add_rr_load_positions = pointer_offset_loads(
        body, machine_blocks, register_effects, add_rr_seeds)
    block_cur = None
    pos_in_blk = 0
    for index, line in enumerate(lines):
        label = re.match(r'  bb\.(\d+)', line)
        if label:
            block_cur, pos_in_blk = int(label[1]), 0
        elif block_cur is not None:
            if index in add_rr_load_positions:
                access = accesses.get((block_cur, pos_in_blk))
                if access and not access[1]:
                    protected_loads.add((block_cur, pos_in_blk))
            pos_in_blk += 1
    for n, block in blocks.items():
        previous_load = None
        for i, line in enumerate(block['lines']):
            if not line.strip() or line.lstrip().startswith(('DBG_', ';')):
                continue
            addition = re.fullmatch(
                r'\s*\$r\d+ = (?:(?:nuw|nsw) )+ADD_ri (?:killed )?'
                r'\$r(\d+), -?\d+(?:, debug-location !\d+)?', line)
            if addition and previous_load and int(addition[1]) == previous_load[0]:
                _, slot, load_index = previous_load
                protected_loads.add((n, load_index))
            load = re.fullmatch(
                r'\s*(?:dead )?\$r(\d+) = LDD %stack\.(\d+), 0'
                r'(?:, debug-location !\d+)?(?: ::.*)?', line)
            previous_load = ((int(load[1]), int(load[2]), i)
                             if load and int(load[2]) in slots else None)
    if not blocks:
        return document, []
    first = next(iter(blocks))
    before = {n: 0 if n == first or not parents[n] else universe for n in blocks}
    after = {n: (before[n] & keep[n]) | generate[n] for n in blocks}
    queue = deque(blocks)
    queued = set(queue)
    while queue:
        n = queue.popleft(); queued.remove(n)
        incoming = 0 if n == first or not parents[n] else universe
        if n != first:
            for parent in parents[n]:
                incoming &= after[parent]
        before[n] = incoming
        outgoing = (incoming & keep[n]) | generate[n]
        if outgoing != after[n]:
            after[n] = outgoing
            for target in blocks[n]['successors']:
                if target not in queued:
                    queue.append(target); queued.add(target)
    narrow_loads = set()
    for n, block in blocks.items():
        known = before[n]
        for i, line in enumerate(block['lines']):
            access = accesses.get((n, i))
            if access:
                slot, store, zero_high = access
                bit = masks[slot]
                if store:
                    known = known | bit if zero_high else known & ~bit
                elif known & bit and (n, i) not in protected_loads:
                    narrow_loads.add((n, i))
    # Any store reaching a protected or non-narrowed 64-bit LDD must stay STD:
    # splitting it into STW32 + STW_imm 0 (0000mmmm) erases verifier bounds on
    # a 64-bit LDD reload. Propagate full-width demand backward in O(blocks).
    block_accesses = {n: [] for n in blocks}
    for (n, i), access in accesses.items():
        block_accesses[n].append((i, access[0], access[1]))
    for items in block_accesses.values():
        items.sort()
    need_in = dict.fromkeys(blocks, 0)
    bqueue = deque(blocks)
    bqueued = set(bqueue)
    while bqueue:
        n = bqueue.popleft()
        bqueued.remove(n)
        live = 0
        for target in blocks[n]['successors']:
            live |= need_in[target]
        for i, slot, is_store in reversed(block_accesses[n]):
            bit = masks[slot]
            if is_store:
                if live & bit:
                    protected_stores.add((n, i))
                    live &= ~bit
            elif (n, i) in protected_loads or (n, i) not in narrow_loads:
                live |= bit
        if live != need_in[n]:
            need_in[n] = live
            for parent in parents[n]:
                if parent not in bqueued:
                    bqueue.append(parent)
                    bqueued.add(parent)
    # Relate the block-local facts to the original line positions.
    block = None
    position = 0
    for index, line in enumerate(lines):
        label = re.match(r'  bb\.(\d+)', line)
        if label:
            block, position = int(label[1]), 0
        elif block is not None:
            line_keys[index] = block, position
            position += 1
    proved = local_u32_stores(body, individual=True)
    output, records = [], []
    block = None
    for index, line in enumerate(lines):
        label = re.match(r'  bb\.(\d+)', line)
        if label:
            block = int(label[1])
        match = re.fullmatch(r'(\s*)STD (?:killed )?\$r(\d+), %stack\.(\d+), 0'
                             r'(, debug-location !\d+)?(?: ::.*)?', line)
        load = re.fullmatch(r'(\s*)(dead )?\$r(\d+) = LDD %stack\.(\d+), 0'
                            r'(, debug-location !\d+)?(?: ::.*)?', line)
        if load and line_keys.get(index) in narrow_loads:
            indent, dead, reg, slot, debug = load.groups()
            output.append(f'{indent}{dead or ""}$w{reg} = LDW32 %stack.{slot}, 0{debug or ""}')
            records.append(dict(block=block, slot=int(slot), u32_reload=True))
        elif (match and index in proved and int(match[3]) in slots and
              line_keys.get(index) not in protected_stores):
            indent, reg, slot, debug = match.groups()
            # The old access covered the whole cell; each new access names
            # its own exact word, so omit the old eight-byte memory operand.
            output += [f'{indent}STW32 $w{reg}, %stack.{slot}, 0{debug or ""}',
                       f'{indent}STW_imm 0, %stack.{slot}, 4{debug or ""}']
            records.append(dict(block=block, slot=int(slot), split_u32_store=True))
        else:
            output.append(line)
    return head + 'body:             |' + '\n'.join(output) + '\n', records


def retire_dead_pop_spills(text, source):
    """End private spill lifetimes at POP handlers and native SP branches.

    Spill slots with address computations or unrecognized accesses stay intact.
    Zeroing a dead, non-addressed compiler cell changes no simulator value.
    """
    pop_lines = {i for i, line in enumerate(source.read_text().splitlines(), 1)
                 if re.match(r"\s*X86_SIM_L_EXEC_POP(?:_DEFER_STACK|_DEFER_BYTES)?\(", line)}
    sp_branch_lines = {i for i, line in enumerate(source.read_text().splitlines(), 1)
                       if re.match(r"\s*if \(X86_SIM_L_STACK_SP\(\) == -?\d+LL\) \{", line)}
    nodes = dict(re.findall(r'^  !(\d+) = (.*)$', text, re.M))
    def source_line(line):
        loc = re.search(r'debug-location !(\d+)', line)
        node = nodes.get(loc[1], '') if loc else ''
        number = re.search(r'!DILocation\(line: (\d+),', node)
        scope = re.search(r'scope: !(\d+)', node)
        seen = set()
        while scope and scope[1] not in seen:
            seen.add(scope[1]); value = nodes.get(scope[1], '')
            file = re.search(r'file: !(\d+)', value)
            if file:
                filename = re.search(r'filename: "([^"\n]+)"', nodes.get(file[1], ''))
                if filename:
                    return int(number[1]) if number and Path(filename[1]).name == source.name else None
            scope = re.search(r'scope: !(\d+)', value)
        return None
    records = []
    documents = text.split('\n---\n')
    for index, document in enumerate(documents):
        if 'body:             |' not in document:
            continue
        head, body = document.split('body:             |', 1)
        slots = set(map(int, re.findall(
            r'  - \{ id: (\d+),[^\n]*type: spill-slot,[^\n]*size: 8, alignment: 8,', head)))
        accesses = {}; blocks = machine_blocks(body); candidates = {}; seen_lines = set()
        widths = {'LDD':8,'LDW32':4,'LDH32':2,'LDB32':1,
                  'STD_imm':8,'STD':8,'STW32':4,'STH32':2,'STB32':1}
        for n, block in blocks.items():
            for i, line in enumerate(block['lines']):
                native_line = source_line(line)
                if native_line in pop_lines and native_line not in seen_lines:
                    seen_lines.add(native_line); candidates[n, i] = native_line
                if native_line in sp_branch_lines and re.match(r"\s*J(?:EQ|NE)_ri ", line):
                    # The branch operand is already in a register. Retire only
                    # cells whose bytes are dead on every successor edge.
                    candidates[n, i] = native_line
                refs = set(map(int, re.findall(r'%stack\.(\d+)', line))) & slots
                if not refs:
                    continue
                match = re.fullmatch(r'\s*(?:(?:dead )?\$[rw]\d+ = )?'
                    r'(LDD|LDW32|LDH32|LDB32|STD_imm|STD|STW32|STH32|STB32) '
                    r'(?:.*?, )?%stack\.(\d+), (-?\d+)(?:, debug-location !\d+)?(?: ::.*)?', line)
                if not match or refs != {int(match[2])}:
                    slots -= refs; continue
                width, offset = widths[match[1]], int(match[3])
                if offset < 0 or offset + width > 8:
                    slots -= refs; continue
                accesses[n, i] = (int(match[2]), match[1].startswith('ST'), offset, width)
        if not slots or not candidates:
            continue
        shifts = {slot:8*i for i, slot in enumerate(sorted(slots))}
        effects = {}; uses = {}; kills = {}; parents = {n:set() for n in blocks}
        for n, block in blocks.items():
            read = written = 0
            for i, line in enumerate(block['lines']):
                a = accesses.get((n,i))
                if not a or a[0] not in slots:
                    continue
                slot, store, offset, width = a
                mask = ((1 << width)-1) << (shifts[slot]+offset)
                effects[n,i] = (store,mask)
                if store: written |= mask
                else: read |= mask & ~written
            uses[n], kills[n] = read, written
            for target in block['successors']: parents[target].add(n)
        before = dict.fromkeys(blocks,0); after = dict(before)
        queue = deque(blocks); queued = set(queue)
        while queue:
            n = queue.popleft(); queued.remove(n)
            live = 0
            for target in blocks[n]['successors']: live |= before[target]
            after[n] = live; incoming = uses[n] | (live & ~kills[n])
            if incoming != before[n]:
                before[n] = incoming
                for parent in parents[n]-queued:queue.append(parent);queued.add(parent)
        insertions = {}
        for n, block in blocks.items():
            live = after[n]
            for i in range(len(block['lines'])-1,-1,-1):
                a = effects.get((n,i))
                if a:
                    store, mask = a
                    live = (live & ~mask) if store else live | mask
                if (n,i) not in candidates:continue
                dead = [slot for slot in sorted(slots) if not live & (255 << shifts[slot])]
                if dead:
                    insertions[n,i] = [f'    STD_imm 0, %stack.{slot}, 0' for slot in dead]
                    records.append(dict(document=index,block=n,source_line=candidates[n,i],dead_slots=dead))
        # Retire dead compiler storage on incoming backward layout edges.
        # Keeping this on the edge preserves another successor's live bytes.
        # A branch still consumes exactly the original register operands.
        edge_blocks = []
        order = {n: i for i, n in enumerate(blocks)}
        headers = {n for (n, _), line in candidates.items()
                   if line in sp_branch_lines}
        for target in sorted(headers):
            dead = [slot for slot in sorted(slots)
                    if not before[target] & (255 << shifts[slot])]
            if not dead:
                continue
            for parent in sorted(parents[target]):
                if order[parent] < order[target]:
                    continue
                block = blocks[parent]
                branches = [(i, line) for i, line in enumerate(block['lines'])
                            if re.match(r'\s*J\w* ', line)]
                if not branches or not any(re.search(
                        r'%bb\.' + str(target) + r'(?!\d)', line)
                        for _, line in branches):
                    continue
                edge = max(blocks) + len(edge_blocks) + 1
                for i, line in enumerate(block['lines']):
                    if line.lstrip().startswith('successors:') or any(i == j for j, _ in branches):
                        block['lines'][i] = re.sub(
                            r'%bb\.' + str(target) + r'(?!\d)', f'%bb.{edge}', line)
                block['successors'] = [edge if n == target else n
                                       for n in block['successors']]
                liveins = blocks[target]['liveins'].copy()
                lines = [f'    successors: %bb.{target}',
                         '    liveins: ' + ', '.join(f'$r{r}' for r in sorted(liveins))]
                lines += [f'    STD_imm 0, %stack.{slot}, 0' for slot in dead]
                lines += [f'    JMP %bb.{target}']
                edge_blocks.append((edge, dict(label=f'  bb.{edge}:',
                    successors=[target], liveins=liveins, lines=lines)))
                records.append(dict(document=index, predecessor=parent,
                    successor=target, edge=edge, incoming_retirement=True,
                    dead_slots=dead))
        # A native SP dispatch can keep a spill live on one return context
        # while its other successor never reads that value. Canonicalize the
        # latter at block entry; the byte-liveness proof covers every parent.
        # This changes only dead, non-addressed compiler storage.
        edge_dead = {}
        for (n, i), native_line in candidates.items():
            if native_line not in sp_branch_lines:
                continue
            for target in blocks[n]['successors']:
                dead = {slot for slot in slots
                        if after[n] & (255 << shifts[slot])
                        and not before[target] & (255 << shifts[slot])}
                if dead:
                    edge_dead.setdefault(target, set()).update(dead)
        for n, block in blocks.items():
            for i in range(len(block['lines'])-1,-1,-1):
                if (n,i) in insertions:block['lines'][i:i] = insertions[n,i]
            if n in edge_dead:
                start = next((i for i, line in enumerate(block['lines'])
                              if line.strip() and not line.lstrip().startswith(
                                  ('successors:', 'liveins:', 'DBG_'))), len(block['lines']))
                dead = sorted(edge_dead[n])
                block['lines'][start:start] = [f'    STD_imm 0, %stack.{slot}, 0' for slot in dead]
                records.append(dict(document=index, block=n,
                                    successor_entry=True, dead_slots=dead))
        if edge_blocks:
            endings = []
            for block in blocks.values():
                endings += [line for line in block['lines'] if line.strip() == '...']
                block['lines'] = [line for line in block['lines'] if line.strip() != '...']
            blocks.update(edge_blocks)
            blocks[next(reversed(blocks))]['lines'].extend(endings)
        documents[index] = head + 'body:             |' + '\n'.join(
            '\n' + b['label'] + '\n' + '\n'.join(b['lines']) for b in blocks.values()) + '\n'
    for index, document in enumerate(documents):
        documents[index], removed = eliminate_redundant_private_zero_stores(document)
        records.extend(dict(document=index, **record) for record in removed)
        documents[index], split = split_zero_extended_private_stores(documents[index])
        records.extend(dict(document=index, **record) for record in split)
    return '\n---\n'.join(documents), records


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mir', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--low', type=int)
    parser.add_argument('--high', type=int)
    parser.add_argument('--report', type=Path,
                        help='Write lowering observations independently of the MIR output path')
    parser.add_argument('--source', type=Path)
    args = parser.parse_args()
    if (args.low is None) != (args.high is None):
        parser.error('--low and --high are supplied together')
    normalizations = []
    if args.low is None:
        output, changes = automatic(args.mir, normalizations, comparison_spills=True)
    else:
        output, changes = lower(args.mir, args.low, args.high)
    if args.source is not None:
        output, retired = retire_dead_pop_spills(output, args.source)
        normalizations.append(dict(dead_pop_spills=retired))
    args.output.write_text(output)
    report = args.report if args.report is not None else args.output.with_suffix('.lowering.json')
    report.write_text(json.dumps(dict(
        source=str(args.mir), low=args.low, high=args.high, changes=changes,
        narrowed_scalar_slots=normalizations,
        scope='Compiler-private spill storage transformation; actual stock verification follows.'), indent=2) + '\n')


def x86_range_identity_declarations():
    """Pass 2: retain scalar identity through a native low-word read."""
    return [
        '#if defined(__bpf__) || defined(__BPF__)',
        '#undef KPROG_X86_READ_REG_AT',
        '#define KPROG_X86_READ_REG_AT(VALUE, WIDTH, BYTE_SHIFT) '
        '((WIDTH) == X86_WIDTH_32 ? X86_SIM_L_TRUNC32(VALUE) : '
        'KPROG_X86_APPLY_WIDTH((VALUE) >> ((WIDTH) == X86_WIDTH_8 ? (BYTE_SHIFT) : 0U), (WIDTH)))',
        '#endif', '',
    ]


def x86_copy_tail_offset(body, end, offset, source, dest, bodies, *, isa):
    """Prove the existing 4/2/1-byte diamond's word and byte offsets."""
    positions = {i.addr: n for n, i in enumerate(body)}
    def seq(address, size):
        n = positions.get(address, len(body))
        return body[n:n + size]
    def target(i):
        if not i.operands or not isa.has_direct_branch_target(i.operands[0]):
            return None
        return i.reloc_target if i.reloc_target is not None else isa.branch_target(i.operands[0])
    head = seq(end.addr, 7)
    if len(head) != 7 or [i.mnemonic for i in head] != ['test', 'jne', 'test', 'jne', 'test', 'je', 'jmp']:
        return None
    four = seq(target(head[1]), 6)
    two = seq(target(head[3]), 10)
    if (len(four) != 6 or len(two) != 10 or
            [i.mnemonic for i in four] != ['mov', 'mov', 'mov', 'or', 'test', 'je'] or
            [i.mnemonic for i in two] != ['mov', 'movzx', 'mov', 'add', 'test', 'je', 'mov', 'movzx', 'mov', 'jmp']):
        return None
    tests = [(head[0], 4), (head[2], 2), (head[4], 1), (four[4], 2), (two[4], 1)]
    lane = isa.reg_info(head[0].operands[0]) if len(head[0].operands) == 2 else None
    if lane is None or lane[1:] != (8, 0):
        return None
    for insn, bit in tests:
        if (len(insn.operands) != 2 or isa.reg_info(insn.operands[0]) != lane or
                not isa.is_int(insn.operands[1]) or isa.parse_int(insn.operands[1]) != bit):
            return None
    exit_address = target(head[5])
    if (target(head[6]) != two[6].addr or target(four[5]) != head[4].addr or
            target(two[5]) != exit_address or target(two[9]) != exit_address or
            four[-1].addr >= two[0].addr or
            positions[four[-1].addr] + 1 != positions[two[0].addr]):
        return None
    offset32 = (offset, 32, 0)
    temporaries = set()
    for group, width, prefix in [(four, 32, 'DWORD'), (two, 16, 'WORD')]:
        move, load, store, update = group[:4]
        if any(len(i.operands) != 2 for i in group[:4]):
            return None
        cursor, value = isa.reg_info(move.operands[0]), isa.reg_info(load.operands[0])
        if (cursor is None or cursor[1:] != (32, 0) or value is None or value[1:] != (32, 0) or
                isa.reg_info(move.operands[1]) != offset32 or
                not load.operands[1].startswith(prefix + ' PTR [') or
                not store.operands[0].startswith(prefix + ' PTR [') or
                isa.parse_mem_terms(load.operands[1]) != (source, cursor[0], 0, 0) or
                isa.parse_mem_terms(store.operands[0]) != (dest, cursor[0], 0, 0) or
                isa.reg_info(store.operands[1]) != (value[0], width, 0) or
                isa.reg_info(update.operands[0]) != offset32 or
                not isa.is_int(update.operands[1]) or isa.parse_int(update.operands[1]) != width // 8):
            return None
        temporaries.update((cursor[0], value[0]))
    move, load, store = two[6:9]
    if any(len(i.operands) != 2 for i in (move, load, store)):
        return None
    value = isa.reg_info(load.operands[0])
    if (isa.reg_info(move.operands[0]) != offset32 or isa.reg_info(move.operands[1]) != offset32 or
            value is None or value[1:] != (32, 0) or
            not load.operands[1].startswith('BYTE PTR [') or not store.operands[0].startswith('BYTE PTR [') or
            isa.parse_mem_terms(load.operands[1]) != (source, offset, 0, 0) or
            isa.parse_mem_terms(store.operands[0]) != (dest, offset, 0, 0) or
            isa.reg_info(store.operands[1]) != (value[0], 8, 0) or
            lane[0] in temporaries | {offset} or
            temporaries & {offset, source, dest}):
        return None
    region = head + four + two
    protected = {i.addr for i in region}
    predecessor = body[positions[four[0].addr] - 1] if positions[four[0].addr] else None
    if (exit_address in protected or predecessor is None or
            predecessor.mnemonic not in ('jmp', 'ret')):
        return None
    allowed = {i.addr for i in region if i.mnemonic.startswith('j')}
    for insn in region:
        if insn.locked or insn.reloc_symbol is not None:
            return None
    for insn in (i for b in bodies for i in b):
        if (insn.mnemonic.startswith('j') or insn.mnemonic == 'call') and insn.addr not in allowed:
            # The loop's own small-count edge is the sole outside entry.
            if target(insn) in protected - {end.addr}:
                return None
        if insn.code_table is not None and any(t in protected for _, t in insn.code_table):
            return None
        if isa.code_address(insn) in protected:
            return None
    return two[0].addr, two[6].addr, lane[0]


def x86_copy_iterator_region(text, zero, index, back, end, offset, maximum=None, cap=None,
                             source=None, dest=None, cursor=None, value=None):
    """Lower the proven eight-byte native copy loop.

    On tracing/raw BPF programs where indexed loads already use
    bpf_probe_read_kernel, a single bpf_probe_read_kernel(dst, done, src)
    models the exact [dst, dst + done) map-value write range without a
    bpf_iter_num_next widening checkpoint or stack iterator frame.
    On SKB/XDP (or non-map destinations), fall back to bpf_for / native loop.
    """
    count = f'__x86_copy_count_{zero.addr:x}'
    position = f'__x86_copy_position_{zero.addr:x}'
    header = f'x86_l_{index.addr:x}:'
    branch = None
    for macro in ('X86_SIM_X86_SUB_JCC', 'X86_SIM_X86_JCC'):
        cand = (f'{macro}(X86_CC_BE, 0x{back.addr:x}, '
                f'0x{index.addr:x}, x86_l_{index.addr:x});')
        if text.count(cand) == 1:
            branch = cand
            break
    if header not in text or branch is None:
        return text
    max_expr = f'(__u32)X86_SIM_L_READ_REG({maximum})' if maximum else count
    use_probe = (source and dest and cursor and value and
                 'X86_SIM_L_DECLARE_SKB(' not in text and
                 'X86_SIM_L_DECLARE_XDP(' not in text)
    if use_probe:
        cap_words = (cap >> 3) if cap is not None else 0x0fffffff
        nr = f'__nr_{zero.addr:x}'
        dn = f'__dn_{zero.addr:x}'
        lo = f'__lo_{zero.addr:x}'
        st = f'__st_{zero.addr:x}'
        dt = f'__dt_{zero.addr:x}'
        ds = f'__ds_{zero.addr:x}'
        cap_clamp = f'\tif ({nr} > {cap_words}U) {nr} = {cap_words}U;\n' if cap is not None else ''
        fast = (
            header + '\n#if defined(__bpf__) || defined(__BPF__)\n'
            '{\n'
            f'\t__u32 {nr} = ({max_expr}) >> 3;\n'
            f'\tX86_SIM_L_BARRIER_VAR({nr});\n'
            + cap_clamp +
            f'\t__u8 {st} = X86_SIM_L_REG_TAG({source});\n'
            f'\t__u8 {dt} = X86_SIM_L_REG_TAG({dest});\n'
            f'\tif ({dt} == X86_SIM_TAG_MAP_VALUE && '
            f'(X86_SIM_L_TAG_KERNEL_MEMORY({st}) || {st} == X86_SIM_TAG_MAP_VALUE)) {{\n'
            f'\t\t__u32 {lo} = {nr} - 1U;\n'
            f'\t\t__asm__ volatile("" : "+r"({lo}) :: "memory");\n'
            f'\t\tif ({lo} < {cap_words}U) {{\n'
            f'\t\t__asm__ volatile("" : "+r"({lo}) :: "memory");\n'
            f'\t\t__u32 {dn} = ({lo} + 1U) << 3;\n'
            f'\t\tvoid *{ds} = X86_SIM_L_REG_VALUE({dest});\n'
            f'\t\tX86_SIM_L_BARRIER_VAR({ds});\n'
            f'\t\tbpf_probe_read_kernel({ds}, {dn}, X86_SIM_L_REG_VALUE({source}));\n'
            f'\t\tX86_SIM_L_WRITE_REG_WIDTH({value}, '
            f'*(const volatile __u64 *)((const __u8 *){ds} + (__u64)({dn} - 8U)), X86_WIDTH_64);\n'
            f'\t\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({offset}, {dn}, X86_WIDTH_32, 0);\n'
            f'\t\tX86_SIM_L_WRITE_REG_WIDTH({cursor}, (__u64){dn} + 8ULL, X86_WIDTH_64);\n'
            f'\t\tX86_SIM_RUN_OP(X86_OP_CMP_REG, {cursor}, {maximum}, X86_WIDTH_64, 0, 0);\n'
            f'\t\tgoto x86_l_{end.addr:x};\n'
            '\t\t}\n'
            '\t}\n'
            '}\n#endif'
        )
        return text.replace(header, fast, 1)
    off_var = f'__x86_copy_off_{zero.addr:x}'
    pos_cap_fb = (cap >> 3) if cap is not None else 0x20000000
    dyn_guard = '' if cap is not None else f'\tif ({off_var} >= ({max_expr})) break;\n'
    opening = (header + '\n#if defined(__bpf__) || defined(__BPF__)\n'
               '{\n' + f'\tint {position};\n'
               f'\tbpf_for({position}, 0, ({max_expr}) >> 3) {{\n'
               f'\tif ((__u32){position} >= {pos_cap_fb}U) break;\n'
               f'\t__u32 {off_var} = (__u32){position} << 3;\n'
               + dyn_guard +
               f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({offset}, '
               f'{off_var}, X86_WIDTH_32, 0);\n#endif')
    closing = ('#if defined(__bpf__) || defined(__BPF__)\n'
               '\t}\n}\n'
               f'goto x86_l_{end.addr:x};\n#else\n\t' + branch + '\n#endif')
    return text.replace(header, opening, 1).replace(branch, closing, 1)


def x86_ku_probe_jns_barriers(text, bodies, *, isa, incoming):
    """Break verifier sign-bit range splitting on x86 kernel-vs-user pointer branches.

    Native x86 tracing programs test bit 63 (`test r64, r64; jns/js` or
    `add r64, imm; jns/js`) to branch between kernel memory dereference and
    bpf_probe_read_user.  When compiled directly to `if rPtr s> -1` / `if rPtr s< 0`,
    the verifier stamps smax=-1 / smin=0 onto the pointer register and its
    aliases, preventing state pruning at the merge point and multiplying
    verifier states exponentially.

    When the tested register carries a SCALAR or STACK tag, materialize the 0/1
    sign flag through a real BPF `&= 1` inline asm so packet_bounds_ir's
    tied_identity pass cannot strip it and LLVM cannot fold it back into a
    signed pointer comparison; for pointer-tagged registers (e.g. MAP_VALUE),
    keep the direct flag branch so LLVM never emits a prohibited pointer shift.
    """
    target_of = lambda i: (i.reloc_target if i.reloc_target is not None
                           else isa.branch_target(i.operands[0]))
    _NON_FLAG_OPS = frozenset(('mov', 'movabs', 'lea', 'movzx', 'movsx', 'movsxd', 'nop', 'endbr64'))

    def _reg64_from_flag_setter(ins):
        m = ins.mnemonic.lower()
        if m == 'test' and len(ins.operands) == 2 and ins.operands[0] == ins.operands[1]:
            ri = isa.reg_info(ins.operands[0])
            if ri and ri[1] == 64:
                return ri[0]
        if m in ('add', 'sub', 'and', 'or', 'xor') and len(ins.operands) == 2:
            ri = isa.reg_info(ins.operands[0])
            if ri and ri[1] == 64:
                return ri[0]
        return None

    def _replace_jcc(src, cc_name, addr, tgt, cond_setup):
        for macro in ('X86_SIM_X86_JCC', 'X86_SIM_X86_SUB_JCC'):
            old = f'{macro}({cc_name}, 0x{addr:x}, 0x{tgt:x}, x86_l_{tgt:x});'
            if old in src:
                jmp = 'X86_SIM_X86_JMP' if macro == 'X86_SIM_X86_JCC' else 'X86_SIM_X86_SUB_JMP'
                rep = (
                    '#if defined(__BPF__)\n'
                    f'\tdo {{ {cond_setup} if (__x86_ku_cond) {{ {jmp}(0x{addr:x}, 0x{tgt:x}, x86_l_{tgt:x}); }} '
                    f'KPROG_C_MEMORY_BARRIER(); }} while (0);\n'
                    '#else\n'
                    f'\t{old}\n'
                    '#endif'
                )
                return src.replace(old, rep, 1), True
        return src, False

    def _has_probe_user(body, start_idx, limit=14):
        for k in range(start_idx, min(len(body), start_idx + limit)):
            ti = body[k]
            if ti.mnemonic.lower() == 'call':
                sym = getattr(ti, 'reloc_symbol', None) or ''
                if sym in ('bpf_probe_read_user', 'bpf_probe_read_user_str', 'bpf_copy_from_user'):
                    return True
                break
            if ti.mnemonic.lower() in ('jmp', 'ret'):
                break
        return False

    def _has_kderef(body, start_idx, reg, limit=14):
        aliases = {reg}
        for k in range(start_idx, min(len(body), start_idx + limit)):
            nxt = body[k]
            m = nxt.mnemonic.lower()
            if m in ('mov', 'movzx', 'movsx', 'movsxd') and len(nxt.operands) == 2:
                if '[' in nxt.operands[1]:
                    base, _, _, _ = isa.parse_mem_terms(nxt.operands[1])
                    if base in aliases:
                        return True
                else:
                    di = isa.reg_info(nxt.operands[0])
                    si = isa.reg_info(nxt.operands[1])
                    if di and si and di[1] == 64 and si[1] == 64 and si[0] in aliases:
                        aliases.add(di[0])
                    elif di:
                        aliases.discard(di[0])
            elif m in ('jmp', 'ret'):
                break
        return False

    _bpf_mask = '__asm__ volatile("%0 &= 1" : "+r"({v}))'

    for body in bodies:
        addr_to_idx = {ins.addr: i for i, ins in enumerate(body)}
        handled = set()
        for idx, insn in enumerate(body):
            if idx in handled:
                continue
            mnem = insn.mnemonic.lower()
            if mnem not in ('jns', 'js') or not insn.operands or not isa.has_direct_branch_target(insn.operands[0]):
                continue
            tgt = target_of(insn)
            tidx = addr_to_idx.get(tgt)
            if tidx is None:
                continue

            # Scan backward over non-flag-setting instructions to find the 64-bit reg tested.
            reg1_eff = None
            clobbered_before = set()
            for b in range(idx - 1, max(-1, idx - 12), -1):
                bi = body[b]
                r = _reg64_from_flag_setter(bi)
                if r is not None:
                    if r not in clobbered_before:
                        reg1_eff = r
                    break
                bm = bi.mnemonic.lower()
                if bm not in _NON_FLAG_OPS:
                    break
                # Only register destinations clobber a register; memory stores (`mov [rsp+..], reg`) do not.
                if bi.operands and '[' not in bi.operands[0]:
                    di = isa.reg_info(bi.operands[0])
                    if di:
                        clobbered_before.add(di[0])

            if reg1_eff is None:
                continue
            reg1_macro = reg1_eff if reg1_eff.startswith('X86_') else f'X86_{reg1_eff.upper()}'
            is_rax = (reg1_macro == 'X86_RAX')

            if mnem == 'jns':
                is_probe = _has_probe_user(body, tidx)
                is_kderef = _has_kderef(body, idx + 1, reg1_eff)
                if not is_probe and not is_kderef and is_rax:
                    continue

                # Check if this jns -> probe_read_user is immediately followed by a
                # redundant `test r64, r64; jns T2` testing the same 64-bit value.
                pair_jns2 = None
                same_reg = False
                if is_probe:
                    test_reg2 = None
                    reg1_aliases = {reg1_eff}
                    for k in range(idx + 1, min(len(body), idx + 6)):
                        nxt = body[k]
                        if nxt.addr in incoming:
                            break
                        m = nxt.mnemonic.lower()
                        if m == 'test' and len(nxt.operands) == 2 and nxt.operands[0] == nxt.operands[1]:
                            ri = isa.reg_info(nxt.operands[0])
                            if ri and ri[1] == 64:
                                test_reg2 = ri[0]
                        elif m == 'jns' and nxt.operands and isa.has_direct_branch_target(nxt.operands[0]):
                            if test_reg2 is not None and target_of(nxt) > nxt.addr:
                                pair_jns2 = k
                                same_reg = (test_reg2 in reg1_aliases)
                            break
                        elif m in ('mov', 'movabs', 'lea'):
                            if nxt.operands and '[' not in nxt.operands[0]:
                                di = isa.reg_info(nxt.operands[0])
                                if di:
                                    dreg = di[0]
                                    si = (isa.reg_info(nxt.operands[1])
                                          if m == 'mov' and len(nxt.operands) == 2 else None)
                                    if si and si[1] == 64 and di[1] == 64 and si[0] in reg1_aliases:
                                        reg1_aliases.add(dreg)
                                    else:
                                        reg1_aliases.discard(dreg)
                        else:
                            break

                if pair_jns2 is not None and same_reg:
                    sf_var = f'__x86_ku_sf_{insn.addr:x}'
                    jns2 = body[pair_jns2]
                    tgt2 = target_of(jns2)
                    for macro1 in ('X86_SIM_X86_JCC', 'X86_SIM_X86_SUB_JCC'):
                        old1 = f'{macro1}(X86_CC_NS, 0x{insn.addr:x}, 0x{tgt:x}, x86_l_{tgt:x});'
                        if old1 in text:
                            jmp1 = 'X86_SIM_X86_JMP' if macro1 == 'X86_SIM_X86_JCC' else 'X86_SIM_X86_SUB_JMP'
                            rep1 = (
                                '#if defined(__BPF__)\n'
                                f'\t__u64 {sf_var} = 1ULL; {{ '
                                f'__u8 __ku_t = X86_SIM_L_REG_TAG({reg1_macro}); '
                                f'if (__ku_t == X86_SIM_TAG_SCALAR || __ku_t == X86_SIM_TAG_STACK) {{ '
                                f'{sf_var} = (__u64)(__x86_sf); '
                                + _bpf_mask.format(v=sf_var) + '; '
                                f'if (!{sf_var}) {{ {jmp1}(0x{insn.addr:x}, 0x{tgt:x}, x86_l_{tgt:x}); }} '
                                f'}} else {{ if (!__x86_sf) {{ {jmp1}(0x{insn.addr:x}, 0x{tgt:x}, x86_l_{tgt:x}); }} }} '
                                f'}} KPROG_C_MEMORY_BARRIER();\n'
                                '#else\n'
                                f'\t{old1}\n'
                                '#endif'
                            )
                            text2, ok2 = _replace_jcc(
                                text.replace(old1, rep1, 1),
                                'X86_CC_NS', jns2.addr, tgt2,
                                f'__u64 __x86_ku_cond = (__u64)(!{sf_var});'
                            )
                            if ok2:
                                text = text2
                                handled.add(pair_jns2)
                            break
                else:
                    for macro1 in ('X86_SIM_X86_JCC', 'X86_SIM_X86_SUB_JCC'):
                        old1 = f'{macro1}(X86_CC_NS, 0x{insn.addr:x}, 0x{tgt:x}, x86_l_{tgt:x});'
                        if old1 in text:
                            jmp1 = 'X86_SIM_X86_JMP' if macro1 == 'X86_SIM_X86_JCC' else 'X86_SIM_X86_SUB_JMP'
                            rep1 = (
                                '#if defined(__BPF__)\n'
                                f'\tdo {{ __u8 __ku_t = X86_SIM_L_REG_TAG({reg1_macro}); '
                                f'if (__ku_t == X86_SIM_TAG_SCALAR || __ku_t == X86_SIM_TAG_STACK) {{ '
                                f'__u64 __x86_ku_cond = (__u64)(!__x86_sf); '
                                + _bpf_mask.format(v='__x86_ku_cond') + '; '
                                f'if (__x86_ku_cond) {{ {jmp1}(0x{insn.addr:x}, 0x{tgt:x}, x86_l_{tgt:x}); }} '
                                f'}} else {{ if (!__x86_sf) {{ {jmp1}(0x{insn.addr:x}, 0x{tgt:x}, x86_l_{tgt:x}); }} }} '
                                f'KPROG_C_MEMORY_BARRIER(); }} while (0);\n'
                                '#else\n'
                                f'\t{old1}\n'
                                '#endif'
                            )
                            text = text.replace(old1, rep1, 1)
                            break
            else:
                # mnem == 'js': jumps on negative (kernel addr), falls through on non-negative (user addr).
                is_probe = _has_probe_user(body, idx + 1)
                is_kderef = _has_kderef(body, tidx, reg1_eff)
                if not is_probe and not is_kderef and is_rax:
                    continue
                for macro1 in ('X86_SIM_X86_JCC', 'X86_SIM_X86_SUB_JCC'):
                    old1 = f'{macro1}(X86_CC_S, 0x{insn.addr:x}, 0x{tgt:x}, x86_l_{tgt:x});'
                    if old1 in text:
                        jmp1 = 'X86_SIM_X86_JMP' if macro1 == 'X86_SIM_X86_JCC' else 'X86_SIM_X86_SUB_JMP'
                        rep1 = (
                            '#if defined(__BPF__)\n'
                            f'\tdo {{ __u8 __ku_t = X86_SIM_L_REG_TAG({reg1_macro}); '
                            f'if (__ku_t == X86_SIM_TAG_SCALAR || __ku_t == X86_SIM_TAG_STACK) {{ '
                            f'__u64 __x86_ku_cond = (__u64)(__x86_sf); '
                            + _bpf_mask.format(v='__x86_ku_cond') + '; '
                            f'if (__x86_ku_cond) {{ {jmp1}(0x{insn.addr:x}, 0x{tgt:x}, x86_l_{tgt:x}); }} '
                            f'}} else {{ if (__x86_sf) {{ {jmp1}(0x{insn.addr:x}, 0x{tgt:x}, x86_l_{tgt:x}); }} }} '
                            f'KPROG_C_MEMORY_BARRIER(); }} while (0);\n'
                            '#else\n'
                            f'\t{old1}\n'
                            '#endif'
                        )
                        text = text.replace(old1, rep1, 1)
                        break
    return text

def x86_copy_offset_induction(text, bodies, *, isa, incoming):
    """Reconstruct the exact offset at an eight-byte copy loop's exit."""
    target = lambda i: (i.reloc_target if i.reloc_target is not None
                        else isa.branch_target(i.operands[0]))
    all_insns_flat = [i for b in bodies for i in b]
    branch_sources = {}
    for other in all_insns_flat:
        if (other.mnemonic.startswith('j') or other.mnemonic == 'call') and other.operands:
            if isa.has_direct_branch_target(other.operands[0]):
                branch_sources.setdefault(target(other), []).append(other.addr)
        if other.code_table is not None:
            for _, t in other.code_table:
                branch_sources.setdefault(t, []).append(other.addr)
        ca = isa.code_address(other)
        if ca is not None:
            branch_sources.setdefault(ca, []).append(other.addr)

    for body in bodies:
        non_nop = [i for i in body if i.mnemonic != 'nop']
        body_pos = {i.addr: idx for idx, i in enumerate(body)}
        for start in range(len(non_nop) - 12):
            window = non_nop[start:start + 13]
            if any(i.addr in incoming for i in body[body_pos[window[0].addr] + 1:body_pos[window[-1].addr]] if i.mnemonic == 'nop'):
                continue
            zero, compare, small, limit, reset, index, load, store, step, ahead, bound, back, end = window
            if [i.mnemonic for i in window[:12]] != [
                    'xor', 'cmp', 'jb', 'mov', 'xor', 'mov', 'mov',
                    'mov', 'lea', 'add', 'cmp', 'jbe']:
                continue
            if (any(len(i.operands) != 2 for i in window[:12]
                    if i not in (small, back)) or
                    any(i.addr in incoming for i in window[1:5] + window[6:12])):
                continue
            offset = isa.reg_info(zero.operands[0])
            count = isa.reg_info(compare.operands[0])
            maximum = isa.reg_info(limit.operands[0])
            cursor = isa.reg_info(index.operands[0])
            value = isa.reg_info(load.operands[0])
            limit_src = isa.reg_info(limit.operands[1])
            if (None in (offset, count, maximum, cursor, value, limit_src) or
                    offset[1:] != (32, 0) or count[1:] != (32, 0) or
                    maximum[1:] != (32, 0) or limit_src[1:] != (32, 0) or
                    cursor[1:] != (64, 0) or value[1:] != (64, 0) or
                    len({offset[0], maximum[0], cursor[0]}) != 3 or
                    count[0] == offset[0] or
                    limit_src[0] == offset[0] or
                    value[0] in {maximum[0], cursor[0]}):
                continue
            effective_count = None
            proven_cap = None
            if limit_src == count:
                effective_count = count
            else:
                # Recognize exact unsigned saturation min(count, C) with C >= 8
                # dominating zero: mov count->limit_src; cmp C, count; jb after; mov C->limit_src
                lo = max(0, start - 24)
                for k in range(start - 4, lo - 1, -1):
                    c_mov, c_cmp, c_jb, c_cap = non_nop[k:k + 4]
                    after = non_nop[k + 4]
                    if [c_mov.mnemonic, c_cmp.mnemonic, c_jb.mnemonic, c_cap.mnemonic] != ['mov', 'cmp', 'jb', 'mov']:
                        continue
                    if (len(c_mov.operands) != 2 or len(c_cmp.operands) != 2 or
                            len(c_cap.operands) != 2 or not c_jb.operands or
                            not isa.has_direct_branch_target(c_jb.operands[0])):
                        continue
                    if (isa.reg_info(c_mov.operands[0]) != limit_src or
                            isa.reg_info(c_mov.operands[1]) != count or
                            isa.reg_info(c_cmp.operands[0]) != count or
                            not isa.is_int(c_cmp.operands[1]) or
                            isa.reg_info(c_cap.operands[0]) != limit_src or
                            not isa.is_int(c_cap.operands[1]) or
                            target(c_jb) != after.addr):
                        continue
                    cap_val = isa.parse_int(c_cmp.operands[1]) & 0xffffffff
                    if cap_val < 8 or (isa.parse_int(c_cap.operands[1]) & 0xffffffff) != cap_val:
                        continue
                    # Ensure straight-line dominance from after..zero and no clobbers
                    mid = non_nop[k + 4:start]
                    if (any(i.addr in incoming for i in (c_cmp, c_jb, c_cap)) or
                            branch_sources.get(after.addr) != [c_jb.addr] or
                            any(i.addr in incoming for i in mid[1:])):
                        continue
                    clobbered = False
                    for mi in mid:
                        if mi.mnemonic in {'call', 'ret', 'jmp'} or mi.effects is None:
                            clobbered = True
                            break
                        w_regs = {r for r, _ in mi.effects.writes}
                        if count[0] in w_regs or limit_src[0] in w_regs:
                            clobbered = True
                            break
                    if not clobbered:
                        effective_count = limit_src
                        proven_cap = cap_val
                        break
            if (effective_count is None or
                    not isa.has_direct_branch_target(small.operands[0]) or
                    not isa.has_direct_branch_target(back.operands[0]) or
                    target(small) != end.addr or target(back) != index.addr or
                    zero.operands[0] != zero.operands[1] or
                    reset.operands != zero.operands or
                    isa.reg_info(index.operands[1]) != (offset[0], 64, 0) or
                    isa.reg_info(step.operands[0]) != (offset[0], 64, 0) or
                    isa.reg_info(ahead.operands[0]) != cursor or
                    isa.reg_info(bound.operands[0]) != cursor or
                    isa.reg_info(bound.operands[1]) != (maximum[0], 64, 0) or
                    not isa.is_int(compare.operands[1]) or
                    isa.parse_int(compare.operands[1]) != 8 or
                    not isa.is_int(ahead.operands[1]) or
                    isa.parse_int(ahead.operands[1]) != 16):
                continue
            if isa.parse_mem_terms(step.operands[1]) != (cursor[0], 'X86_REG_NONE', 0, 8):
                continue
            if (not load.operands[1].startswith('QWORD PTR [') or
                    not store.operands[0].startswith('QWORD PTR [') or
                    isa.reg_info(store.operands[1]) != value):
                continue
            source = isa.parse_mem_terms(load.operands[1])
            dest = isa.parse_mem_terms(store.operands[0])
            written = {offset[0], maximum[0], cursor[0], value[0]}
            if (source[1:] != (offset[0], 0, 0) or
                    dest[1:] != (cursor[0], 0, 0) or
                    source[0] == 'X86_REG_NONE' or dest[0] == 'X86_REG_NONE' or
                    source[0] in written or dest[0] in written):
                continue
            # The uint32 count is zero-extended into maximum. Starting at zero,
            # each iteration copies at k, sets offset=k+8, then tests k+16<=n.
            # The exit value is n&~7 (also zero on the n<8 path). All additions
            # are 64-bit and cannot wrap for a uint32 n. Native flags are kept.
            protected = {i.addr for i in window[1:]}
            extra_entry = False
            for other in (i for b in bodies for i in b):
                if other in (small, back):
                    continue
                if (other.mnemonic.startswith('j') or other.mnemonic == 'call') and other.operands:
                    if isa.has_direct_branch_target(other.operands[0]) and target(other) in protected:
                        extra_entry = True
                if other.code_table is not None and any(t in protected for _, t in other.code_table):
                    extra_entry = True
                if isa.code_address(other) in protected:
                    extra_entry = True
            if extra_entry or any(i.locked or i.reloc_symbol is not None for i in window[:12] if i not in (small, back)):
                continue
            name = f'__x86_copy_count_{zero.addr:x}'
            capture = (f'\n\t;\n\t__u32 {name} = '
                       f'(__u32)X86_SIM_L_READ_REG({effective_count[0]});')
            entry_label = f'x86_l_{zero.addr:x}:'
            exit_label = f'x86_l_{end.addr:x}:'
            if entry_label not in text or exit_label not in text:
                continue
            text = text.replace(entry_label, entry_label + capture, 1)
            restore = (f'\n\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({offset[0]}, '
                       f'{name} & 4294967288U, X86_WIDTH_32, 0);')
            text = text.replace(exit_label, exit_label + restore, 1)
            # Before the latch, k+8 is an aligned uint32: k starts at zero,
            # and each entered iteration has k+8 <= the captured uint32 n.
            # Keep the cursor's following k+16 calculation 64-bit, including
            # its possible 2**32 value at the largest uint32 count.
            narrow = (f'\n\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({offset[0]}, '
                      f'(__u32)X86_SIM_L_READ_REG({offset[0]}) & 4294967288U, '
                      'X86_WIDTH_32, 0);')
            latch_label = f'x86_l_{ahead.addr:x}:'
            text = text.replace(latch_label, latch_label + narrow, 1)
            tail = x86_copy_tail_offset(body, end, offset[0], source[0], dest[0], bodies, isa=isa)
            if tail is not None:
                word_address, address, bits = tail
                # The loop and the complete tail diamond leave this lane
                # unchanged. Capture only the final offset before the loop:
                # the aligned count and the low tail bits are disjoint.
                # Clearing bit 1 recovers the word arm's entry offset.
                if bits in written:
                    continue
                tail_name = f'__x86_copy_tail_{zero.addr:x}'
                capture_tail = (f'\n\t__u32 {tail_name} = '
                                f'({name} & 4294967288U) | '
                                f'((__u32)X86_SIM_L_READ_REG({bits}) & 6U);')
                text = text.replace(entry_label + capture,
                                    entry_label + capture + capture_tail, 1)
                restore_word = (f'\n\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({offset[0]}, '
                                f'{tail_name} & 4294967293U, X86_WIDTH_32, 0);')
                word_label = f'x86_l_{word_address:x}:'
                text = text.replace(word_label, word_label + restore_word, 1)
                restore_tail = (f'\n\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({offset[0]}, '
                                f'{tail_name}, X86_WIDTH_32, 0);')
                label = f'x86_l_{address:x}:'
                text = text.replace(label, label + restore_tail, 1)
            text = x86_copy_iterator_region(text, zero, index, back, end,
                                            offset[0], maximum=maximum[0], cap=proven_cap,
                                            source=source[0], dest=dest[0],
                                            cursor=cursor[0], value=value[0])
        for start in range(len(non_nop) - 12):
            window = non_nop[start:start + 13]
            if any(i.addr in incoming for i in body[body_pos[window[0].addr] + 1:body_pos[window[-1].addr]] if i.mnemonic == 'nop'):
                continue
            zero, compare, small, reset, index, load, store, step, ahead, bound, reload_, back, end = window
            if [i.mnemonic for i in window[:12]] != [
                    'xor', 'cmp', 'jb', 'xor', 'mov', 'mov', 'mov',
                    'lea', 'add', 'cmp', 'mov', 'jbe']:
                continue
            if (any(len(i.operands) != 2 for i in window[:12]
                    if i not in (small, back)) or
                    any(i.addr in incoming for i in window[1:4] + window[5:12])):
                continue
            offset = isa.reg_info(zero.operands[0])
            count = isa.reg_info(compare.operands[0])
            # The count may also be one fixed DWORD stack slot, read by both
            # compares. The loop writes no register used in its address.
            count_slot = None
            if (count is None and compare.operands[0].startswith('DWORD PTR [') and
                    bound.operands[1] == compare.operands[0]):
                slot = isa.parse_mem_terms(compare.operands[0])
                if slot[0] == 'X86_RSP' and slot[1] == 'X86_REG_NONE':
                    count_slot = slot[3]
                    count = ('X86_RSP', 32, 0)
            cur = isa.reg_info(reset.operands[0])
            value = isa.reg_info(load.operands[0])
            if (None in (offset, count, cur, value) or
                    offset[1:] != (32, 0) or count[1:] != (32, 0) or
                    cur[1:] != (32, 0) or value[1:] != (64, 0) or
                    len({offset[0], count[0], cur[0]}) != 3 or
                    value[0] in {count[0], cur[0], offset[0]}):
                continue
            if (not isa.has_direct_branch_target(small.operands[0]) or
                    not isa.has_direct_branch_target(back.operands[0]) or
                    target(small) != end.addr or target(back) != index.addr or
                    zero.operands[0] != zero.operands[1] or
                    reset.operands[0] != reset.operands[1] or
                    isa.reg_info(index.operands[0]) != offset or
                    isa.reg_info(index.operands[1]) != cur or
                    isa.reg_info(step.operands[0]) != offset or
                    isa.reg_info(ahead.operands[0]) != cur or
                    isa.reg_info(bound.operands[0]) != cur or
                    (count_slot is None and isa.reg_info(bound.operands[1]) != count) or
                    isa.reg_info(reload_.operands[0]) != cur or
                    isa.reg_info(reload_.operands[1]) != offset or
                    not isa.is_int(compare.operands[1]) or
                    isa.parse_int(compare.operands[1]) != 8 or
                    not isa.is_int(ahead.operands[1]) or
                    isa.parse_int(ahead.operands[1]) != 16):
                continue
            if isa.parse_mem_terms(step.operands[1]) != (cur[0], 'X86_REG_NONE', 0, 8):
                continue
            if (not load.operands[1].startswith('QWORD PTR [') or
                    not store.operands[0].startswith('QWORD PTR [') or
                    isa.reg_info(store.operands[1]) != value):
                continue
            source = isa.parse_mem_terms(load.operands[1])
            dest = isa.parse_mem_terms(store.operands[0])
            written = {offset[0], cur[0], value[0]}
            if (source[1:] != (offset[0], 0, 0) or
                    dest[1:] != (offset[0], 0, 0) or
                    source[0] == 'X86_REG_NONE' or dest[0] == 'X86_REG_NONE' or
                    source[0] in written or dest[0] in written or
                    (count_slot is not None and 'X86_RSP' in (source[0], dest[0]))):
                continue
            protected = {i.addr for i in window[1:]}
            if any(any(src_a not in (small.addr, back.addr) for src_a in branch_sources.get(addr, ())) for addr in protected):
                continue
            if any(i.locked or i.reloc_symbol is not None for i in window[:12] if i not in (small, back)):
                continue
            name = f'__x86_copy_count_{zero.addr:x}'
            entry_label = f'x86_l_{zero.addr:x}:'
            exit_label = f'x86_l_{end.addr:x}:'
            header = f'x86_l_{index.addr:x}:'
            branch = None
            for macro in ('X86_SIM_X86_SUB_JCC', 'X86_SIM_X86_JCC'):
                cand = (f'{macro}(X86_CC_BE, 0x{back.addr:x}, '
                        f'0x{index.addr:x}, x86_l_{index.addr:x});')
                if text.count(cand) == 1:
                    branch = cand
                    break
            if entry_label not in text or exit_label not in text or header not in text or branch is None:
                continue
            hi = text.index(header) + len(header)
            bi = text.index(branch)
            if bi <= hi:
                continue
            body_txt = text[hi:bi]
            # Strip internal x86_l_ labels in the duplicated bpf_for fast-path body
            # (verified no external jumps target any label in protected).
            clean_body = re.sub(r'^x86_l_[0-9a-f]+:\n?', '', body_txt, flags=re.M)
            # A stack-slot count is read by the native 32-bit stack load into
            # the offset register, which the entry XOR then clears. The exit
            # restores hold only while the slot is unchanged: a map-value
            # destination cannot alias the stack.
            exact = ''
            if count_slot is None:
                capture = (f'\n\t;\n\t__u32 {name} = '
                           f'(__u32)X86_SIM_L_READ_REG({count[0]});')
                count_compare = f'X86_SIM_RUN_OP(X86_OP_CMP_REG, {cur[0]}, {count[0]}, X86_WIDTH_32, 0, 0);'
            else:
                capture = (f'\n\t;\n\tX86_SIM_RUN_OP(X86_OP_MOV_LOAD, {offset[0]}, X86_RSP, X86_WIDTH_32, '
                           f'X86_MEM_AUX(X86_REG_NONE, 0), {count_slot}ULL);'
                           f'\n\t__u32 {name} = (__u32)X86_SIM_L_READ_REG({offset[0]});')
                count_compare = (f'X86_SIM_RUN_OP(X86_OP_CMP_REG_MEM, {cur[0]}, X86_RSP, X86_WIDTH_32, '
                                 f'X86_MEM_AUX_FULL(X86_REG_NONE, 0, X86_WIDTH_32), {count_slot}ULL);')
                exact = f' && X86_SIM_L_REG_TAG({dest[0]}) == X86_SIM_TAG_MAP_VALUE'
                # The native JB tests the same slot with nothing stored in
                # between; take its branch on the captured count as well, so
                # the checker keeps count >= 8 on the loop path.
                small_label = f'x86_l_{small.addr:x}:'
                if text.count(small_label) != 1:
                    continue
                text = text.replace(small_label, small_label +
                                    f'\n\tif ({name} < 8U) goto x86_l_{end.addr:x};', 1)
            use_probe = ('X86_SIM_L_DECLARE_SKB(' not in text and
                         'X86_SIM_L_DECLARE_XDP(' not in text)
            text = text.replace(entry_label, entry_label + capture, 1)
            if not (use_probe and count_slot is not None):
                restore = (f'\n\tif ({name} <= 0xffffffefU{exact}) '
                           f'X86_SIM_L_WRITE_REG_WIDTH_SHIFT({offset[0]}, '
                           f'{name} & 4294967288U, X86_WIDTH_32, 0);')
                text = text.replace(exit_label, exit_label + restore, 1)
                tail = x86_copy_tail_offset(body, end, offset[0], source[0], dest[0], bodies, isa=isa)
                if tail is not None:
                    word_address, address, bits = tail
                    if bits not in written:
                        tail_name = f'__x86_copy_tail_{zero.addr:x}'
                        capture_tail = (f'\n\t__u32 {tail_name} = '
                                        f'({name} & 4294967288U) | '
                                        f'((__u32)X86_SIM_L_READ_REG({bits}) & 6U);')
                        text = text.replace(entry_label + capture,
                                            entry_label + capture + capture_tail, 1)
                        restore_word = (f'\n\tif ({name} <= 0xffffffefU{exact}) '
                                        f'X86_SIM_L_WRITE_REG_WIDTH_SHIFT({offset[0]}, '
                                        f'{tail_name} & 4294967293U, X86_WIDTH_32, 0);')
                        text = text.replace(f'x86_l_{word_address:x}:',
                                            f'x86_l_{word_address:x}:' + restore_word, 1)
                        restore_tail = (f'\n\tif ({name} <= 0xffffffefU{exact}) '
                                        f'X86_SIM_L_WRITE_REG_WIDTH_SHIFT({offset[0]}, '
                                        f'{tail_name}, X86_WIDTH_32, 0);')
                        text = text.replace(f'x86_l_{address:x}:',
                                            f'x86_l_{address:x}:' + restore_tail, 1)
            if use_probe:
                nr = f'__nr_{zero.addr:x}'
                dn = f'__dn_{zero.addr:x}'
                lo = f'__lo_{zero.addr:x}'
                st = f'__st_{zero.addr:x}'
                dt = f'__dt_{zero.addr:x}'
                ds = f'__ds_{zero.addr:x}'
                fast_block = (
                    header + '\n#if defined(__bpf__) || defined(__BPF__)\n'
                    f'if ({name} <= 0xffffffefU) {{\n'
                    f'\t__u32 {nr} = {name} >> 3;\n'
                    f'\tX86_SIM_L_BARRIER_VAR({nr});\n'
                    f'\t__u8 {st} = X86_SIM_L_REG_TAG({source[0]});\n'
                    f'\t__u8 {dt} = X86_SIM_L_REG_TAG({dest[0]});\n'
                    f'\tif ({dt} == X86_SIM_TAG_MAP_VALUE && '
                    f'(X86_SIM_L_TAG_KERNEL_MEMORY({st}) || {st} == X86_SIM_TAG_MAP_VALUE)) {{\n'
                    f'\t\t__u32 {lo} = {nr} - 1U;\n'
                    f'\t\t__asm__ volatile("" : "+r"({lo}) :: "memory");\n'
                    f'\t\tif ({lo} < 0x0fffffffU) {{\n'
                    f'\t\t__asm__ volatile("" : "+r"({lo}) :: "memory");\n'
                    f'\t\t__u32 {dn} = ({lo} + 1U) << 3;\n'
                    f'\t\tvoid *{ds} = X86_SIM_L_REG_VALUE({dest[0]});\n'
                    f'\t\tX86_SIM_L_BARRIER_VAR({ds});\n'
                    f'\t\tbpf_probe_read_kernel({ds}, {dn}, X86_SIM_L_REG_VALUE({source[0]}));\n'
                    f'\t\tX86_SIM_L_WRITE_REG_WIDTH({value[0]}, '
                    f'*(const volatile __u64 *)((const __u8 *){ds} + (__u64)({dn} - 8U)), X86_WIDTH_64);\n'
                    f'\t\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({offset[0]}, {dn}, X86_WIDTH_32, 0);\n'
                    f'\t\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({cur[0]}, {dn} + 8U, X86_WIDTH_32, 0);\n'
                    f'\t\t{count_compare}\n'
                    f'\t\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({cur[0]}, {dn}, X86_WIDTH_32, 0);\n'
                    f'\t\tgoto x86_l_{end.addr:x};\n'
                    '\t\t}\n'
                    '\t}\n'
                    '}\n#endif'
                )
                text = text.replace(header, fast_block, 1)
            else:
                position = f'__x86_copy_position_{zero.addr:x}'
                off_var = f'__x86_copy_off_{zero.addr:x}'
                fast_block = (
                    header + '\n#if defined(__bpf__) || defined(__BPF__)\n'
                    f'if ({name} <= 0xffffffefU) {{\n'
                    f'\tint {position};\n'
                    f'\tbpf_for({position}, 0, {name} >> 3) {{\n'
                    f'\tif ((__u32){position} >= 0x1ffffffeU) break;\n'
                    f'\t__u32 {off_var} = (__u32){position} << 3;\n'
                    f'\tif ({off_var} >= {name}) break;\n'
                    f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({cur[0]}, {off_var}, X86_WIDTH_32, 0);\n'
                    + clean_body +
                    '\t}\n'
                    f'\tgoto x86_l_{end.addr:x};\n'
                    '}\n#endif'
                )
                text = text.replace(header, fast_block, 1)
    return text


def x86_dead_rdi_joins(bodies, *, isa, register="X86_RDI", min_preds=2):
    """Find joins where the selected register has no future native read.

    Internal returns reach every recorded caller. Unknown calls observe the register;
    the argument-free pid/tgid helper overwrites it under the existing helper
    clobber contract, and BPF helpers / libc mem ops never read non-argument
    caller-saved registers (RAX, R9, R10, R11) and always overwrite them.
    Outer returns keep the complete register state live.
    """
    bodies = [body for body in bodies if body]
    instructions = {i.addr: i for body in bodies for i in body}
    entries = {body[0].addr for body in bodies}
    owner = {i.addr: body[0].addr for body in bodies for i in body}
    returns = {entry: set() for entry in entries}

    def target(i):
        if i.reloc_target is not None:
            return i.reloc_target
        if i.mnemonic == 'call' and i.reloc_symbol is not None:
            # The displacement printed for an external relocation is not an
            # internal destination, even if it coincides with a local entry.
            return None
        if i.operands and isa.has_direct_branch_target(i.operands[0]):
            return isa.branch_target(i.operands[0])
        return None

    for i in instructions.values():
        if i.mnemonic == 'call' and target(i) in entries:
            returns[target(i)].add(i.end_addr)
    non_arg_caller_saved = {'X86_RAX', 'X86_R9', 'X86_R10', 'X86_R11'}
    edges, reads, writes, predecessors = {}, {}, {}, {}
    for i in instructions.values():
        if i.effects is None:
            return []
        reads[i.addr] = any(r == register and mask for r, mask in i.effects.reads)
        writes[i.addr] = any(r == register and mask == (1 << 64) - 1
                             for r, mask in i.effects.writes)
        successors = [i.end_addr]
        if i.mnemonic == 'ret':
            successors = sorted(returns[owner[i.addr]])
            if not successors:
                reads[i.addr] = True
        elif i.mnemonic == 'call':
            destination = target(i)
            if destination in entries:
                successors = [destination]
            elif i.reloc_symbol == 'bpf_get_current_pid_tgid':
                writes[i.addr] = True
            elif (i.reloc_symbol is not None and
                  (i.reloc_symbol.startswith('bpf_') or i.reloc_symbol in {'memset', 'memcpy'}) and
                  register in non_arg_caller_saved):
                writes[i.addr] = True
            else:
                reads[i.addr] = True
        elif i.mnemonic.startswith('j'):
            if i.mnemonic == 'jmp' and i.code_table is not None:
                tbl = sorted({t for _, t in i.code_table})
                if not tbl or any(t not in instructions for t in tbl):
                    return []
                successors = tbl
            else:
                destination = target(i)
                if destination not in instructions:
                    # A computed or external transfer needs a separate CFG proof.
                    return []
                successors = [destination] + ([] if i.mnemonic == 'jmp' else successors)
        if any(a not in instructions for a in successors):
            reads[i.addr] = True
        edges[i.addr] = [a for a in successors if a in instructions]
        for a in edges[i.addr]:
            predecessors.setdefault(a, set()).add(i.addr)
    live = {a for a, used in reads.items() if used}
    pending = deque(live)
    while pending:
        for a in predecessors.get(pending.popleft(), ()):
            if a not in live and not writes[a]:
                live.add(a)
                pending.append(a)
    return sorted(a for a in instructions
                  if len(predecessors.get(a, ())) >= min_preds and a not in live)


def _x86_rodata_table_loads(text, bodies, *, isa, rodata_blobs):
    """Materialize indexed 32-bit loads from small immutable .rodata tables."""
    if not rodata_blobs:
        return text
    import struct
    tables = {}
    for sym, blob in rodata_blobs.items():
        if not isinstance(blob, (bytes, bytearray)):
            continue
        if len(blob) < 4 or len(blob) % 4 != 0 or len(blob) > 256:
            continue
        entries = struct.unpack(f"<{len(blob) // 4}I", blob)
        if len(entries) > 64:
            continue
        nonzero = sorted({v for v in entries if v != 0})
        if not nonzero or len(nonzero) > 8:
            continue
        tables[sym] = (entries, nonzero)
    if not tables:
        return text

    caller_saved = {
        'X86_RAX', 'X86_RCX', 'X86_RDX', 'X86_RSI', 'X86_RDI',
        'X86_R8', 'X86_R9', 'X86_R10', 'X86_R11',
    }
    uncond_jumps = {'jmp', 'ret', 'ud2'}
    no_write_ops = {'cmp', 'test', 'bt', 'nop', 'endbr64', 'push'}

    for body in bodies:
        if not body:
            continue
        addr_to_idx = {ins.addr: idx for idx, ins in enumerate(body)}
        preds = {idx: [] for idx in range(len(body))}
        for idx, ins in enumerate(body):
            mn = ins.mnemonic
            if mn not in uncond_jumps and idx + 1 < len(body):
                preds[idx + 1].append(idx)
            if (mn.startswith('j') or mn == 'jmp') and ins.operands and isa.has_direct_branch_target(ins.operands[0]):
                tgt = ins.reloc_target if ins.reloc_target is not None else isa.branch_target(ins.operands[0])
                if tgt in addr_to_idx:
                    preds[addr_to_idx[tgt]].append(idx)
            if ins.code_table is not None:
                for _, tgt in ins.code_table:
                    if tgt in addr_to_idx:
                        preds[addr_to_idx[tgt]].append(idx)

        in_state = [None] * len(body)
        out_state = [None] * len(body)
        changed = True
        while changed:
            changed = False
            for idx, ins in enumerate(body):
                if idx == 0:
                    st = {}
                else:
                    p_outs = [out_state[p] for p in preds[idx] if out_state[p] is not None]
                    if not p_outs:
                        continue
                    st = dict(p_outs[0])
                    for po in p_outs[1:]:
                        st = {r: k for r, k in st.items() if po.get(r) == k}
                if in_state[idx] == st and out_state[idx] is not None:
                    continue
                in_state[idx] = dict(st)
                nxt = dict(st)
                mn = ins.mnemonic
                if mn == 'lea' and len(ins.operands) == 2 and ins.reloc_symbol in tables:
                    dst = isa.reg_info(ins.operands[0])
                    if dst is not None and dst[1:] == (64, 0):
                        nxt[dst[0]] = ins.reloc_symbol
                    elif dst is not None:
                        nxt.pop(dst[0], None)
                elif mn == 'mov' and len(ins.operands) == 2:
                    dst = isa.reg_info(ins.operands[0])
                    src = isa.reg_info(ins.operands[1])
                    if dst is not None:
                        if dst[1:] == (64, 0) and src is not None and src[1:] == (64, 0) and src[0] in nxt:
                            nxt[dst[0]] = nxt[src[0]]
                        else:
                            nxt.pop(dst[0], None)
                elif mn == 'call':
                    for r in caller_saved:
                        nxt.pop(r, None)
                elif mn not in no_write_ops and not mn.startswith('j') and ins.operands:
                    dst = isa.reg_info(ins.operands[0])
                    if dst is not None:
                        nxt.pop(dst[0], None)
                    if mn in {'xchg'} and len(ins.operands) == 2:
                        src = isa.reg_info(ins.operands[1])
                        if src is not None:
                            nxt.pop(src[0], None)
                    if mn in {'mul', 'imul', 'div', 'idiv', 'cdq', 'cqo'}:
                        nxt.pop('X86_RAX', None)
                        nxt.pop('X86_RDX', None)
                if out_state[idx] != nxt:
                    out_state[idx] = nxt
                    changed = True

        for idx, ins in enumerate(body):
            st = in_state[idx]
            if not st or ins.mnemonic != 'mov' or len(ins.operands) != 2 or ins.reloc_symbol is not None:
                continue
            dst = isa.reg_info(ins.operands[0])
            if dst is None or dst[1:] != (32, 0):
                continue
            src_op = ins.operands[1]
            if '[' not in src_op or 'DWORD PTR' not in src_op:
                continue
            try:
                base, index, scale, offset = isa.parse_mem_terms(src_op)
            except Exception:
                continue
            if base not in st or index == 'X86_REG_NONE' or scale != 2 or offset != 0:
                continue
            entries, nonzero = tables[st[base]]
            count = len(entries)
            orig_stmt = (
                f'X86_SIM_RUN_OP(X86_OP_MOV_LOAD, {dst[0]}, {base}, '
                f'X86_WIDTH_32, X86_MEM_AUX({index}, 2), 0ULL);'
            )
            anchor = f'x86_l_{ins.addr:x}:'
            pos = text.find(anchor)
            if pos < 0:
                continue
            next_lbl = text.find('\nx86_l_', pos + len(anchor))
            end_pos = next_lbl if next_lbl >= 0 else len(text)
            chunk = text[pos:end_pos]
            if orig_stmt not in chunk:
                continue
            disp_lines = [
                '{',
                f'\t\t__u64 __x86_ro_idx = X86_SIM_L_READ_REG({index});',
                f'\t\tif (__x86_ro_idx < {count}ULL) {{',
                '\t\t\t__u64 __x86_ro_bit = 1ULL << (__u32)__x86_ro_idx;',
                '\t\t\t__u32 __x86_ro_val = 0U;',
            ]
            for val in nonzero:
                mask = 0
                for j, e in enumerate(entries):
                    if e == val:
                        mask |= (1 << j)
                disp_lines.append(f'\t\t\tif (__x86_ro_bit & 0x{mask:x}ULL) __x86_ro_val = {val}U;')
            disp_lines.extend([
                f'\t\t\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({dst[0]}, __x86_ro_val, X86_WIDTH_32, 0);',
                '\t\t} else {',
                f'\t\t\t{orig_stmt}',
                '\t\t}',
                '\t}',
            ])
            repl = '\n'.join(disp_lines)
            new_chunk = chunk.replace(orig_stmt, repl, 1)
            text = text[:pos] + new_chunk + text[end_pos:]
    return text



def _x86_collect_branch_sources(bodies, *, isa):
    target = lambda i: (i.reloc_target if i.reloc_target is not None
                        else isa.branch_target(i.operands[0]))
    sources = {}
    for b in bodies:
        for ins in b:
            if (ins.mnemonic.startswith('j') or ins.mnemonic == 'call') and ins.operands:
                if ins.reloc_symbol is None and isa.has_direct_branch_target(ins.operands[0]):
                    sources.setdefault(target(ins), []).append((b, ins))
            if ins.code_table is not None:
                for _, t in ins.code_table:
                    sources.setdefault(t, []).append((b, ins))
            ca = isa.code_address(ins)
            if ca is not None:
                sources.setdefault(ca, []).append((b, ins))
    return sources


def _x86_writes_reg(ins, reg_const, *, isa):
    """Conservative check whether ins writes architectural register reg_const."""
    m = ins.mnemonic
    if m in ('nop', 'cmp', 'test', 'jmp', 'ret', 'ud2') or m.startswith('j'):
        return False
    if m == 'call':
        return reg_const in {'X86_RAX', 'X86_RCX', 'X86_RDX', 'X86_RSI',
                             'X86_RDI', 'X86_R8', 'X86_R9', 'X86_R10', 'X86_R11'}
    if m in ('mul', 'imul', 'div', 'idiv') and len(ins.operands) == 1:
        return reg_const in {'X86_RAX', 'X86_RDX'}
    if m in ('cdq', 'cqo', 'cwd'):
        return reg_const == 'X86_RDX'
    if m in ('cbw', 'cwde', 'cdqe'):
        return reg_const == 'X86_RAX'
    if m in ('push', 'pop'):
        if reg_const == 'X86_RSP':
            return True
        if m == 'pop' and ins.operands:
            ri = isa.reg_info(ins.operands[0])
            return ri is not None and ri[0] == reg_const
        return False
    if m == 'xchg':
        return any((isa.reg_info(op) or (None,))[0] == reg_const for op in ins.operands)
    if ins.operands:
        ri = isa.reg_info(ins.operands[0])
        if ri is not None and ri[0] == reg_const:
            return True
    return False


def _x86_reads_reg(ins, reg_const, *, isa):
    """Conservative check whether ins reads architectural register reg_const."""
    m = ins.mnemonic
    if m in ('nop', 'jmp', 'ud2'):
        return False
    if m == 'ret':
        return reg_const in {'X86_RAX', 'X86_RDX', 'X86_RBX', 'X86_RBP',
                             'X86_R12', 'X86_R13', 'X86_R14', 'X86_R15', 'X86_RSP'}
    if m == 'call':
        return reg_const in {'X86_RDI', 'X86_RSI', 'X86_RDX', 'X86_RCX',
                             'X86_R8', 'X86_R9', 'X86_RAX', 'X86_RSP'}
    if m == 'xor' and len(ins.operands) == 2 and ins.operands[0] == ins.operands[1]:
        return False
    for idx, op in enumerate(ins.operands):
        ri = isa.reg_info(op)
        if ri is not None:
            if ri[0] == reg_const:
                if idx == 0 and (m in ('mov', 'movzx', 'movsx', 'movsxd', 'lea', 'pop') or m.startswith('set')):
                    if ri[1] < 32:
                        return True
                    continue
                return True
        elif '[' in op:
            base, index, _, _ = isa.parse_mem_terms(op)
            if base == reg_const or index == reg_const:
                return True
    return False


def _x86_reg_dead_at(body, start_idx, reg_const, *, isa):
    """Return True if reg_const is provably overwritten or returned-dead on all paths from start_idx."""
    target = lambda i: (i.reloc_target if i.reloc_target is not None
                        else isa.branch_target(i.operands[0]))
    addr_to_idx = {ins.addr: idx for idx, ins in enumerate(body)}
    work = [start_idx]
    seen = set()
    while work:
        idx = work.pop()
        if idx in seen:
            continue
        seen.add(idx)
        if idx >= len(body):
            return False
        ins = body[idx]
        if ins.mnemonic == 'ret':
            if reg_const in {'X86_RAX', 'X86_RBX', 'X86_RBP', 'X86_R12',
                             'X86_R13', 'X86_R14', 'X86_R15', 'X86_RSP'}:
                return False
            continue
        if ins.mnemonic == 'call':
            if ins.reloc_symbol is not None:
                if ins.reloc_symbol in ('bpf_map_lookup_elem', 'bpf_map_delete_elem'):
                    if reg_const in {'X86_RDI', 'X86_RSI'}:
                        return False
                    if reg_const in {'X86_RAX', 'X86_RCX', 'X86_RDX', 'X86_R8', 'X86_R9', 'X86_R10', 'X86_R11'}:
                        continue
                    work.append(idx + 1)
                    continue
                return False
            return False
        if _x86_reads_reg(ins, reg_const, isa=isa):
            return False
        if ins.mnemonic in ('mov', 'movzx', 'movsx', 'movsxd', 'lea', 'xor') and ins.operands:
            ri = isa.reg_info(ins.operands[0])
            if ri is not None and ri[0] == reg_const and ri[1] >= 32:
                if ins.mnemonic != 'xor' or (len(ins.operands) == 2 and ins.operands[0] == ins.operands[1]):
                    continue
        if ins.mnemonic == 'jmp':
            if ins.reloc_symbol is not None or not ins.operands or not isa.has_direct_branch_target(ins.operands[0]):
                return False
            t = target(ins)
            if t not in addr_to_idx:
                return False
            work.append(addr_to_idx[t])
        elif ins.mnemonic.startswith('j'):
            if ins.reloc_symbol is not None or not ins.operands or not isa.has_direct_branch_target(ins.operands[0]):
                return False
            t = target(ins)
            if t not in addr_to_idx:
                return False
            work.append(addr_to_idx[t])
            work.append(idx + 1)
        else:
            work.append(idx + 1)
    return True


def _x86_find_jcc_stmt(text, cc_name, cur_addr, tgt_addr):
    for macro in ('X86_SIM_X86_SUB_JCC', 'X86_SIM_X86_JCC'):
        cand = f'{macro}({cc_name}, 0x{cur_addr:x}, 0x{tgt_addr:x}, x86_l_{tgt_addr:x});'
        if text.count(cand) == 1:
            return cand
    return None


def _x86_find_jmp_stmt(text, cur_addr, tgt_addr):
    for macro in ('X86_SIM_X86_SUB_JMP', 'X86_SIM_X86_JMP'):
        cand = f'{macro}(0x{cur_addr:x}, 0x{tgt_addr:x}, x86_l_{tgt_addr:x});'
        if text.count(cand) == 1:
            return cand
    return None


def _x86_bounded_guard_inner_loops(text, bodies, *, isa, branch_sources, skip_ranges=()):
    """Lower zero-initialized inner loops guarded by cmp $M, ctr (ja/jbe) with step +1."""
    target = lambda i: (i.reloc_target if i.reloc_target is not None
                        else isa.branch_target(i.operands[0]))
    for body in bodies:
        addr_to_idx = {ins.addr: idx for idx, ins in enumerate(body)}
        non_nop = [idx for idx, ins in enumerate(body) if ins.mnemonic != 'nop']
        for pos in range(len(non_nop) - 3):
            init_idx = non_nop[pos]
            hdr_idx = non_nop[pos + 1]
            init = body[init_idx]
            hdr = body[hdr_idx]
            if (init.mnemonic != 'xor' or len(init.operands) != 2 or
                    init.operands[0] != init.operands[1]):
                continue
            ctr = isa.reg_info(init.operands[0])
            if ctr is None or ctr[1:] != (32, 0):
                continue
            ctr_reg = ctr[0]
            hdr_srcs = branch_sources.get(hdr.addr, [])
            if len(hdr_srcs) != 1 or hdr_srcs[0][0] is not body:
                continue
            back = hdr_srcs[0][1]
            if back.mnemonic not in isa.CC_AUX or back.reloc_symbol is not None:
                continue
            back_idx = addr_to_idx[back.addr]
            if back_idx <= hdr_idx:
                continue
            if any(bid == id(body) and lo <= hdr_idx and back_idx <= hi for bid, lo, hi in skip_ranges):
                continue
            ext_in = False
            for k in range(hdr_idx + 1, back_idx + 1):
                for sb, sins in branch_sources.get(body[k].addr, []):
                    if sb is not body or not (hdr_idx <= addr_to_idx[sins.addr] <= back_idx):
                        ext_in = True
                        break
                if ext_in:
                    break
            if ext_in:
                continue
            ctr_writes = [k for k in range(hdr_idx, back_idx + 1)
                          if _x86_writes_reg(body[k], ctr_reg, isa=isa)]
            if len(ctr_writes) != 1:
                continue
            w_idx = ctr_writes[0]
            w_ins = body[w_idx]
            step_ok = False
            if w_ins.mnemonic == 'inc' and len(w_ins.operands) == 1:
                ri = isa.reg_info(w_ins.operands[0])
                if ri == (ctr_reg, 64, 0):
                    step_ok = True
            elif w_ins.mnemonic == 'add' and len(w_ins.operands) == 2:
                ri = isa.reg_info(w_ins.operands[0])
                if ri == (ctr_reg, 64, 0) and isa.is_int(w_ins.operands[1]) and isa.parse_int(w_ins.operands[1]) == 1:
                    step_ok = True
            elif w_ins.mnemonic == 'mov' and len(w_ins.operands) == 2:
                dst_ri = isa.reg_info(w_ins.operands[0])
                src_ri = isa.reg_info(w_ins.operands[1])
                if dst_ri == (ctr_reg, 64, 0) and src_ri is not None and src_ri[1:] == (64, 0) and src_ri[0] != ctr_reg:
                    for bk in range(w_idx - 1, hdr_idx - 1, -1):
                        if body[bk].addr in branch_sources:
                            break
                        if _x86_writes_reg(body[bk], src_ri[0], isa=isa):
                            if body[bk].mnemonic == 'lea' and len(body[bk].operands) == 2:
                                ldst = isa.reg_info(body[bk].operands[0])
                                b_r, i_r, sc, off = isa.parse_mem_terms(body[bk].operands[1])
                                if ldst == src_ri and b_r == ctr_reg and i_r == 'X86_REG_NONE' and off == 1:
                                    step_ok = True
                            break
            if not step_ok:
                continue
            guard_edges = {}
            bound_vals = set()
            for k in range(hdr_idx, back_idx):
                ins = body[k]
                if (ins.mnemonic == 'cmp' and len(ins.operands) == 2 and
                        isa.reg_info(ins.operands[0]) == (ctr_reg, 64, 0) and
                        isa.is_int(ins.operands[1]) and k + 1 <= back_idx):
                    M = isa.parse_int(ins.operands[1])
                    br = body[k + 1]
                    if not (1 <= M <= 4096) or br.reloc_symbol is not None or not br.operands or not isa.has_direct_branch_target(br.operands[0]):
                        continue
                    bt = target(br)
                    bt_in = (bt in addr_to_idx and hdr_idx <= addr_to_idx[bt] <= back_idx)
                    if br.mnemonic == 'ja' and not bt_in:
                        guard_edges[k + 1] = (M, k + 2)
                        bound_vals.add(M)
                    elif br.mnemonic == 'jbe' and bt_in:
                        if k + 2 <= back_idx and body[k + 2].mnemonic == 'jmp' and body[k + 2].reloc_symbol is None and isa.has_direct_branch_target(body[k + 2].operands[0]):
                            ft = target(body[k + 2])
                            if not (ft in addr_to_idx and hdr_idx <= addr_to_idx[ft] <= back_idx):
                                guard_edges[k + 1] = (M, addr_to_idx[bt])
                                bound_vals.add(M)
            if len(bound_vals) != 1:
                continue
            M = next(iter(bound_vals))

            def _can_reach(start, goal, blocked_nodes, blocked_edges):
                stk = [start]
                vis = set()
                while stk:
                    u = stk.pop()
                    if u == goal:
                        return True
                    if u in vis or u in blocked_nodes or not (hdr_idx <= u <= back_idx):
                        continue
                    vis.add(u)
                    ins = body[u]
                    if ins.mnemonic == 'ret':
                        continue
                    if ins.mnemonic == 'jmp':
                        if ins.reloc_symbol is None and ins.operands and isa.has_direct_branch_target(ins.operands[0]):
                            t = target(ins)
                            if t in addr_to_idx:
                                v = addr_to_idx[t]
                                if (u, v) not in blocked_edges:
                                    stk.append(v)
                    elif ins.mnemonic.startswith('j'):
                        if ins.reloc_symbol is None and ins.operands and isa.has_direct_branch_target(ins.operands[0]):
                            t = target(ins)
                            if t in addr_to_idx:
                                v = addr_to_idx[t]
                                if (u, v) not in blocked_edges:
                                    stk.append(v)
                        if (u, u + 1) not in blocked_edges:
                            stk.append(u + 1)
                    else:
                        if (u, u + 1) not in blocked_edges:
                            stk.append(u + 1)
                return False

            guard_blocked = {(k, nxt) for k, (_, nxt) in guard_edges.items()}
            if _can_reach(hdr_idx, back_idx, set(), guard_blocked):
                continue
            if _can_reach(hdr_idx, back_idx, {w_idx}, set()):
                continue
            if not _can_reach(w_idx, back_idx, set(), set()):
                continue

            cc_name = isa.CC_AUX[back.mnemonic]
            back_stmt = _x86_find_jcc_stmt(text, cc_name, back.addr, hdr.addr)
            hdr_lbl = f'x86_l_{hdr.addr:x}:'
            if back_stmt is None or text.count(hdr_lbl) != 1:
                continue
            bound_n = M + 2
            pos_var = f'__x86_in_iter_{hdr.addr:x}'
            opening = (
                f'{hdr_lbl}\n'
                '#if defined(__bpf__) || defined(__BPF__)\n'
                '{\n'
                f'\tint {pos_var};\n'
                f'\tbpf_for({pos_var}, 0, {bound_n}) {{\n'
                f'\tif ((__u32){pos_var} >= {bound_n}U) break;\n'
                f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({ctr_reg}, (__u32){pos_var}, X86_WIDTH_32, 0);\n'
                '#endif'
            )
            closing = (
                '#if defined(__bpf__) || defined(__BPF__)\n'
                f'\tif (X86_SIM_L_EVAL_CC({cc_name})) continue;\n'
                '\tbreak;\n'
                '\t}\n'
                '}\n'
                '#else\n'
                f'\t{back_stmt}\n'
                '#endif'
            )
            text = text.replace(hdr_lbl, opening, 1).replace(back_stmt, closing, 1)
    return text


def _x86_ptr_stride_loops(text, bodies, *, isa, branch_sources, lowered_ranges=None):
    """Lower counted pointer+index stride loops: mov base, ptr; xor ctr, ctr; jmp hdr; latch: inc ctr; inc ptr; cmp lim, ctr; je exit; hdr: ..."""
    target = lambda i: (i.reloc_target if i.reloc_target is not None
                        else isa.branch_target(i.operands[0]))
    for body in bodies:
        addr_to_idx = {ins.addr: idx for idx, ins in enumerate(body)}
        non_nop = [idx for idx, ins in enumerate(body) if ins.mnemonic != 'nop']
        for pos in range(len(non_nop) - 7):
            m_i, z_i, j_i, ic_i, ip_i, c_i, je_i, h_i = non_nop[pos:pos + 8]
            mov_ins, xor_ins, jmp_ins, inc_c, inc_p, cmp_ins, je_ins, hdr_ins = [
                body[k] for k in (m_i, z_i, j_i, ic_i, ip_i, c_i, je_i, h_i)
            ]
            if ([i.mnemonic for i in (mov_ins, xor_ins, jmp_ins, cmp_ins, je_ins)] !=
                    ['mov', 'xor', 'jmp', 'cmp', 'je']):
                continue
            if (len(mov_ins.operands) != 2 or len(xor_ins.operands) != 2 or
                    xor_ins.operands[0] != xor_ins.operands[1] or
                    jmp_ins.reloc_symbol is not None or not isa.has_direct_branch_target(jmp_ins.operands[0]) or
                    je_ins.reloc_symbol is not None or not isa.has_direct_branch_target(je_ins.operands[0]) or
                    len(cmp_ins.operands) != 2):
                continue
            if target(jmp_ins) != hdr_ins.addr:
                continue
            ptr_ri = isa.reg_info(mov_ins.operands[0])
            base_ri = isa.reg_info(mov_ins.operands[1])
            ctr32_ri = isa.reg_info(xor_ins.operands[0])
            lim_ri = isa.reg_info(cmp_ins.operands[1])
            cmp_ctr_ri = isa.reg_info(cmp_ins.operands[0])
            if (None in (ptr_ri, base_ri, ctr32_ri, lim_ri, cmp_ctr_ri) or
                    ptr_ri[1:] != (64, 0) or base_ri[1:] != (64, 0) or
                    ctr32_ri[1:] != (32, 0) or lim_ri[1:] != (64, 0) or
                    cmp_ctr_ri != (ctr32_ri[0], 64, 0)):
                continue
            ptr_reg, base_reg, ctr_reg, lim_reg = ptr_ri[0], base_ri[0], ctr32_ri[0], lim_ri[0]
            if len({ptr_reg, base_reg, ctr_reg, lim_reg}) != 4:
                continue
            incs = set()
            ok_inc = True
            for ii in (inc_c, inc_p):
                if ii.mnemonic == 'inc' and len(ii.operands) == 1:
                    ri = isa.reg_info(ii.operands[0])
                    if ri is not None and ri[1:] == (64, 0):
                        incs.add(ri[0])
                    else:
                        ok_inc = False
                elif ii.mnemonic == 'add' and len(ii.operands) == 2:
                    ri = isa.reg_info(ii.operands[0])
                    if ri is not None and ri[1:] == (64, 0) and isa.is_int(ii.operands[1]) and isa.parse_int(ii.operands[1]) == 1:
                        incs.add(ri[0])
                    else:
                        ok_inc = False
                else:
                    ok_inc = False
            if not ok_inc or incs != {ctr_reg, ptr_reg}:
                continue
            exit_addr = target(je_ins)
            if exit_addr not in addr_to_idx or addr_to_idx[exit_addr] <= h_i:
                continue
            exit_idx = addr_to_idx[exit_addr]
            latch_addr = inc_c.addr
            if any(branch_sources.get(body[k].addr) for k in (z_i, j_i, ip_i, c_i, je_i)):
                continue
            latch_srcs = branch_sources.get(latch_addr, [])
            if not latch_srcs:
                continue
            if any(sb is not body or not (h_i <= addr_to_idx[sins.addr] < exit_idx) for sb, sins in latch_srcs):
                continue
            body_end = max(addr_to_idx[sins.addr] for _, sins in latch_srcs)
            if body[body_end].mnemonic != 'jmp':
                continue
            ext_in = False
            for k in range(ic_i, body_end + 1):
                for sb, sins in branch_sources.get(body[k].addr, []):
                    if sb is body and sins.addr == jmp_ins.addr and k == h_i:
                        continue
                    if sb is not body or not (h_i <= addr_to_idx[sins.addr] <= body_end):
                        ext_in = True
                        break
                if ext_in:
                    break
            if ext_in:
                continue
            if any(_x86_writes_reg(body[k], r, isa=isa)
                   for k in range(h_i, body_end + 1)
                   for r in (base_reg, ptr_reg, ctr_reg, lim_reg)):
                continue
            if not _x86_reg_dead_at(body, exit_idx, ptr_reg, isa=isa):
                continue
            lim_u32_nz = False
            for bk in range(m_i - 1, -1, -1):
                bi = body[bk]
                if bi.mnemonic == 'mov' and len(bi.operands) == 2:
                    d_ri = isa.reg_info(bi.operands[0])
                    s_ri = isa.reg_info(bi.operands[1])
                    if d_ri == (lim_reg, 32, 0) and s_ri is not None and s_ri[1:] == (32, 0):
                        src32_reg = s_ri[0]
                        for tk in range(bk + 1, m_i - 1):
                            ti = body[tk]
                            tbr = body[tk + 1]
                            if (ti.mnemonic == 'test' and len(ti.operands) == 2 and
                                    ti.operands[0] == ti.operands[1] and
                                    isa.reg_info(ti.operands[0]) in {(src32_reg, 32, 0), (lim_reg, 32, 0)} and
                                    tbr.mnemonic == 'je' and tbr.reloc_symbol is None and
                                    isa.has_direct_branch_target(tbr.operands[0]) and
                                    target(tbr) > body[body_end].addr):
                                lim_u32_nz = True
                                break
                        break
                elif _x86_writes_reg(bi, lim_reg, isa=isa):
                    break
            if not lim_u32_nz:
                continue

            jmp_stmt = _x86_find_jmp_stmt(text, jmp_ins.addr, hdr_ins.addr)
            latch_lbl = f'x86_l_{latch_addr:x}:'
            hdr_lbl = f'x86_l_{hdr_ins.addr:x}:'
            after_body_lbl = f'x86_l_{body[body_end + 1].addr:x}:'
            if (jmp_stmt is None or text.count(latch_lbl) != 1 or
                    text.count(hdr_lbl) != 1 or text.count(after_body_lbl) != 1):
                continue
            p_jmp = text.find(jmp_stmt)
            p_latch = text.find(latch_lbl, p_jmp)
            p_hdr = text.find(hdr_lbl, p_latch)
            p_after = text.find(after_body_lbl, p_hdr)
            if not (0 <= p_jmp < p_latch < p_hdr < p_after):
                continue

            # Check if hdr_ins immediately initializes a bounded-guard inner loop inside [h_i..body_end]
            # (e.g., xor esi, esi; in_hdr: ... cmp $M, rsi; ja/jbe; inc rsi; jcc in_hdr; jmp latch).
            # If so, fuse BOTH middle and inner loops into ONE single bpf_iter_num (24B stack, zero nesting).
            fused_inner = None
            if (hdr_ins.mnemonic == 'xor' and len(hdr_ins.operands) == 2 and
                    hdr_ins.operands[0] == hdr_ins.operands[1]):
                in_ctr = isa.reg_info(hdr_ins.operands[0])
                if in_ctr is not None and in_ctr[1:] == (32, 0) and in_ctr[0] not in {ptr_reg, base_reg, ctr_reg, lim_reg}:
                    in_ctr_reg = in_ctr[0]
                    nn_h = non_nop.index(h_i)
                    if nn_h + 1 < len(non_nop):
                        in_hdr_idx = non_nop[nn_h + 1]
                        in_hdr = body[in_hdr_idx]
                        in_srcs = branch_sources.get(in_hdr.addr, [])
                        if len(in_srcs) == 1 and in_srcs[0][0] is body:
                            in_back = in_srcs[0][1]
                            in_back_idx = addr_to_idx[in_back.addr]
                            if (in_back.mnemonic in isa.CC_AUX and in_back.reloc_symbol is None and
                                    in_hdr_idx < in_back_idx < body_end):
                                # Check single +1 write to in_ctr_reg and uniform cmp $M, in_ctr64 guard
                                in_writes = [k for k in range(in_hdr_idx, in_back_idx + 1)
                                             if _x86_writes_reg(body[k], in_ctr_reg, isa=isa)]
                                in_step_ok = False
                                if len(in_writes) == 1:
                                    wi = body[in_writes[0]]
                                    if wi.mnemonic == 'inc' and len(wi.operands) == 1 and isa.reg_info(wi.operands[0]) == (in_ctr_reg, 64, 0):
                                        in_step_ok = True
                                    elif wi.mnemonic == 'mov' and len(wi.operands) == 2 and isa.reg_info(wi.operands[0]) == (in_ctr_reg, 64, 0):
                                        sri = isa.reg_info(wi.operands[1])
                                        if sri is not None and sri[1:] == (64, 0) and sri[0] != in_ctr_reg:
                                            for bk in range(in_writes[0] - 1, in_hdr_idx - 1, -1):
                                                if body[bk].addr in branch_sources:
                                                    break
                                                if _x86_writes_reg(body[bk], sri[0], isa=isa):
                                                    if body[bk].mnemonic == 'lea' and len(body[bk].operands) == 2:
                                                        b_r, i_r, _, off = isa.parse_mem_terms(body[bk].operands[1])
                                                        if isa.reg_info(body[bk].operands[0]) == sri and b_r == in_ctr_reg and i_r == 'X86_REG_NONE' and off == 1:
                                                            in_step_ok = True
                                                    break
                                in_bounds = set()
                                if in_step_ok:
                                    for k in range(in_hdr_idx, in_back_idx):
                                        ci = body[k]
                                        if (ci.mnemonic == 'cmp' and len(ci.operands) == 2 and
                                                isa.reg_info(ci.operands[0]) == (in_ctr_reg, 64, 0) and
                                                isa.is_int(ci.operands[1]) and k + 1 <= in_back_idx):
                                            Mv = isa.parse_int(ci.operands[1])
                                            br = body[k + 1]
                                            if 1 <= Mv <= 4096 and br.mnemonic in ('ja', 'jbe'):
                                                in_bounds.add(Mv)
                                if in_step_ok and len(in_bounds) == 1:
                                    in_cc = isa.CC_AUX[in_back.mnemonic]
                                    in_back_stmt = _x86_find_jcc_stmt(text, in_cc, in_back.addr, in_hdr.addr)
                                    if in_back_stmt is not None:
                                        fused_inner = (in_ctr_reg, in_hdr, in_back, in_cc, in_back_stmt, next(iter(in_bounds)))

            it_var = f'__x86_ps_it_{hdr_ins.addr:x}'
            ptr_var = f'__x86_ps_p_{hdr_ins.addr:x}'
            val_var = f'__x86_ps_v_{hdr_ins.addr:x}'
            sval_var = f'__x86_ps_s_{hdr_ins.addr:x}'
            tag_var = f'__x86_ps_tag_{hdr_ins.addr:x}'
            orig_latch = text[p_latch + len(latch_lbl):p_hdr]

            # Check if this fused middle+inner loop is enclosed by a fixed-count outer loop:
            # xor out_ctr, out_ctr; [xor aux, aux;] out_hdr: ... [add $S, aux;] inc out_ctr; cmp $N, out_ctr; jne out_hdr
            fused_outer = None
            if fused_inner is not None:
                in_ctr_reg_chk = fused_inner[0]
                for out_pos in range(len(non_nop) - 4):
                    oi0 = non_nop[out_pos]
                    oins0 = body[oi0]
                    if oins0.mnemonic != 'xor' or len(oins0.operands) != 2 or oins0.operands[0] != oins0.operands[1]:
                        continue
                    or0 = isa.reg_info(oins0.operands[0])
                    if or0 is None or or0[1:] != (32, 0):
                        continue
                    oh_pos = out_pos + 1
                    oaux_reg = None
                    if oh_pos < len(non_nop) - 2:
                        oins1 = body[non_nop[oh_pos]]
                        if (oins1.mnemonic == 'xor' and len(oins1.operands) == 2 and
                                oins1.operands[0] == oins1.operands[1] and not branch_sources.get(oins1.addr)):
                            or1 = isa.reg_info(oins1.operands[0])
                            if or1 is not None and or1[1:] == (32, 0) and or1[0] != or0[0]:
                                oaux_reg = or1[0]
                                oh_pos = out_pos + 2
                    oh_idx = non_nop[oh_pos]
                    if oh_idx >= m_i:
                        continue
                    ohdr = body[oh_idx]
                    osrcs = branch_sources.get(ohdr.addr, [])
                    if len(osrcs) != 1 or osrcs[0][0] is not body:
                        continue
                    ojne = osrcs[0][1]
                    if ojne.mnemonic != 'jne' or ojne.reloc_symbol is not None:
                        continue
                    ojne_idx = addr_to_idx[ojne.addr]
                    if not (oh_idx < m_i and body_end < exit_idx < ojne_idx):
                        continue
                    nn_ojne = non_nop.index(ojne_idx)
                    ocmp_idx = non_nop[nn_ojne - 1]
                    oinc_idx = non_nop[nn_ojne - 2]
                    ocmp_ins, oinc_ins = body[ocmp_idx], body[oinc_idx]
                    if (ocmp_ins.mnemonic != 'cmp' or len(ocmp_ins.operands) != 2 or
                            not isa.is_int(ocmp_ins.operands[1])):
                        continue
                    oN = isa.parse_int(ocmp_ins.operands[1])
                    if not (2 <= oN <= 4096):
                        continue
                    octr_ri = isa.reg_info(ocmp_ins.operands[0])
                    if octr_ri is None or octr_ri[1:] != (64, 0):
                        continue
                    octr_reg = octr_ri[0]
                    if octr_reg != or0[0]:
                        if oaux_reg == octr_reg:
                            oaux_reg = or0[0]
                        else:
                            continue
                    if octr_reg in {ptr_reg, base_reg, ctr_reg, lim_reg, in_ctr_reg_chk}:
                        continue
                    if not (oinc_ins.mnemonic == 'inc' and len(oinc_ins.operands) == 1 and
                            isa.reg_info(oinc_ins.operands[0]) == (octr_reg, 64, 0)):
                        continue
                    olatch_start = oinc_idx
                    oaux_step = None
                    if oaux_reg is not None and nn_ojne >= 3:
                        opre_idx = non_nop[nn_ojne - 3]
                        opre_ins = body[opre_idx]
                        if (opre_ins.mnemonic == 'add' and len(opre_ins.operands) == 2 and
                                isa.reg_info(opre_ins.operands[0]) in {(oaux_reg, 32, 0), (oaux_reg, 64, 0)} and
                                isa.is_int(opre_ins.operands[1]) and isa.parse_int(opre_ins.operands[1]) > 0):
                            oaux_step = isa.parse_int(opre_ins.operands[1])
                            olatch_start = opre_idx
                        else:
                            oaux_reg = None
                    if any(branch_sources.get(body[k].addr) for k in range(olatch_start + 1, ojne_idx + 1)):
                        continue
                    oext = False
                    for k in range(oh_idx + 1, ojne_idx + 1):
                        for sb, sins in branch_sources.get(body[k].addr, []):
                            if sb is not body or not (oh_idx <= addr_to_idx[sins.addr] <= ojne_idx):
                                oext = True; break
                        if oext: break
                    if oext:
                        continue
                    if any(_x86_writes_reg(body[k], octr_reg, isa=isa) for k in range(oh_idx, olatch_start)):
                        continue
                    if oaux_reg is not None and any(_x86_writes_reg(body[k], oaux_reg, isa=isa) for k in range(oh_idx, olatch_start)):
                        continue
                    ojne_stmt = _x86_find_jcc_stmt(text, 'X86_CC_NE', ojne.addr, ohdr.addr)
                    ohdr_lbl = f'x86_l_{ohdr.addr:x}:'
                    ols_lbl = f'x86_l_{body[olatch_start].addr:x}:'
                    if ojne_stmt is None or text.count(ohdr_lbl) != 1 or text.count(ols_lbl) != 1:
                        continue
                    p_ohdr = text.find(ohdr_lbl)
                    p_ols = text.find(ols_lbl, p_after)
                    p_ojne = text.find(ojne_stmt, p_ols)
                    if 0 <= p_ohdr < p_jmp < p_latch < p_hdr < p_after < p_ols < p_ojne:
                        fused_outer = (oh_idx, ohdr, octr_reg, oN, oaux_reg, oaux_step, ohdr_lbl, ols_lbl, ojne_stmt, p_ohdr, p_ols, p_ojne)
                        break

            if fused_inner is not None and fused_outer is not None:
                in_ctr_reg, in_hdr, in_back, in_cc, in_back_stmt, M_in = fused_inner
                oh_idx, ohdr, octr_reg, oN, oaux_reg, oaux_step, ohdr_lbl, ols_lbl, ojne_stmt, p_ohdr, p_ols, p_ojne = fused_outer
                in_bound = M_in + 2
                b_var = f'__x86_ps_b_{ohdr.addr:x}'
                # Canonicalize ptr_reg and provably dead scratch regs before bpf_iter_num_next
                # so changing ptr_reg offsets (r15+0, r15+1, ...) or scratch scalars never block pruning.
                in_hdr_i = addr_to_idx[in_hdr.addr]
                live_keep = {octr_reg, oaux_reg, ctr_reg, in_ctr_reg, lim_reg, base_reg, 'X86_RAX', 'X86_RSP'}
                canon_regs = [ptr_reg]
                for cand in ('X86_RDI', 'X86_R8', 'X86_R9', 'X86_R10', 'X86_R11'):
                    if cand not in live_keep and cand not in canon_regs:
                        if (_x86_reg_dead_at(body, oh_idx, cand, isa=isa) and
                                _x86_reg_dead_at(body, in_hdr_i, cand, isa=isa) and
                                _x86_reg_dead_at(body, exit_idx, cand, isa=isa)):
                            canon_regs.append(cand)
                ls_var = f'__x86_ps_ls_{ohdr.addr:x}'
                loop_zero = (
                    f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({octr_reg}, 0U, X86_WIDTH_32, 0);\n'
                    + (f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({oaux_reg}, 0U, X86_WIDTH_32, 0);\n' if oaux_reg else '') +
                    f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({ctr_reg}, 0U, X86_WIDTH_32, 0);\n'
                    f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({in_ctr_reg}, 0U, X86_WIDTH_32, 0);\n'
                )
                canon_zero = loop_zero + ''.join(
                    f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({r}, 0U, X86_WIDTH_32, 0);\n'
                    for r in canon_regs
                ) + '\t__x86_cf = 0; __x86_zf = 0; __x86_sf = 0; __x86_of = 0; __x86_pf = 0; __x86_af = 0;\n'
                aux_step_wr = (f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({oaux_reg}, {b_var} * {oaux_step}U, X86_WIDTH_32, 0);\n' if oaux_reg else '')
                aux_done = (f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({oaux_reg}, {oN * oaux_step}U, X86_WIDTH_32, 0);\n' if oaux_reg else '')
                outer_open = (
                    f'{ohdr_lbl}\n'
                    '#if defined(__bpf__) || defined(__BPF__)\n'
                    '{\n'
                    f'\tstatic volatile __u64 {ls_var}_0 __attribute__((aligned(8), section(".bss.kprog_stack")));\n'
                    f'\tstatic volatile __u64 {ls_var}_1 __attribute__((aligned(8), section(".bss.kprog_stack")));\n'
                    f'\tstatic volatile __u64 {ls_var}_2 __attribute__((aligned(8), section(".bss.kprog_stack")));\n'
                    f'\t{ls_var}_0 = 0ULL;\n'
                    f'\t{ls_var}_1 = 0xffffffffULL;\n'
                    f'\t{ls_var}_2 = 0ULL;\n'
                    f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT(X86_RAX, 0U, X86_WIDTH_32, 0);\n'
                    + canon_zero +
                    f'\tstruct bpf_iter_num {it_var} __attribute__((aligned(8), cleanup(bpf_iter_num_destroy)));\n'
                    '\t(void)bpf_iter_num_destroy;\n'
                    f'\tbpf_iter_num_new(&{it_var}, 0, 8388607);\n'
                    '\tfor (;;) {\n'
                    f'\tint *{ptr_var} = bpf_iter_num_next(&{it_var});\n'
                    f'\tif (!{ptr_var}) break;\n'
                    f'\t__u32 {b_var} = (__u32){ls_var}_0;\n'
                    f'\tif ({b_var} >= {oN}U) break;\n'
                    f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({octr_reg}, {b_var}, X86_WIDTH_32, 0);\n'
                    + aux_step_wr +
                    f'\t__u32 {val_var} = (__u32){ls_var}_1;\n'
                    f'\tif ({val_var} != 0xffffffffU) {{\n' +
                    (f'\t\tif (X86_SIM_L_REG_TAG(X86_RAX) != X86_SIM_TAG_MAP_VALUE) break;\n'
                     if any(body[k].mnemonic == 'call' and body[k].reloc_symbol == 'bpf_map_lookup_elem'
                            for k in range(oh_idx, m_i)) and
                        not any(_x86_writes_reg(body[k], 'X86_RAX', isa=isa)
                                for k in range(h_i, body_end + 1)) else '') +
                    f'\t\t__u32 {sval_var} = (__u32){ls_var}_2;\n'
                    f'\t\tif ({val_var} >= (__u32)X86_SIM_L_READ_REG({lim_reg})) {{\n'
                    f'\t\t\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({ctr_reg}, (__u32)X86_SIM_L_READ_REG({lim_reg}), X86_WIDTH_32, 0);\n'
                    f'\t\t\tX86_SIM_RUN_OP(X86_OP_CMP_REG, {ctr_reg}, {lim_reg}, X86_WIDTH_64, 0, 0);\n'
                    f'\t\t\tgoto x86_l_{exit_addr:x};\n'
                    f'\t\t}}\n'
                    f'\t\tif ({val_var} >= 8388608U || {sval_var} >= {in_bound}U) break;\n'
                    f'\t\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({ctr_reg}, {val_var}, X86_WIDTH_32, 0);\n'
                    f'\t\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({in_ctr_reg}, {sval_var}, X86_WIDTH_32, 0);\n'
                    f'\t\t{{\n'
                    f'\t\t\t__u8 {tag_var} = X86_SIM_L_REG_TAG({base_reg});\n'
                    f'\t\t\tif (X86_SIM_L_MEMORY_TAG({tag_var}))\n'
                    f'\t\t\t\tX86_SIM_L_WRITE_REG_PTR_TAG({ptr_reg}, KPROG_PTR_ADD64_BITS(X86_SIM_L_READ_REG_PTR({base_reg}), {val_var}), {tag_var});\n'
                    f'\t\t\telse\n'
                    f'\t\t\t\tX86_SIM_L_WRITE_REG_WIDTH({ptr_reg}, X86_SIM_L_READ_REG({base_reg}) + {val_var}, X86_WIDTH_64);\n'
                    f'\t\t}}\n'
                    f'\t\tgoto x86_l_{in_hdr.addr:x};\n'
                    '\t}\n'
                    '#endif'
                )
                repl_mid_jmp = (
                    '#if defined(__bpf__) || defined(__BPF__)\n'
                    f'\t{ls_var}_1 = 0U;\n'
                    f'\t{ls_var}_2 = 0U;\n'
                    + canon_zero +
                    '\tcontinue;\n'
                    '#else\n'
                    f'\t{jmp_stmt}\n'
                    '#endif'
                )
                repl_latch = (
                    '\n#if defined(__bpf__) || defined(__BPF__)\n'
                    f'\t{ls_var}_1 = (__u32)X86_SIM_L_READ_REG({ctr_reg}) + 1U;\n'
                    f'\t{ls_var}_2 = 0U;\n'
                    + canon_zero +
                    '\tcontinue;\n'
                    '#else\n'
                    + orig_latch +
                    '\n#endif\n'
                )
                repl_in_back = (
                    '#if defined(__bpf__) || defined(__BPF__)\n'
                    f'\tif (X86_SIM_L_EVAL_CC({in_cc})) {{\n'
                    f'\t\t{ls_var}_1 = (__u32)X86_SIM_L_READ_REG({ctr_reg});\n'
                    f'\t\t{ls_var}_2 = (__u32)X86_SIM_L_READ_REG({in_ctr_reg});\n'
                    + canon_zero +
                    '\t\tcontinue;\n'
                    '\t}\n'
                    '#else\n'
                    f'\t{in_back_stmt}\n'
                    '#endif'
                )
                orig_olatch = text[p_ols + len(ols_lbl):p_ojne + len(ojne_stmt)]
                outer_close = (
                    '\n#if defined(__bpf__) || defined(__BPF__)\n'
                    f'\t{ls_var}_0 = (__u32)X86_SIM_L_READ_REG({octr_reg}) + 1U;\n'
                    f'\t{ls_var}_1 = 0xffffffffU;\n'
                    f'\t{ls_var}_2 = 0U;\n'
                    f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT(X86_RAX, 0U, X86_WIDTH_32, 0);\n'
                    + canon_zero +
                    '\tcontinue;\n'
                    '\t}\n'
                    f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({octr_reg}, {oN}U, X86_WIDTH_32, 0);\n'
                    + aux_done +
                    f'\tX86_SIM_RUN_OP(X86_OP_CMP_IMM, {octr_reg}, X86_REG_NONE, X86_WIDTH_64, 0, {oN}ULL);\n'
                    '}\n'
                    '#else\n'
                    + orig_olatch +
                    '\n#endif'
                )
                # Apply edits right-to-left: outer_close -> in_back -> latch -> mid_jmp -> outer_open
                text = text[:p_ols + len(ols_lbl)] + outer_close + text[p_ojne + len(ojne_stmt):]
                p_ib = text.find(in_back_stmt, p_hdr)
                assert p_ib >= 0
                text = text[:p_ib] + repl_in_back + text[p_ib + len(in_back_stmt):]
                text = text[:p_latch + len(latch_lbl)] + repl_latch + text[p_hdr:]
                text = text[:p_jmp] + repl_mid_jmp + text[p_jmp + len(jmp_stmt):]
                text = text[:p_ohdr] + outer_open + text[p_ohdr + len(ohdr_lbl):]
                if lowered_ranges is not None:
                    lowered_ranges.append((id(body), h_i, body_end))
                continue

            if fused_inner is not None:
                in_ctr_reg, in_hdr, in_back, in_cc, in_back_stmt, M_in = fused_inner
                in_bound = M_in + 2
                open_block = (
                    '#if defined(__bpf__) || defined(__BPF__)\n'
                    '{\n'
                    f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({ctr_reg}, 0U, X86_WIDTH_32, 0);\n'
                    f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({in_ctr_reg}, 0U, X86_WIDTH_32, 0);\n'
                    f'\tstruct bpf_iter_num {it_var} __attribute__((aligned(8), cleanup(bpf_iter_num_destroy)));\n'
                    '\t(void)bpf_iter_num_destroy;\n'
                    f'\tbpf_iter_num_new(&{it_var}, 0, 8388607);\n'
                    '\tfor (;;) {\n'
                    f'\tint *{ptr_var} = bpf_iter_num_next(&{it_var});\n'
                    f'\tif (!{ptr_var}) break;\n'
                    f'\t__u32 {val_var} = (__u32)X86_SIM_L_READ_REG({ctr_reg});\n'
                    f'\t__u32 {sval_var} = (__u32)X86_SIM_L_READ_REG({in_ctr_reg});\n'
                    f'\tif ({val_var} >= (__u32)X86_SIM_L_READ_REG({lim_reg})) break;\n'
                    f'\tif ({val_var} >= 8388608U || {sval_var} >= {in_bound}U) break;\n'
                    f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({ctr_reg}, {val_var}, X86_WIDTH_32, 0);\n'
                    f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({in_ctr_reg}, {sval_var}, X86_WIDTH_32, 0);\n'
                    f'\t{{\n'
                    f'\t\t__u8 {tag_var} = X86_SIM_L_REG_TAG({base_reg});\n'
                    f'\t\tif (X86_SIM_L_MEMORY_TAG({tag_var}))\n'
                    f'\t\t\tX86_SIM_L_WRITE_REG_PTR_TAG({ptr_reg}, KPROG_PTR_ADD64_BITS(X86_SIM_L_READ_REG_PTR({base_reg}), {val_var}), {tag_var});\n'
                    f'\t\telse\n'
                    f'\t\t\tX86_SIM_L_WRITE_REG_WIDTH({ptr_reg}, X86_SIM_L_READ_REG({base_reg}) + {val_var}, X86_WIDTH_64);\n'
                    f'\t}}\n'
                    f'\tgoto x86_l_{in_hdr.addr:x};\n'
                    '#else\n'
                    f'\t{jmp_stmt}\n'
                    '#endif'
                )
                repl_latch = (
                    '\n#if defined(__bpf__) || defined(__BPF__)\n'
                    f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({ctr_reg}, (__u32)X86_SIM_L_READ_REG({ctr_reg}) + 1U, X86_WIDTH_32, 0);\n'
                    f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({in_ctr_reg}, 0U, X86_WIDTH_32, 0);\n'
                    '\tcontinue;\n'
                    '#else\n'
                    + orig_latch +
                    '\n#endif\n'
                )
                repl_in_back = (
                    '#if defined(__bpf__) || defined(__BPF__)\n'
                    f'\tif (X86_SIM_L_EVAL_CC({in_cc})) continue;\n'
                    '#else\n'
                    f'\t{in_back_stmt}\n'
                    '#endif'
                )
            else:
                open_block = (
                    '#if defined(__bpf__) || defined(__BPF__)\n'
                    '{\n'
                    f'\tstruct bpf_iter_num {it_var} __attribute__((aligned(8), cleanup(bpf_iter_num_destroy)));\n'
                    '\t(void)bpf_iter_num_destroy;\n'
                    f'\tbpf_iter_num_new(&{it_var}, 0, (__u32)X86_SIM_L_READ_REG({lim_reg}));\n'
                    '\tfor (;;) {\n'
                    f'\tint *{ptr_var} = bpf_iter_num_next(&{it_var});\n'
                    f'\tif (!{ptr_var}) break;\n'
                    f'\t__u32 {val_var} = (__u32)*{ptr_var};\n'
                    f'\tif ({val_var} >= 8388608U) break;\n'
                    f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({ctr_reg}, {val_var}, X86_WIDTH_32, 0);\n'
                    f'\t{{\n'
                    f'\t\t__u8 {tag_var} = X86_SIM_L_REG_TAG({base_reg});\n'
                    f'\t\tif (X86_SIM_L_MEMORY_TAG({tag_var}))\n'
                    f'\t\t\tX86_SIM_L_WRITE_REG_PTR_TAG({ptr_reg}, KPROG_PTR_ADD64_BITS(X86_SIM_L_READ_REG_PTR({base_reg}), {val_var}), {tag_var});\n'
                    f'\t\telse\n'
                    f'\t\t\tX86_SIM_L_WRITE_REG_WIDTH({ptr_reg}, X86_SIM_L_READ_REG({base_reg}) + {val_var}, X86_WIDTH_64);\n'
                    f'\t}}\n'
                    f'\tgoto x86_l_{hdr_ins.addr:x};\n'
                    '#else\n'
                    f'\t{jmp_stmt}\n'
                    '#endif'
                )
                repl_latch = (
                    '\n#if defined(__bpf__) || defined(__BPF__)\n'
                    '\tcontinue;\n'
                    '#else\n'
                    + orig_latch +
                    '\n#endif\n'
                )
                repl_in_back = None

            close_block = (
                '#if defined(__bpf__) || defined(__BPF__)\n'
                '\t}\n'
                f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({ctr_reg}, (__u32)X86_SIM_L_READ_REG({lim_reg}), X86_WIDTH_32, 0);\n'
                f'\tX86_SIM_RUN_OP(X86_OP_CMP_REG, {ctr_reg}, {lim_reg}, X86_WIDTH_64, 0, 0);\n'
                f'\tgoto x86_l_{exit_addr:x};\n'
                '}\n'
                '#endif\n'
            )
            text = text[:p_after] + close_block + text[p_after:]
            if repl_in_back is not None:
                p_ib = text.find(in_back_stmt, p_hdr)
                assert p_ib >= 0
                text = text[:p_ib] + repl_in_back + text[p_ib + len(in_back_stmt):]
            text = text[:p_latch + len(latch_lbl)] + repl_latch + text[p_hdr:]
            text = text[:p_jmp] + open_block + text[p_jmp + len(jmp_stmt):]
            if lowered_ranges is not None:
                lowered_ranges.append((id(body), h_i, body_end))
    return text


def _x86_fixed_outer_loops(text, bodies, *, isa, branch_sources):
    """Lower fixed-count outer loops:
       (a) xor ctr, ctr; [xor aux, aux]; hdr: ... [add $S, aux32;] inc ctr64; cmp $N, ctr64; jne hdr
       (b) mov $INIT, ctr32; ... hdr: ... add $STEP, ctr64; ... cmp $END, ctr64; jne hdr
    """
    target = lambda i: (i.reloc_target if i.reloc_target is not None
                        else isa.branch_target(i.operands[0]))
    for body in bodies:
        addr_to_idx = {ins.addr: idx for idx, ins in enumerate(body)}
        non_nop = [idx for idx, ins in enumerate(body) if ins.mnemonic != 'nop']
        for pos in range(len(non_nop) - 4):
            i0 = non_nop[pos]
            ins0 = body[i0]
            if ins0.mnemonic != 'xor' or len(ins0.operands) != 2 or ins0.operands[0] != ins0.operands[1]:
                continue
            r0 = isa.reg_info(ins0.operands[0])
            if r0 is None or r0[1:] != (32, 0):
                continue
            hdr_pos = pos + 1
            aux_reg = None
            if hdr_pos < len(non_nop) - 2:
                ins1 = body[non_nop[hdr_pos]]
                if (ins1.mnemonic == 'xor' and len(ins1.operands) == 2 and
                        ins1.operands[0] == ins1.operands[1] and
                        not branch_sources.get(ins1.addr)):
                    r1 = isa.reg_info(ins1.operands[0])
                    if r1 is not None and r1[1:] == (32, 0) and r1[0] != r0[0]:
                        aux_reg = r1[0]
                        hdr_pos = pos + 2
            hdr_idx = non_nop[hdr_pos]
            hdr = body[hdr_idx]
            hdr_srcs = branch_sources.get(hdr.addr, [])
            if len(hdr_srcs) != 1 or hdr_srcs[0][0] is not body:
                continue
            jne = hdr_srcs[0][1]
            if jne.mnemonic != 'jne' or jne.reloc_symbol is not None:
                continue
            jne_idx = addr_to_idx[jne.addr]
            if jne_idx <= hdr_idx + 2:
                continue
            nn_jne = non_nop.index(jne_idx)
            cmp_idx = non_nop[nn_jne - 1]
            inc_idx = non_nop[nn_jne - 2]
            cmp_ins, inc_ins = body[cmp_idx], body[inc_idx]
            if (cmp_ins.mnemonic != 'cmp' or len(cmp_ins.operands) != 2 or
                    not isa.is_int(cmp_ins.operands[1])):
                continue
            N = isa.parse_int(cmp_ins.operands[1])
            if not (2 <= N <= 4096):
                continue
            ctr_ri = isa.reg_info(cmp_ins.operands[0])
            if ctr_ri is None or ctr_ri[1:] != (64, 0):
                continue
            ctr_reg = ctr_ri[0]
            if ctr_reg != r0[0]:
                if aux_reg == ctr_reg:
                    aux_reg = r0[0]
                else:
                    continue
            if not (inc_ins.mnemonic == 'inc' and len(inc_ins.operands) == 1 and
                    isa.reg_info(inc_ins.operands[0]) == (ctr_reg, 64, 0)):
                continue
            latch_start = inc_idx
            aux_step = None
            if aux_reg is not None and nn_jne >= 3:
                pre_idx = non_nop[nn_jne - 3]
                pre_ins = body[pre_idx]
                if (pre_ins.mnemonic == 'add' and len(pre_ins.operands) == 2 and
                        isa.reg_info(pre_ins.operands[0]) in {(aux_reg, 32, 0), (aux_reg, 64, 0)} and
                        isa.is_int(pre_ins.operands[1]) and isa.parse_int(pre_ins.operands[1]) > 0):
                    aux_step = isa.parse_int(pre_ins.operands[1])
                    latch_start = pre_idx
                else:
                    aux_reg = None
            if any(branch_sources.get(body[k].addr) for k in range(latch_start + 1, jne_idx + 1)):
                continue
            ext_in = False
            for k in range(hdr_idx + 1, jne_idx + 1):
                for sb, sins in branch_sources.get(body[k].addr, []):
                    if sb is not body or not (hdr_idx <= addr_to_idx[sins.addr] <= jne_idx):
                        ext_in = True
                        break
                if ext_in:
                    break
            if ext_in:
                continue
            if any(_x86_writes_reg(body[k], ctr_reg, isa=isa) for k in range(hdr_idx, latch_start)):
                continue
            if aux_reg is not None and any(_x86_writes_reg(body[k], aux_reg, isa=isa) for k in range(hdr_idx, latch_start)):
                continue
            jne_stmt = _x86_find_jcc_stmt(text, 'X86_CC_NE', jne.addr, hdr.addr)
            hdr_lbl = f'x86_l_{hdr.addr:x}:'
            ls_lbl = f'x86_l_{body[latch_start].addr:x}:'
            if jne_stmt is None or text.count(hdr_lbl) != 1 or text.count(ls_lbl) != 1:
                continue
            p_hdr = text.find(hdr_lbl)
            p_ls = text.find(ls_lbl, p_hdr)
            p_jne = text.find(jne_stmt, p_ls)
            if not (0 <= p_hdr < p_ls < p_jne) or 'bpf_for(' in text[p_hdr:p_jne]:
                continue
            iter_var = f'__x86_out_iter_{hdr.addr:x}'
            aux_init = (f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({aux_reg}, (__u32){iter_var} * {aux_step}U, X86_WIDTH_32, 0);\n'
                        if aux_reg is not None else '')
            aux_done = (f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({aux_reg}, {N * aux_step}U, X86_WIDTH_32, 0);\n'
                        if aux_reg is not None else '')
            open_block = (
                f'{hdr_lbl}\n'
                '#if defined(__bpf__) || defined(__BPF__)\n'
                '{\n'
                f'\tint {iter_var} = 0;\n'
                f'\tbpf_for({iter_var}, 0, {N}) {{\n'
                f'\tif ((__u32){iter_var} >= {N}U) break;\n'
                f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({ctr_reg}, (__u32){iter_var}, X86_WIDTH_32, 0);\n'
                + aux_init +
                '#endif'
            )
            orig_latch = text[p_ls + len(ls_lbl):p_jne + len(jne_stmt)]
            close_block = (
                '\n#if defined(__bpf__) || defined(__BPF__)\n'
                '\tcontinue;\n'
                '\t}\n'
                f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({ctr_reg}, {N}U, X86_WIDTH_32, 0);\n'
                + aux_done +
                f'\tX86_SIM_RUN_OP(X86_OP_CMP_IMM, {ctr_reg}, X86_REG_NONE, X86_WIDTH_64, 0, {N}ULL);\n'
                '}\n'
                '#else\n'
                + orig_latch +
                '\n#endif'
            )
            text = text[:p_ls + len(ls_lbl)] + close_block + text[p_jne + len(jne_stmt):]
            text = text[:p_hdr] + open_block + text[p_hdr + len(hdr_lbl):]

        for pos in range(len(non_nop) - 3):
            hdr_idx = non_nop[pos]
            hdr = body[hdr_idx]
            hdr_srcs = branch_sources.get(hdr.addr, [])
            if len(hdr_srcs) != 1 or hdr_srcs[0][0] is not body:
                continue
            jne = hdr_srcs[0][1]
            if jne.mnemonic != 'jne' or jne.reloc_symbol is not None:
                continue
            jne_idx = addr_to_idx[jne.addr]
            if jne_idx <= hdr_idx + 2:
                continue
            nn_jne = non_nop.index(jne_idx)
            cmp_idx = non_nop[nn_jne - 1]
            cmp_ins = body[cmp_idx]
            if (cmp_ins.mnemonic != 'cmp' or len(cmp_ins.operands) != 2 or
                    not isa.is_int(cmp_ins.operands[1]) or branch_sources.get(jne.addr)):
                continue
            ctr_ri = isa.reg_info(cmp_ins.operands[0])
            if ctr_ri is None or ctr_ri[1:] != (64, 0):
                continue
            ctr_reg = ctr_ri[0]
            end_val = isa.parse_int(cmp_ins.operands[1])
            init_val = None
            for bk in range(hdr_idx - 1, max(-1, hdr_idx - 8), -1):
                bi = body[bk]
                if bi.mnemonic == 'nop':
                    continue
                if bi.mnemonic == 'mov' and len(bi.operands) == 2 and isa.is_int(bi.operands[1]):
                    ri = isa.reg_info(bi.operands[0])
                    if ri in {(ctr_reg, 32, 0), (ctr_reg, 64, 0)}:
                        init_val = isa.parse_int(bi.operands[1])
                        break
                if _x86_writes_reg(bi, ctr_reg, isa=isa) or bi.mnemonic.startswith('j') or bi.mnemonic == 'call':
                    break
                if branch_sources.get(bi.addr):
                    break
            if init_val is None or end_val <= init_val:
                continue
            ctr_writes = [k for k in range(hdr_idx, cmp_idx) if _x86_writes_reg(body[k], ctr_reg, isa=isa)]
            if len(ctr_writes) != 1:
                continue
            add_idx = ctr_writes[0]
            add_ins = body[add_idx]
            if not (add_ins.mnemonic == 'add' and len(add_ins.operands) == 2 and
                    isa.reg_info(add_ins.operands[0]) == (ctr_reg, 64, 0) and
                    isa.is_int(add_ins.operands[1])):
                continue
            step = isa.parse_int(add_ins.operands[1])
            if step <= 0 or (end_val - init_val) % step != 0:
                continue
            N = (end_val - init_val) // step
            if not (2 <= N <= 4096):
                continue
            ext_in = False
            for k in range(hdr_idx + 1, jne_idx + 1):
                for sb, sins in branch_sources.get(body[k].addr, []):
                    if sb is not body or not (hdr_idx <= addr_to_idx[sins.addr] <= jne_idx):
                        ext_in = True
                        break
                if ext_in:
                    break
            if ext_in:
                continue
            straight_ok = True
            for k in range(hdr_idx, cmp_idx):
                ins = body[k]
                if ins.mnemonic.startswith('j'):
                    if ins.reloc_symbol is not None or not ins.operands or not isa.has_direct_branch_target(ins.operands[0]):
                        straight_ok = False; break
                    t = target(ins)
                    if t in addr_to_idx and hdr_idx <= addr_to_idx[t] <= jne_idx:
                        straight_ok = False; break
            if not straight_ok:
                continue
            jne_stmt = _x86_find_jcc_stmt(text, 'X86_CC_NE', jne.addr, hdr.addr)
            hdr_lbl = f'x86_l_{hdr.addr:x}:'
            cmp_lbl = f'x86_l_{cmp_ins.addr:x}:'
            if jne_stmt is None or text.count(hdr_lbl) != 1 or text.count(cmp_lbl) != 1:
                continue
            p_hdr = text.find(hdr_lbl)
            p_cmp = text.find(cmp_lbl, p_hdr)
            p_jne = text.find(jne_stmt, p_cmp)
            if not (0 <= p_hdr < p_cmp < p_jne) or 'bpf_for(' in text[p_hdr:p_jne]:
                continue
            iter_var = f'__x86_out_iter_{hdr.addr:x}'
            open_block = (
                f'{hdr_lbl}\n'
                '#if defined(__bpf__) || defined(__BPF__)\n'
                '{\n'
                f'\tint {iter_var} = 0;\n'
                f'\tbpf_for({iter_var}, 0, {N}) {{\n'
                f'\tif ((__u32){iter_var} >= {N}U) break;\n'
                f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({ctr_reg}, {init_val}U + (__u32){iter_var} * {step}U, X86_WIDTH_32, 0);\n'
                '#endif'
            )
            orig_tail = text[p_cmp + len(cmp_lbl):p_jne + len(jne_stmt)]
            close_block = (
                '\n#if defined(__bpf__) || defined(__BPF__)\n'
                '\tcontinue;\n'
                '\t}\n'
                f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({ctr_reg}, {end_val}U, X86_WIDTH_32, 0);\n'
                f'\tX86_SIM_RUN_OP(X86_OP_CMP_IMM, {ctr_reg}, X86_REG_NONE, X86_WIDTH_64, 0, {end_val}ULL);\n'
                '}\n'
                '#else\n'
                + orig_tail +
                '\n#endif'
            )
            text = text[:p_cmp + len(cmp_lbl)] + close_block + text[p_jne + len(jne_stmt):]
            text = text[:p_hdr] + open_block + text[p_hdr + len(hdr_lbl):]
    return text


def _x86_aligned_step_cmp_refinement(text, bodies, *, isa, branch_sources):
    """After `add ctr64, $STEP; cmp lim64, ctr64; je exit` (STEP in {2,4,8,16}),
    expose the exact modular tautology that two STEP-aligned values with lim > ctr
    satisfy lim >= ctr + STEP, so the BPF verifier snaps smin past unaligned gaps."""
    target = lambda i: (i.reloc_target if i.reloc_target is not None
                        else isa.branch_target(i.operands[0]))
    for body in bodies:
        non_nop = [idx for idx, ins in enumerate(body) if ins.mnemonic != 'nop']
        for pos in range(len(non_nop) - 2):
            a_i, c_i, j_i = non_nop[pos:pos + 3]
            add_ins, cmp_ins, je_ins = body[a_i], body[c_i], body[j_i]
            if (add_ins.mnemonic != 'add' or cmp_ins.mnemonic != 'cmp' or je_ins.mnemonic != 'je' or
                    len(add_ins.operands) != 2 or len(cmp_ins.operands) != 2 or
                    not isa.is_int(add_ins.operands[1]) or
                    je_ins.reloc_symbol is not None or not isa.has_direct_branch_target(je_ins.operands[0])):
                continue
            if branch_sources.get(cmp_ins.addr) or branch_sources.get(je_ins.addr):
                continue
            step = isa.parse_int(add_ins.operands[1])
            if step not in (2, 4, 8, 16):
                continue
            ctr_ri = isa.reg_info(add_ins.operands[0])
            c0 = isa.reg_info(cmp_ins.operands[0])
            c1 = isa.reg_info(cmp_ins.operands[1])
            if ctr_ri is None or ctr_ri[1:] != (64, 0) or c0 is None or c1 is None:
                continue
            if c0[1:] != (64, 0) or c1[1:] != (64, 0) or c0[0] == c1[0]:
                continue
            if c0[0] == ctr_ri[0]:
                lim_reg, ctr_reg = c1[0], c0[0]
            elif c1[0] == ctr_ri[0]:
                lim_reg, ctr_reg = c0[0], c1[0]
            else:
                continue
            exit_addr = target(je_ins)
            je_stmt = _x86_find_jcc_stmt(text, 'X86_CC_E', je_ins.addr, exit_addr)
            if je_stmt is None:
                continue
            al = f'__x86_al_{je_ins.addr:x}'
            ac = f'__x86_ac_{je_ins.addr:x}'
            hi = f'__x86_hi_{je_ins.addr:x}'
            mask = step - 1
            taut = (
                f'{je_stmt}\n'
                '#if defined(__bpf__) || defined(__BPF__)\n'
                '{\n'
                f'\t__u64 {al} = X86_SIM_L_READ_REG({lim_reg});\n'
                f'\t__u64 {ac} = X86_SIM_L_READ_REG({ctr_reg});\n'
                f'\t__u64 {hi} = {ac} + {step}ULL;\n'
                f'\tasm volatile("" : "+r"({hi}));\n'
                f'\tif ((({al} | {ac}) & {mask}ULL) == 0ULL && {al} > {ac} && {al} < {hi})\n'
                f'\t\tgoto x86_l_{exit_addr:x};\n'
                '}\n'
                '#endif'
            )
            text = text.replace(je_stmt, taut, 1)
    return text



def _x86_mentions_reg(ins, reg, *, isa):
    for op in getattr(ins, 'operands', ()):
        ri = isa.reg_info(op)
        if ri is not None and ri[0] == reg:
            return True
        for m in re.finditer(r'\b([a-z][a-z0-9]{1,3})\b', op):
            ri2 = isa.reg_info(m.group(1))
            if ri2 is not None and ri2[0] == reg:
                return True
    return False


def _x86_countdown_setb_loops(text, bodies, *, isa, branch_sources):
    """Lower dead-counter fixed countdown loops to bpf_for:
       mov $INIT, ctr32; ... hdr: ... sub $1, ctr32; setb flag8; ... test flag8, flag8; je hdr
    """
    for body in bodies:
        addr_to_idx = {ins.addr: idx for idx, ins in enumerate(body)}
        non_nop = [idx for idx, ins in enumerate(body) if ins.mnemonic != 'nop']
        for pos in range(len(non_nop) - 4):
            hdr_idx = non_nop[pos]
            hdr = body[hdr_idx]
            hdr_srcs = branch_sources.get(hdr.addr, [])
            if len(hdr_srcs) != 1 or hdr_srcs[0][0] is not body:
                continue
            je = hdr_srcs[0][1]
            if je.mnemonic != 'je' or je.reloc_symbol is not None:
                continue
            je_idx = addr_to_idx[je.addr]
            if je_idx <= hdr_idx + 3:
                continue
            nn_je = non_nop.index(je_idx)
            test_idx = non_nop[nn_je - 1]
            test_ins = body[test_idx]
            if (test_ins.mnemonic != 'test' or len(test_ins.operands) != 2 or
                    test_ins.operands[0] != test_ins.operands[1] or
                    branch_sources.get(je.addr) or branch_sources.get(test_ins.addr)):
                continue
            flag_ri = isa.reg_info(test_ins.operands[0])
            if flag_ri is None or flag_ri[1:] != (8, 0):
                continue
            flag_reg = flag_ri[0]
            sub_idx = setb_idx = None
            ctr_reg = None
            for back in range(1, min(7, nn_je)):
                k = non_nop[nn_je - 1 - back]
                if k <= hdr_idx:
                    break
                ins_k = body[k]
                if (ins_k.mnemonic == 'setb' and len(ins_k.operands) == 1 and
                        isa.reg_info(ins_k.operands[0]) == (flag_reg, 8, 0) and
                        not branch_sources.get(ins_k.addr)):
                    prev_k = non_nop[nn_je - 2 - back] if (nn_je - 2 - back) >= 0 else -1
                    if prev_k > hdr_idx:
                        ins_p = body[prev_k]
                        if (ins_p.mnemonic == 'sub' and len(ins_p.operands) == 2 and
                                isa.is_int(ins_p.operands[1]) and isa.parse_int(ins_p.operands[1]) == 1):
                            cri = isa.reg_info(ins_p.operands[0])
                            if cri is not None and cri[1:] == (32, 0):
                                sub_idx, setb_idx, ctr_reg = prev_k, k, cri[0]
                    break
                if _x86_writes_reg(ins_k, flag_reg, isa=isa):
                    break
            if sub_idx is None or ctr_reg == flag_reg:
                continue
            if any(_x86_writes_reg(body[k], ctr_reg, isa=isa) or _x86_mentions_reg(body[k], ctr_reg, isa=isa)
                   for k in range(hdr_idx, sub_idx)):
                continue
            if any(_x86_writes_reg(body[k], ctr_reg, isa=isa) or _x86_mentions_reg(body[k], ctr_reg, isa=isa)
                   or _x86_mentions_reg(body[k], flag_reg, isa=isa) or _x86_writes_reg(body[k], flag_reg, isa=isa)
                   for k in range(setb_idx + 1, test_idx)):
                continue
            init_val = None
            for bk in range(hdr_idx - 1, max(-1, hdr_idx - 8), -1):
                bi = body[bk]
                if bi.mnemonic == 'nop':
                    continue
                if bi.mnemonic == 'mov' and len(bi.operands) == 2 and isa.is_int(bi.operands[1]):
                    ri = isa.reg_info(bi.operands[0])
                    if ri in {(ctr_reg, 32, 0), (ctr_reg, 64, 0)}:
                        init_val = isa.parse_int(bi.operands[1])
                        break
                if _x86_writes_reg(bi, ctr_reg, isa=isa) or bi.mnemonic.startswith('j') or bi.mnemonic == 'call':
                    break
                if branch_sources.get(bi.addr):
                    break
            if init_val is None or not (64 <= init_val <= 1048575):
                continue
            ext_in = False
            for k in range(hdr_idx + 1, je_idx + 1):
                for sb, sins in branch_sources.get(body[k].addr, []):
                    if sb is not body or not (hdr_idx <= addr_to_idx[sins.addr] <= je_idx):
                        ext_in = True
                        break
                if ext_in:
                    break
            if ext_in:
                continue
            N = init_val + 1
            je_stmt = _x86_find_jcc_stmt(text, 'X86_CC_E', je.addr, hdr.addr)
            hdr_lbl = f'x86_l_{hdr.addr:x}:'
            sub_lbl = f'x86_l_{body[sub_idx].addr:x}:'
            after_setb_idx = setb_idx + 1
            while after_setb_idx < test_idx and body[after_setb_idx].mnemonic == 'nop':
                after_setb_idx += 1
            after_setb_lbl = f'x86_l_{body[after_setb_idx].addr:x}:'
            test_lbl = f'x86_l_{test_ins.addr:x}:'
            if (je_stmt is None or text.count(hdr_lbl) != 1 or text.count(sub_lbl) != 1 or
                    text.count(after_setb_lbl) != 1 or text.count(test_lbl) != 1):
                continue
            p_hdr = text.find(hdr_lbl)
            p_sub = text.find(sub_lbl, p_hdr)
            p_as = text.find(after_setb_lbl, p_sub)
            p_test = text.find(test_lbl, p_as)
            p_je = text.find(je_stmt, p_test)
            if not (0 <= p_hdr < p_sub < p_as <= p_test < p_je) or 'bpf_for(' in text[p_hdr:p_je]:
                continue
            iter_var = f'__x86_cd_iter_{hdr.addr:x}'
            open_block = (
                f'{hdr_lbl}\n'
                '#if defined(__bpf__) || defined(__BPF__)\n'
                '{\n'
                f'\tint {iter_var} = 0;\n'
                f'\tbpf_for({iter_var}, 0, {N}) {{\n'
                f'\tif ((__u32){iter_var} >= {N}U) break;\n'
                '#endif'
            )
            orig_sub_setb = text[p_sub + len(sub_lbl):p_as]
            repl_sub_setb = (
                '\n#if !defined(__bpf__) && !defined(__BPF__)\n'
                + orig_sub_setb +
                '\n#endif\n'
            )
            orig_test_je = text[p_test + len(test_lbl):p_je + len(je_stmt)]
            close_block = (
                '\n#if defined(__bpf__) || defined(__BPF__)\n'
                '\tcontinue;\n'
                '\t}\n'
                f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({ctr_reg}, 0xffffffffU, X86_WIDTH_32, 0);\n'
                f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({flag_reg}, 1U, X86_WIDTH_8, 0);\n'
                f'\tX86_SIM_RUN_OP(X86_OP_TEST_REG, {flag_reg}, {flag_reg}, X86_WIDTH_8, 0, 0);\n'
                '}\n'
                '#else\n'
                + orig_test_je +
                '\n#endif'
            )
            text = text[:p_test + len(test_lbl)] + close_block + text[p_je + len(je_stmt):]
            text = text[:p_sub + len(sub_lbl)] + repl_sub_setb + text[p_as:]
            text = text[:p_hdr] + open_block + text[p_hdr + len(hdr_lbl):]
    return text


def _x86_two_latch_counted_loops(text, bodies, *, isa, branch_sources):
    """Lower single-entry two-latch fixed counted loops (e.g. Tetragon d_path) to bpf_for:
       xor ctr32, ctr32; ...; jmp hdr;
       pre_latch: ... inc ctr32; cmp $N, ctr32; je exit;
       hdr: ...
       tail_latch: inc ctr32; cmp $N, ctr32; jne hdr; jmp exit
    """
    target = lambda i: (i.reloc_target if i.reloc_target is not None
                        else isa.branch_target(i.operands[0]))

    def is_inc1(ins):
        if ins.mnemonic == 'inc' and len(ins.operands) == 1:
            ri = isa.reg_info(ins.operands[0])
            return ri[0] if ri is not None and ri[1:] == (32, 0) else None
        if (ins.mnemonic == 'add' and len(ins.operands) == 2 and
                isa.is_int(ins.operands[1]) and isa.parse_int(ins.operands[1]) == 1):
            ri = isa.reg_info(ins.operands[0])
            return ri[0] if ri is not None and ri[1:] == (32, 0) else None
        return None

    def is_cmp_imm32(ins, reg):
        if (ins.mnemonic == 'cmp' and len(ins.operands) == 2 and
                isa.is_int(ins.operands[1])):
            ri = isa.reg_info(ins.operands[0])
            if ri == (reg, 32, 0):
                return isa.parse_int(ins.operands[1])
        return None

    for body in bodies:
        addr_to_idx = {ins.addr: idx for idx, ins in enumerate(body)}
        non_nop = [idx for idx, ins in enumerate(body) if ins.mnemonic != 'nop']
        for nn_pos in range(len(non_nop) - 8):
            l2_inc_idx = non_nop[nn_pos]
            ctr_reg = is_inc1(body[l2_inc_idx])
            if ctr_reg is None:
                continue
            if nn_pos + 3 >= len(non_nop):
                continue
            l2_cmp_idx = non_nop[nn_pos + 1]
            l2_jne_idx = non_nop[nn_pos + 2]
            l2_jmp_idx = non_nop[nn_pos + 3]
            l2_cmp, l2_jne, l2_jmp = body[l2_cmp_idx], body[l2_jne_idx], body[l2_jmp_idx]
            N = is_cmp_imm32(l2_cmp, ctr_reg)
            if N is None or not (64 <= N <= 1048576):
                continue
            if (l2_jne.mnemonic != 'jne' or l2_jne.reloc_symbol is not None or
                    not l2_jne.operands or not isa.has_direct_branch_target(l2_jne.operands[0])):
                continue
            if (l2_jmp.mnemonic != 'jmp' or l2_jmp.reloc_symbol is not None or
                    not l2_jmp.operands or not isa.has_direct_branch_target(l2_jmp.operands[0])):
                continue
            if branch_sources.get(l2_cmp.addr) or branch_sources.get(l2_jne.addr) or branch_sources.get(l2_jmp.addr):
                continue
            hdr_addr = target(l2_jne)
            exit_addr = target(l2_jmp)
            if hdr_addr not in addr_to_idx:
                continue
            hdr_idx = addr_to_idx[hdr_addr]
            if not (hdr_idx < l2_inc_idx):
                continue
            nn_hdr = non_nop.index(hdr_idx)
            if nn_hdr < 5:
                continue
            l1_je_idx = non_nop[nn_hdr - 1]
            l1_cmp_idx = non_nop[nn_hdr - 2]
            l1_inc_idx = non_nop[nn_hdr - 3]
            l1_inc, l1_cmp, l1_je = body[l1_inc_idx], body[l1_cmp_idx], body[l1_je_idx]
            if is_inc1(l1_inc) != ctr_reg or is_cmp_imm32(l1_cmp, ctr_reg) != N:
                continue
            if (l1_je.mnemonic != 'je' or l1_je.reloc_symbol is not None or
                    not l1_je.operands or not isa.has_direct_branch_target(l1_je.operands[0]) or
                    target(l1_je) != exit_addr):
                continue
            if branch_sources.get(l1_cmp.addr) or branch_sources.get(l1_je.addr):
                continue
            entry_jmp_idx = None
            for back in range(1, min(32, nn_hdr - 3)):
                k = non_nop[nn_hdr - 3 - back]
                ins_k = body[k]
                if (ins_k.mnemonic == 'jmp' and ins_k.reloc_symbol is None and
                        ins_k.operands and isa.has_direct_branch_target(ins_k.operands[0]) and
                        target(ins_k) == hdr_addr):
                    entry_jmp_idx = k
                    break
            if entry_jmp_idx is None:
                continue
            nn_ej = non_nop.index(entry_jmp_idx)
            zero_ok = False
            for back in range(1, min(6, nn_ej + 1)):
                bi = body[non_nop[nn_ej - back]]
                if (bi.mnemonic == 'xor' and len(bi.operands) == 2 and
                        bi.operands[0] == bi.operands[1] and isa.reg_info(bi.operands[0]) == (ctr_reg, 32, 0)):
                    zero_ok = True
                    break
                if (bi.mnemonic == 'mov' and len(bi.operands) == 2 and
                        isa.is_int(bi.operands[1]) and isa.parse_int(bi.operands[1]) == 0 and
                        isa.reg_info(bi.operands[0]) in {(ctr_reg, 32, 0), (ctr_reg, 64, 0)}):
                    zero_ok = True
                    break
                if _x86_writes_reg(bi, ctr_reg, isa=isa) or bi.mnemonic.startswith('j') or bi.mnemonic == 'call':
                    break
                if branch_sources.get(bi.addr):
                    break
            if not zero_ok:
                continue
            region_start = entry_jmp_idx + 1
            region_end = l2_jmp_idx
            ext_bad = False
            for k in range(region_start, region_end + 1):
                for sb, sins in branch_sources.get(body[k].addr, []):
                    if sb is not body:
                        ext_bad = True; break
                    s_idx = addr_to_idx[sins.addr]
                    if not (region_start <= s_idx <= region_end):
                        if not (s_idx == entry_jmp_idx and k == hdr_idx):
                            ext_bad = True; break
                if ext_bad:
                    break
            if ext_bad:
                continue
            allowed_ctr = {l1_inc_idx, l1_cmp_idx, l2_inc_idx, l2_cmp_idx}
            if any((_x86_writes_reg(body[k], ctr_reg, isa=isa) or _x86_mentions_reg(body[k], ctr_reg, isa=isa))
                   for k in range(region_start, region_end + 1) if k not in allowed_ctr):
                continue
            after_ej_idx = entry_jmp_idx + 1
            while after_ej_idx < l1_inc_idx and body[after_ej_idx].mnemonic == 'nop':
                after_ej_idx += 1
            after_l2_idx = l2_jmp_idx + 1
            while after_l2_idx < len(body) and body[after_l2_idx].mnemonic == 'nop':
                after_l2_idx += 1
            if after_l2_idx >= len(body):
                continue
            ej_lbl = f'x86_l_{body[entry_jmp_idx].addr:x}:'
            after_ej_lbl = f'x86_l_{body[after_ej_idx].addr:x}:'
            l1_inc_lbl = f'x86_l_{l1_inc.addr:x}:'
            l1_je_stmt = _x86_find_jcc_stmt(text, 'X86_CC_E', l1_je.addr, exit_addr)
            l2_inc_lbl = f'x86_l_{body[l2_inc_idx].addr:x}:'
            after_l2_lbl = f'x86_l_{body[after_l2_idx].addr:x}:'
            if (l1_je_stmt is None or text.count(ej_lbl) != 1 or text.count(after_ej_lbl) != 1 or
                    text.count(l1_inc_lbl) != 1 or text.count(l2_inc_lbl) != 1 or
                    text.count(after_l2_lbl) != 1):
                continue
            p_ej = text.find(ej_lbl)
            p_after_ej = text.find(after_ej_lbl, p_ej)
            p_l1_inc = text.find(l1_inc_lbl, p_after_ej)
            p_l1_je = text.find(l1_je_stmt, p_l1_inc)
            p_l2_inc = text.find(l2_inc_lbl, p_l1_je)
            p_after_l2 = text.find(after_l2_lbl, p_l2_inc)
            if not (0 <= p_ej < p_after_ej < p_l1_inc < p_l1_je < p_l2_inc < p_after_l2):
                continue
            if 'bpf_for(' in text[p_ej:p_after_l2]:
                continue
            iter_var = f'__x86_tl_iter_{hdr_addr:x}'
            ej_end = p_after_ej
            l1_end = p_l1_je + len(l1_je_stmt)
            l2_end = p_after_l2
            orig_ej = text[p_ej + len(ej_lbl):ej_end]
            orig_l1 = text[p_l1_inc + len(l1_inc_lbl):l1_end]
            orig_l2 = text[p_l2_inc + len(l2_inc_lbl):l2_end]
            repl_ej = (
                '\n#if defined(__bpf__) || defined(__BPF__)\n'
                '{\n'
                f'\tint {iter_var} = 0;\n'
                f'\tbpf_for({iter_var}, 0, {N}) {{\n'
                f'\tif ((__u32){iter_var} >= {N}U) break;\n'
                f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({ctr_reg}, (__u32){iter_var}, X86_WIDTH_32, 0);\n'
                f'\tgoto x86_l_{hdr_addr:x};\n'
                '#else\n'
                + orig_ej +
                '\n#endif\n'
            )
            repl_l1 = (
                '\n#if defined(__bpf__) || defined(__BPF__)\n'
                '\tcontinue;\n'
                '#else\n'
                + orig_l1 +
                '\n#endif'
            )
            repl_l2 = (
                '\n#if defined(__bpf__) || defined(__BPF__)\n'
                '\tcontinue;\n'
                '\t}\n'
                f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({ctr_reg}, {N}U, X86_WIDTH_32, 0);\n'
                f'\tX86_SIM_RUN_OP(X86_OP_CMP_IMM, {ctr_reg}, X86_REG_NONE, X86_WIDTH_32, 0, {N}ULL);\n'
                f'\tgoto x86_l_{exit_addr:x};\n'
                '}\n'
                '#else\n'
                + orig_l2 +
                '\n#endif\n'
            )
            text = text[:p_l2_inc + len(l2_inc_lbl)] + repl_l2 + text[l2_end:]
            text = text[:p_l1_inc + len(l1_inc_lbl)] + repl_l1 + text[l1_end:]
            text = text[:p_ej + len(ej_lbl)] + repl_ej + text[ej_end:]
    return text



def _x86_rotated_stride_counted_loops(text, bodies, *, isa, branch_sources):
    """Lower single-entry rotated fixed counted loops whose body advances the counter
    by the same amount on every path (e.g. Tracee uprobe_syscall_table_check, unrolled) to bpf_for:
       xor ctr32, ctr32; ...; jmp hdr;
       latch: <straight line>; inc: inc ctr32; cmp $N, ctr32; je exit;
       hdr: ... (every path hdr -> jmp/jcc latch|inc runs exactly K `inc ctr32`) ...; jmp latch|inc
    The counter at hdr is it * (K + 1) and the loop runs N / (K + 1) rounds; see kprog/docs/design.md.
    """
    target = lambda i: (i.reloc_target if i.reloc_target is not None
                        else isa.branch_target(i.operands[0]))

    def is_inc1(ins, reg):
        if not ins.operands:
            return False
        ri = isa.reg_info(ins.operands[0])
        if ri != (reg, 32, 0):
            return False
        if ins.mnemonic == 'inc' and len(ins.operands) == 1:
            return True
        return (ins.mnemonic == 'add' and len(ins.operands) == 2 and
                isa.is_int(ins.operands[1]) and isa.parse_int(ins.operands[1]) == 1)

    def direct(ins):
        return (ins.reloc_symbol is None and ins.operands and
                isa.has_direct_branch_target(ins.operands[0]))

    for body in bodies:
        addr_to_idx = {ins.addr: idx for idx, ins in enumerate(body)}
        non_nop = [idx for idx, ins in enumerate(body) if ins.mnemonic != 'nop']
        for nn_ej in range(len(non_nop) - 5):
            ej_idx = non_nop[nn_ej]
            ej = body[ej_idx]
            if ej.mnemonic != 'jmp' or not direct(ej):
                continue
            hdr_addr = target(ej)
            if hdr_addr not in addr_to_idx or addr_to_idx[hdr_addr] <= ej_idx:
                continue
            hdr_idx = addr_to_idx[hdr_addr]
            nn_hdr = non_nop.index(hdr_idx) if hdr_idx in non_nop else -1
            if nn_hdr < nn_ej + 4:
                continue
            l1_inc_idx, l1_cmp_idx, l1_je_idx = non_nop[nn_hdr - 3], non_nop[nn_hdr - 2], non_nop[nn_hdr - 1]
            l1_inc, l1_cmp, l1_je = body[l1_inc_idx], body[l1_cmp_idx], body[l1_je_idx]
            if l1_inc.mnemonic not in ('inc', 'add') or not l1_inc.operands:
                continue
            ctr_ri = isa.reg_info(l1_inc.operands[0])
            if ctr_ri is None or ctr_ri[1:] != (32, 0):
                continue
            ctr_reg = ctr_ri[0]
            if not is_inc1(l1_inc, ctr_reg):
                continue
            if (l1_cmp.mnemonic != 'cmp' or len(l1_cmp.operands) != 2 or
                    not isa.is_int(l1_cmp.operands[1]) or
                    isa.reg_info(l1_cmp.operands[0]) != (ctr_reg, 32, 0)):
                continue
            N = isa.parse_int(l1_cmp.operands[1])
            if l1_je.mnemonic != 'je' or not direct(l1_je):
                continue
            exit_addr = target(l1_je)
            if exit_addr in addr_to_idx and ej_idx < addr_to_idx[exit_addr] <= hdr_idx:
                continue
            latch_idx = non_nop[nn_ej + 1]
            if latch_idx > l1_inc_idx:
                continue
            # Straight-line latch prefix: no branches, no counter writes, entered only at its head.
            bad = False
            for k in range(latch_idx, hdr_idx):
                ins = body[k]
                if k > latch_idx and k != l1_inc_idx and branch_sources.get(ins.addr):
                    bad = True; break
                if k < l1_inc_idx and (ins.mnemonic.startswith('j') or ins.mnemonic == 'ret' or
                                       ins.code_table is not None or
                                       _x86_writes_reg(ins, ctr_reg, isa=isa)):
                    bad = True; break
            if bad:
                continue
            latch_addr = body[latch_idx].addr
            back_targets = {latch_addr, l1_inc.addr}
            back = [src for t in back_targets for src in branch_sources.get(t, [])]
            if not back or any(sb is not body or addr_to_idx[si.addr] <= hdr_idx for sb, si in back):
                continue
            last_idx = max(addr_to_idx[si.addr] for _, si in back)
            last = body[last_idx]
            if last.mnemonic != 'jmp' or not direct(last):
                continue
            nn_last = non_nop.index(last_idx)
            if nn_last + 1 >= len(non_nop):
                continue
            after_last_idx = non_nop[nn_last + 1]
            # Single entry: only ej enters [latch, last], at hdr.
            for k in range(latch_idx, last_idx + 1):
                for sb, si in branch_sources.get(body[k].addr, []):
                    s_idx = addr_to_idx.get(si.addr) if sb is body else None
                    if s_idx is None or not (latch_idx <= s_idx <= last_idx):
                        if not (sb is body and s_idx == ej_idx and k == hdr_idx):
                            bad = True; break
                if bad:
                    break
            if bad:
                continue
            # Every path hdr -> latch runs the same number of counter increments and no other counter write.
            counts = {hdr_idx: 0}
            work = [hdr_idx]
            K = None
            while work and not bad:
                k = work.pop()
                c = counts[k]
                ins = body[k]
                if is_inc1(ins, ctr_reg):
                    c += 1
                elif _x86_writes_reg(ins, ctr_reg, isa=isa):
                    bad = True; break
                if ins.code_table is not None or ins.mnemonic == 'ret' or ins.mnemonic == 'ud2':
                    bad = True; break
                succs = []
                if ins.mnemonic.startswith('j'):
                    if not direct(ins):
                        bad = True; break
                    t = target(ins)
                    if t in back_targets:
                        if K is None:
                            K = c
                        elif K != c:
                            bad = True; break
                    elif t in addr_to_idx and hdr_idx <= addr_to_idx[t] <= last_idx:
                        succs.append(addr_to_idx[t])
                    else:
                        bad = True; break
                if ins.mnemonic != 'jmp':
                    if k + 1 > last_idx:
                        bad = True; break
                    succs.append(k + 1)
                for s in succs:
                    if s not in counts:
                        counts[s] = c
                        work.append(s)
                    elif counts[s] != c:
                        bad = True; break
            if bad or K is None:
                continue
            stride = K + 1
            if N % stride != 0:
                continue
            rounds = N // stride
            if not (2 <= rounds <= 1048576):
                continue
            ej_lbl = f'x86_l_{ej.addr:x}:'
            latch_lbl = f'x86_l_{latch_addr:x}:'
            l1_inc_lbl = f'x86_l_{l1_inc.addr:x}:'
            after_last_lbl = f'x86_l_{body[after_last_idx].addr:x}:'
            l1_je_stmt = _x86_find_jcc_stmt(text, 'X86_CC_E', l1_je.addr, exit_addr)
            if (l1_je_stmt is None or text.count(ej_lbl) != 1 or text.count(latch_lbl) != 1 or
                    text.count(l1_inc_lbl) != 1 or text.count(after_last_lbl) != 1):
                continue
            p_ej = text.find(ej_lbl)
            p_latch = text.find(latch_lbl, p_ej)
            p_l1_inc = text.find(l1_inc_lbl, p_latch)
            p_l1_je = text.find(l1_je_stmt, p_l1_inc)
            p_after_last = text.find(after_last_lbl, p_l1_je)
            if not (0 <= p_ej < p_latch <= p_l1_inc < p_l1_je < p_after_last):
                continue
            if 'bpf_for(' in text[p_ej:p_after_last]:
                continue
            iter_var = f'__x86_rs_iter_{hdr_addr:x}'
            orig_ej = text[p_ej + len(ej_lbl):p_latch]
            l1_end = p_l1_je + len(l1_je_stmt)
            orig_l1 = text[p_l1_inc + len(l1_inc_lbl):l1_end]
            repl_ej = (
                '\n#if defined(__bpf__) || defined(__BPF__)\n'
                '{\n'
                f'\tint {iter_var} = 0;\n'
                f'\tbpf_for({iter_var}, 0, {rounds}) {{\n'
                f'\tif ((__u32){iter_var} >= {rounds}U) break;\n'
                f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({ctr_reg}, (__u32){iter_var} * {stride}U, X86_WIDTH_32, 0);\n'
                f'\tif ((__u32){iter_var} != 0U)\n'
                f'\t\tX86_SIM_RUN_OP(X86_OP_CMP_IMM, {ctr_reg}, X86_REG_NONE, X86_WIDTH_32, 0, {N}ULL);\n'
                f'\tgoto x86_l_{hdr_addr:x};\n'
                '#else\n'
                + orig_ej +
                '\n#endif\n'
            )
            repl_l1 = (
                '\n#if defined(__bpf__) || defined(__BPF__)\n'
                '\tcontinue;\n'
                '#else\n'
                + orig_l1 +
                '\n#endif'
            )
            close = (
                '#if defined(__bpf__) || defined(__BPF__)\n'
                '\t}\n'
                f'\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({ctr_reg}, {N}U, X86_WIDTH_32, 0);\n'
                f'\tX86_SIM_RUN_OP(X86_OP_CMP_IMM, {ctr_reg}, X86_REG_NONE, X86_WIDTH_32, 0, {N}ULL);\n'
                f'\tgoto x86_l_{exit_addr:x};\n'
                '}\n'
                '#endif\n'
            )
            text = text[:p_after_last] + close + text[p_after_last:]
            text = text[:p_l1_inc + len(l1_inc_lbl)] + repl_l1 + text[l1_end:]
            text = text[:p_ej + len(ej_lbl)] + repl_ej + text[p_latch:]
    return text


def _x86_qword_copy_loops(text, bodies, *, isa, branch_sources):
    """Lower 8-byte indexed word-copy loops (64-bit and 32-bit index variants) to bpf_for.

    Pattern A (7 insns):
      hdr: mov idx64, ctr64
           mov tmp64, QWORD PTR [src+ctr64*1(+0x0)]
           mov QWORD PTR [dst+idx64*1(+0x0)], tmp64
           lea ctr64, [idx64+0x8]
           add idx64, 0x10
           cmp idx64, lim64
           jbe hdr

    Pattern B (8 insns):
      hdr: mov idx32, ctr32
           mov tmp64, QWORD PTR [src+idx64*1(+0x0)]
           mov QWORD PTR [dst+idx64*1(+0x0)], tmp64
           lea idx32, [ctr64+0x8]
           add ctr32, 0x10
           cmp ctr32, lim32
           mov ctr32, idx32
           jbe hdr
    """
    target = lambda i: (i.reloc_target if i.reloc_target is not None
                        else isa.branch_target(i.operands[0]))

    def is_qword_indexed_mem(op, expected_idx_reg):
        if not isa.is_mem(op) or isa.operand_width(op) != 64:
            return None
        base, ix, scale, disp = isa.parse_mem_terms(op)
        if disp != 0 or scale != 0 or base == 'X86_REG_NONE':
            return None
        if ix == expected_idx_reg:
            return base
        if base == expected_idx_reg and ix != 'X86_REG_NONE':
            return ix
        return None

    for body in bodies:
        addr_to_idx = {ins.addr: idx for idx, ins in enumerate(body)}
        non_nop = [idx for idx, ins in enumerate(body) if ins.mnemonic != 'nop']
        for nn_pos in range(len(non_nop) - 7):
            hdr_idx = non_nop[nn_pos]
            hdr = body[hdr_idx]
            hdr_srcs = branch_sources.get(hdr.addr, [])
            if len(hdr_srcs) != 1 or hdr_srcs[0][0] is not body:
                continue
            jbe = hdr_srcs[0][1]
            if jbe.mnemonic != 'jbe' or jbe.reloc_symbol is not None:
                continue
            jbe_idx = addr_to_idx[jbe.addr]
            nn_jbe = non_nop.index(jbe_idx)
            span = nn_jbe - nn_pos + 1
            if span not in (7, 8):
                continue
            seq = [body[non_nop[nn_pos + k]] for k in range(span)]
            if any(ins.reloc_symbol is not None for ins in seq):
                continue
            if any(branch_sources.get(ins.addr) for ins in seq[1:]):
                continue
            # Require entry zeroing of ctr immediately before hdr (skipping nops)
            if nn_pos < 1:
                continue
            prev_ins = body[non_nop[nn_pos - 1]]
            variant = None
            ctr_reg = idx_reg = lim_reg = None
            width_macro = None
            if span == 7 and [i.mnemonic for i in seq] == ['mov', 'mov', 'mov', 'lea', 'add', 'cmp', 'jbe']:
                i_copy, i_ld, i_st, i_lea, i_add, i_cmp, i_jbe = seq
                idx_ri = isa.reg_info(i_copy.operands[0])
                ctr_ri = isa.reg_info(i_copy.operands[1])
                ld_dst = isa.reg_info(i_ld.operands[0])
                st_src = isa.reg_info(i_st.operands[1])
                lea_dst = isa.reg_info(i_lea.operands[0])
                add_dst = isa.reg_info(i_add.operands[0])
                cmp0 = isa.reg_info(i_cmp.operands[0])
                cmp1 = isa.reg_info(i_cmp.operands[1])
                if not (idx_ri and ctr_ri and ld_dst and st_src and lea_dst and add_dst and cmp0 and cmp1):
                    continue
                if (idx_ri[1:] != (64, 0) or ctr_ri[1:] != (64, 0) or idx_ri[0] == ctr_ri[0] or
                        ld_dst[1:] != (64, 0) or st_src != ld_dst or
                        lea_dst != ctr_ri or add_dst != idx_ri or cmp0 != idx_ri or cmp1[1:] != (64, 0) or
                        not isa.is_int(i_add.operands[1]) or isa.parse_int(i_add.operands[1]) != 16):
                    continue
                src_base = is_qword_indexed_mem(i_ld.operands[1], ctr_ri[0])
                dst_base = is_qword_indexed_mem(i_st.operands[0], idx_ri[0])
                lb, lix, lsc, ldisp = isa.parse_mem_terms(i_lea.operands[1])
                if not (src_base and dst_base and lb == idx_ri[0] and lix == 'X86_REG_NONE' and ldisp == 8):
                    continue
                if cmp1[0] in {ctr_ri[0], idx_ri[0]}:
                    continue
                if (prev_ins.mnemonic == 'xor' and len(prev_ins.operands) == 2 and
                        prev_ins.operands[0] == prev_ins.operands[1]):
                    zri = isa.reg_info(prev_ins.operands[0])
                    if not (zri and zri[0] == ctr_ri[0] and zri[1] in (32, 64)):
                        continue
                else:
                    # Also allow 1 intervening non-ctr load (e.g. mov r8, [rsp+0x10] at 0xbb7)
                    ok_zero = False
                    for back in range(1, min(4, nn_pos + 1)):
                        bi = body[non_nop[nn_pos - back]]
                        if bi.mnemonic == 'xor' and len(bi.operands) == 2 and bi.operands[0] == bi.operands[1]:
                            zri = isa.reg_info(bi.operands[0])
                            if zri and zri[0] == ctr_ri[0] and zri[1] in (32, 64):
                                ok_zero = True; break
                        if _x86_writes_reg(bi, ctr_ri[0], isa=isa) or bi.mnemonic.startswith('j') or bi.mnemonic == 'call':
                            break
                        if branch_sources.get(bi.addr):
                            break
                    if not ok_zero:
                        continue
                variant = 'A'
                ctr_reg, idx_reg, lim_reg, width_macro = ctr_ri[0], idx_ri[0], cmp1[0], 'X86_WIDTH_64'
            elif span == 8 and [i.mnemonic for i in seq] == ['mov', 'mov', 'mov', 'lea', 'add', 'cmp', 'mov', 'jbe']:
                i_copy, i_ld, i_st, i_lea, i_add, i_cmp, i_movback, i_jbe = seq
                idx_ri = isa.reg_info(i_copy.operands[0])
                ctr_ri = isa.reg_info(i_copy.operands[1])
                ld_dst = isa.reg_info(i_ld.operands[0])
                st_src = isa.reg_info(i_st.operands[1])
                lea_dst = isa.reg_info(i_lea.operands[0])
                add_dst = isa.reg_info(i_add.operands[0])
                cmp0 = isa.reg_info(i_cmp.operands[0])
                cmp1 = isa.reg_info(i_cmp.operands[1])
                mb0 = isa.reg_info(i_movback.operands[0])
                mb1 = isa.reg_info(i_movback.operands[1])
                if not (idx_ri and ctr_ri and ld_dst and st_src and lea_dst and add_dst and cmp0 and cmp1 and mb0 and mb1):
                    continue
                if (idx_ri[1:] != (32, 0) or ctr_ri[1:] != (32, 0) or idx_ri[0] == ctr_ri[0] or
                        ld_dst[1:] != (64, 0) or st_src != ld_dst or
                        lea_dst != idx_ri or add_dst != ctr_ri or cmp0 != ctr_ri or cmp1[1:] != (32, 0) or
                        mb0 != ctr_ri or mb1 != idx_ri or
                        not isa.is_int(i_add.operands[1]) or isa.parse_int(i_add.operands[1]) != 16):
                    continue
                src_base = is_qword_indexed_mem(i_ld.operands[1], idx_ri[0])
                dst_base = is_qword_indexed_mem(i_st.operands[0], idx_ri[0])
                lb, lix, lsc, ldisp = isa.parse_mem_terms(i_lea.operands[1])
                if not (src_base and dst_base and lb == ctr_ri[0] and lix == 'X86_REG_NONE' and ldisp == 8):
                    continue
                if cmp1[0] in {ctr_ri[0], idx_ri[0]}:
                    continue
                ok_zero = False
                for back in range(1, min(4, nn_pos + 1)):
                    bi = body[non_nop[nn_pos - back]]
                    if bi.mnemonic == 'xor' and len(bi.operands) == 2 and bi.operands[0] == bi.operands[1]:
                        zri = isa.reg_info(bi.operands[0])
                        if zri and zri[0] == ctr_ri[0] and zri[1] in (32, 64):
                            ok_zero = True; break
                    if _x86_writes_reg(bi, ctr_ri[0], isa=isa) or bi.mnemonic.startswith('j') or bi.mnemonic == 'call':
                        break
                    if branch_sources.get(bi.addr):
                        break
                if not ok_zero:
                    continue
                variant = 'B'
                ctr_reg, idx_reg, lim_reg, width_macro = ctr_ri[0], idx_ri[0], cmp1[0], 'X86_WIDTH_32'
            else:
                continue

            after_idx = jbe_idx + 1
            while after_idx < len(body) and body[after_idx].mnemonic == 'nop':
                after_idx += 1
            if after_idx >= len(body):
                continue
            hdr_lbl = f'x86_l_{hdr.addr:x}:'
            after_lbl = f'x86_l_{body[after_idx].addr:x}:'
            jbe_stmt = _x86_find_jcc_stmt(text, 'X86_CC_BE', jbe.addr, hdr.addr)
            if jbe_stmt is None or text.count(hdr_lbl) != 1 or text.count(after_lbl) != 1:
                continue
            p_hdr = text.find(hdr_lbl)
            p_jbe = text.find(jbe_stmt, p_hdr)
            p_after = text.find(after_lbl, p_jbe)
            if not (0 <= p_hdr < p_jbe < p_after) or 'bpf_for(' in text[p_hdr:p_after] or 'bpf_probe_read_kernel(' in text[p_hdr:p_after]:
                continue
            orig_body = text[p_hdr + len(hdr_lbl):p_after]
            if orig_body.count(jbe_stmt) != 1:
                continue
            # Strip labels inside the duplicated fast-path body so no duplicate C labels exist!
            fast_body = orig_body.replace(jbe_stmt, '')
            fast_body = re.sub(r'^x86_l_[0-9a-f]+:\n', '', fast_body, flags=re.MULTILINE)
            tag = f'{hdr.addr:x}'
            lim_read = f'(__u32)X86_SIM_L_READ_REG({lim_reg})' if variant == 'B' else f'X86_SIM_L_READ_REG({lim_reg})'
            if variant == 'A':
                post_state = (
                    f'\t\t__u64 __wc_end_{tag} = (__wc_lim_{tag} >= 8ULL) ? __wc_lim_{tag} : 8ULL;\n'
                    f'\t\tasm volatile("%0 >>= 3\\n\\t%0 <<= 3" : "+r"(__wc_end_{tag}));\n'
                    f'\t\tX86_SIM_L_WRITE_REG_WIDTH({ctr_reg}, __wc_end_{tag}, X86_WIDTH_64);\n'
                    f'\t\tX86_SIM_L_WRITE_REG_WIDTH({idx_reg}, __wc_end_{tag} + 8ULL, X86_WIDTH_64);\n'
                    f'\t\tX86_SIM_RUN_OP(X86_OP_CMP_REG, {idx_reg}, {lim_reg}, X86_WIDTH_64, 0, 0);\n'
                )
            else:
                post_state = (
                    f'\t\t__u32 __wc_end_{tag} = __wc_n_{tag} * 8U;\n'
                    f'\t\tX86_SIM_L_WRITE_REG_WIDTH({ctr_reg}, (__u64)(__wc_end_{tag} + 8U), X86_WIDTH_32);\n'
                    f'\t\tX86_SIM_RUN_OP(X86_OP_CMP_REG, {ctr_reg}, {lim_reg}, X86_WIDTH_32, 0, 0);\n'
                    f'\t\tX86_SIM_L_WRITE_REG_WIDTH({idx_reg}, (__u64)__wc_end_{tag}, X86_WIDTH_32);\n'
                    f'\t\tX86_SIM_L_WRITE_REG_WIDTH({ctr_reg}, (__u64)__wc_end_{tag}, X86_WIDTH_32);\n'
                )
            fb_body = orig_body.replace(f'x86_l_{hdr.addr:x})', f'__wc_fb_{tag})')
            val_reg = ld_dst[0]
            val_write = (
                '' if val_reg in (ctr_reg, idx_reg) else
                f'\t\t\t\tX86_SIM_L_WRITE_REG_WIDTH({val_reg}, *(const volatile __u64 *)((const __u8 *)__wc_ds_{tag} + (__u64)(__wc_dn_{tag} - 8U)), X86_WIDTH_64);\n'
            )
            wc_fast = (
                '#ifdef X86_SIM_TAG_MAP_VALUE\n'
                f'\t\t__u8 __wc_st_{tag} = X86_SIM_L_REG_TAG({src_base});\n'
                f'\t\t__u8 __wc_dt_{tag} = X86_SIM_L_REG_TAG({dst_base});\n'
                f'\t\tif (__x86_sim_abi_kind != KPROG_ABI_KIND_SKB && !X86_SIM_L_LIVE_XDP() && '
                f'__wc_dt_{tag} == X86_SIM_TAG_MAP_VALUE && '
                f'(X86_SIM_L_TAG_KERNEL_MEMORY(__wc_st_{tag}) || __wc_st_{tag} == X86_SIM_TAG_MAP_VALUE)) {{\n'
                f'\t\t\t__u32 __wc_lo_{tag} = __wc_n_{tag} - 1U;\n'
                f'\t\t\t__asm__ volatile("" : "+r"(__wc_lo_{tag}) :: "memory");\n'
                f'\t\t\tif (__wc_lo_{tag} < 8192U) {{\n'
                f'\t\t\t\t__asm__ volatile("" : "+r"(__wc_lo_{tag}) :: "memory");\n'
                f'\t\t\t\t__u32 __wc_dn_{tag} = (__wc_lo_{tag} + 1U) << 3;\n'
                f'\t\t\t\tvoid *__wc_ds_{tag} = X86_SIM_L_REG_VALUE({dst_base});\n'
                f'\t\t\t\tX86_SIM_L_BARRIER_VAR(__wc_ds_{tag});\n'
                f'\t\t\t\tbpf_probe_read_kernel(__wc_ds_{tag}, __wc_dn_{tag}, X86_SIM_L_REG_VALUE({src_base}));\n'
                + val_write
                + post_state +
                f'\t\t\t\tgoto x86_l_{body[after_idx].addr:x};\n'
                '\t\t\t}\n'
                '\t\t}\n'
                '#endif\n'
            )
            replacement = (
                '\n#if defined(__bpf__) || defined(__BPF__)\n'
                '{\n'
                f'\t__u64 __wc_lim_{tag} = (__u64)({lim_read});\n'
                f'\tif ((__wc_lim_{tag} >> 16) == 0ULL) {{\n'
                f'\t\t__u32 __wc_n_{tag} = (__wc_lim_{tag} >= 8ULL) ? (__u32)(__wc_lim_{tag} >> 3) : 1U;\n'
                + wc_fast +
                f'\t\tint __wc_it_{tag} = 0;\n'
                f'\t\tbpf_for(__wc_it_{tag}, 0, __wc_n_{tag}) {{\n'
                f'\t\t\tif ((__u32)__wc_it_{tag} >= __wc_n_{tag}) break;\n'
                f'\t\t\tX86_SIM_L_WRITE_REG_WIDTH({ctr_reg}, (__u64)(__u32)__wc_it_{tag} * 8ULL, {width_macro});\n'
                + fast_body +
                '\t\t}\n'
                + post_state +
                f'\t\tgoto x86_l_{body[after_idx].addr:x};\n'
                '\t}\n'
                '}\n'
                '#endif\n'
                f'__wc_fb_{tag}: ;\n'
                + fb_body
            )
            text = text[:p_hdr + len(hdr_lbl)] + replacement + text[p_after:]
    return text


def x86_counted_iterator_loops(text, bodies, *, isa):
    """Lower non-nested counted native loops (pointer-stride, bounded-guard inner, fixed outer) to bpf_for."""
    branch_sources = _x86_collect_branch_sources(bodies, isa=isa)
    lowered_ranges = []
    text = _x86_ptr_stride_loops(text, bodies, isa=isa, branch_sources=branch_sources, lowered_ranges=lowered_ranges)
    text = _x86_bounded_guard_inner_loops(text, bodies, isa=isa, branch_sources=branch_sources, skip_ranges=lowered_ranges)
    text = _x86_countdown_setb_loops(text, bodies, isa=isa, branch_sources=branch_sources)
    text = _x86_two_latch_counted_loops(text, bodies, isa=isa, branch_sources=branch_sources)
    text = _x86_rotated_stride_counted_loops(text, bodies, isa=isa, branch_sources=branch_sources)
    text = _x86_qword_copy_loops(text, bodies, isa=isa, branch_sources=branch_sources)
    return text


def x86_affine_ranges(text, bodies, *, isa, rodata_blobs=None):
    """Pass 2: express an existing affine unsigned guard on its source value."""
    for register in ('X86_RDI', 'X86_RSI'):
        for addr in x86_dead_rdi_joins(bodies, isa=isa, register=register):
            marker = f'x86_l_{addr:x}:\n'
            text = text.replace(marker, marker +
                                f'\tX86_SIM_L_WRITE_REG_PTR({register}, (void *)0);\n', 1)
    if len(bodies) > 1:
        for register in ('X86_RAX', 'X86_RCX', 'X86_RDX', 'X86_R8', 'X86_R9', 'X86_R10', 'X86_R11'):
            for addr in x86_dead_rdi_joins(bodies, isa=isa, register=register, min_preds=3):
                marker = f'x86_l_{addr:x}:\n'
                text = text.replace(marker, marker +
                                    f'\tX86_SIM_L_WRITE_REG_PTR({register}, (void *)0);\n', 1)
    insns = [insn for body in bodies for insn in body]
    incoming = set()
    for insn in insns:
        if insn.mnemonic.startswith('j') or insn.mnemonic == 'call':
            if insn.operands and isa.has_direct_branch_target(insn.operands[0]):
                incoming.add(insn.reloc_target if insn.reloc_target is not None
                             else isa.branch_target(insn.operands[0]))
        if insn.code_table is not None:
            incoming.update(target for _, target in insn.code_table)
        address = isa.code_address(insn)
        if address is not None:
            incoming.add(address)
    text = _x86_rodata_table_loads(text, bodies, isa=isa, rodata_blobs=rodata_blobs)
    text = x86_copy_offset_induction(text, bodies, isa=isa, incoming=incoming)
    text = x86_counted_iterator_loops(text, bodies, isa=isa)
    text = x86_ku_probe_jns_barriers(text, bodies, isa=isa, incoming=incoming)
    for body in bodies:
        for lea, cmp, branch in zip(body, body[1:], body[2:]):
            if (lea.mnemonic != 'lea' or len(lea.operands) != 2 or
                    cmp.mnemonic != 'cmp' or len(cmp.operands) != 2 or
                    branch.mnemonic != 'jb' or
                    cmp.addr in incoming or branch.addr in incoming or
                    lea.reloc_symbol is not None):
                continue
            dst = isa.reg_info(lea.operands[0])
            if (dst is None or dst[1:] != (32, 0) or
                    isa.reg_info(cmp.operands[0]) != dst or
                    not isa.is_int(cmp.operands[1])):
                continue
            base, index, scale, offset = isa.parse_mem_terms(lea.operands[1])
            if base in {'X86_REG_NONE', dst[0]} or index != 'X86_REG_NONE':
                continue
            # Unsigned (v+c) >= k is [k-c, UINT32_MAX-c] modulo 2^32.
            # Represent its inverse only when this interval does not wrap.
            mask = (1 << 32) - 1
            limit = isa.parse_int(cmp.operands[1]) & mask
            low, high = (limit - offset) & mask, (mask - offset) & mask
            if limit == 0 or low > high:
                continue
            target = (branch.reloc_target if branch.reloc_target is not None
                      else isa.branch_target(branch.operands[0]))
            pattern = (rf'\tX86_SIM_X86_(?:SUB_)?JCC\(X86_CC_B, '
                       rf'0x{branch.addr:x}, 0x{target:x}, x86_l_{target:x}\);')
            replacement = '\n'.join([
                '\t{',
                f'\t\t__u32 __x86_affine = (__u32)X86_SIM_L_READ_REG({base});',
                f'\t\tif (__x86_affine < {low}U) goto x86_l_{target:x};',
                # Keep LLVM from folding two bounds back into v+c < k.
                '\t\tasm volatile("" : : "r"(__x86_affine));',
                f'\t\tif (__x86_affine > {high}U) goto x86_l_{target:x};',
                '\t\tKPROG_C_MEMORY_BARRIER();',
                '\t}',
            ])
            text = re.sub(pattern, lambda match: replacement, text)

    # A byte guard can drop bit zero when its threshold is even. Keep the
    # complete low-bit value through the immediately following byte shift.
    # The original comparison and architectural byte result are unchanged.
    for body in bodies:
        for move, maskop, cmp, branch, shift in zip(
                body, body[1:], body[2:], body[3:], body[4:]):
            if ([i.mnemonic for i in (move, maskop, cmp, branch, shift)] !=
                    ['mov', 'and', 'cmp', 'jb', 'shl'] or
                    any(i.addr in incoming for i in (maskop, cmp, branch, shift)) or
                    any(len(i.operands) != 2 for i in (move, maskop, cmp, shift)) or
                    any(not isa.is_int(i.operands[1]) for i in (maskop, cmp, shift))):
                continue
            source, copied = isa.reg_info(move.operands[1]), isa.reg_info(move.operands[0])
            lane = isa.reg_info(maskop.operands[0])
            if (source is None or copied is None or lane is None or
                    source[1:] != (32, 0) or copied[1:] != (32, 0) or
                    source[0] == copied[0] or lane != (copied[0], 8, 0) or
                    isa.reg_info(cmp.operands[0]) != lane or
                    isa.reg_info(shift.operands[0]) != (source[0], 8, 0) or
                    shift.effects.flags_written):
                continue
            mask, limit, count = (isa.parse_int(i.operands[1]) for i in (maskop, cmp, shift))
            full = mask | 1
            if (mask <= 0 or mask > 254 or mask & 1 or full & (full + 1) or
                    limit <= 0 or limit > mask or limit & 1 or
                    count <= 0 or count >= 8 or full << count > 255):
                continue
            target = (branch.reloc_target if branch.reloc_target is not None
                      else isa.branch_target(branch.operands[0]))
            variable = f'__x86_masked_{branch.addr:x}'
            guard = (rf'\tX86_SIM_X86_(?:SUB_)?JCC\(X86_CC_B, '
                     rf'0x{branch.addr:x}, 0x{target:x}, x86_l_{target:x}\);')
            operation = (f'\tX86_SIM_RUN_OP(X86_OP_ALU_IMM, {source[0]}, '
                         f'X86_REG_NONE, X86_WIDTH_8, X86_ALU_SHL, {count}ULL);')
            if not re.search(guard, text) or operation not in text:
                continue
            replacement = '\n'.join([
                '\t{',
                f'\t\t__u32 {variable} = X86_SIM_L_READ_REG({source[0]});',
                f'\t\tasm volatile("%0 = %0" : "+r"({variable}));',
                f'\t\t{variable} &= {full}U;',
                f'\t\tif ({variable} < {limit}U) goto x86_l_{target:x};',
            ])
            text = re.sub(guard, lambda match: replacement, text, count=1)
            # High byte bits and the guarded low bits occupy disjoint lanes.
            value = (f'((X86_SIM_L_READ_REG({source[0]}) << {count}) & '
                     f'{255 ^ (full << count)}U) | ({variable} << {count})')
            replacement = (f'\t\tX86_SIM_L_WRITE_REG_WIDTH_SHIFT({source[0]}, '
                           f'{value}, X86_WIDTH_8, 0);\n\t}}')
            # Select this native instruction, rather than another equal shift.
            begin = text.index(f'x86_l_{shift.addr:x}:')
            stop = text.find('\nx86_l_', begin + 1)
            if stop < 0: stop = len(text)
            section = text[begin:stop]
            text = text[:begin] + section.replace(operation, replacement, 1) + text[stop:]
    # When movl %src32, %dst32 is followed by cmpl $imm, %src32 and an unsigned
    # branch, both 32-bit lanes hold the same value. Branch on dst32 so the
    # verifier narrows dst32's SSA id directly (flags from cmpl remain intact).
    cc_ops = {'jb': ('X86_CC_B', '<'), 'jbe': ('X86_CC_BE', '<='),
              'ja': ('X86_CC_A', '>'), 'jae': ('X86_CC_AE', '>=')}
    for body in bodies:
        for move, cmp, branch in zip(body, body[1:], body[2:]):
            if (move.mnemonic != 'mov' or len(move.operands) != 2 or
                    cmp.mnemonic != 'cmp' or len(cmp.operands) != 2 or
                    branch.mnemonic not in cc_ops or
                    cmp.addr in incoming or branch.addr in incoming or
                    not isa.is_int(cmp.operands[1])):
                continue
            src = isa.reg_info(move.operands[1])
            dst = isa.reg_info(move.operands[0])
            if (src is None or dst is None or
                    src[1:] != (32, 0) or dst[1:] != (32, 0) or
                    src[0] == dst[0] or isa.reg_info(cmp.operands[0]) != src):
                continue
            imm = isa.parse_int(cmp.operands[1]) & 0xffffffff
            cc, op = cc_ops[branch.mnemonic]
            target = (branch.reloc_target if branch.reloc_target is not None
                      else isa.branch_target(branch.operands[0]))
            pattern = (rf'\tX86_SIM_X86_(?:SUB_)?JCC\({cc}, '
                       rf'0x{branch.addr:x}, 0x{target:x}, x86_l_{target:x}\);')
            replacement = (f'\tif ((__u32)X86_SIM_L_READ_REG({dst[0]}) {op} {imm}U) '
                           f'goto x86_l_{target:x};')
            text = re.sub(pattern, lambda match: replacement, text, count=1)
    # Prevent LLVM from constant-folding a PTR_TO_CTX (X86_SIM_TAG_ABI)
    # register to literal 0 on the taken/fallthrough edge of testq %r, %r;
    # je/jne target, which would drop the ctx pointer type before bpf_tail_call.
    for body in bodies:
        for test, branch in zip(body, body[1:]):
            if (test.mnemonic != 'test' or len(test.operands) != 2 or
                    test.operands[0] != test.operands[1] or
                    branch.mnemonic not in {'je', 'jne'} or
                    branch.addr in incoming):
                continue
            reg = isa.reg_info(test.operands[0])
            if reg is None or reg[1:] != (64, 0):
                continue
            cc = 'X86_CC_E' if branch.mnemonic == 'je' else 'X86_CC_NE'
            op = '==' if branch.mnemonic == 'je' else '!='
            target = (branch.reloc_target if branch.reloc_target is not None
                      else isa.branch_target(branch.operands[0]))
            pattern = (rf'\tX86_SIM_X86_(?:SUB_)?JCC\({cc}, '
                       rf'0x{branch.addr:x}, 0x{target:x}, x86_l_{target:x}\);')
            def _abi_jcc(match, r=reg[0], o=op, t=target):
                orig = match.group(0)
                return '\n'.join([
                    f'\tif (X86_SIM_L_REG_TAG({r}) == X86_SIM_TAG_ABI) {{',
                    f'\t\t__u64 __x86_abi_z = X86_SIM_L_READ_REG({r});',
                    '\t\tKPROG_C_VALUE_BARRIER_VAR(__x86_abi_z);',
                    f'\t\tif (__x86_abi_z {o} 0ULL) goto x86_l_{t:x};',
                    '\t} else {',
                    f'\t{orig}',
                    '\t}',
                ])
            text = re.sub(pattern, _abi_jcc, text, count=1)
    # (a | b) >> 32 == 0 is exactly a <= UINT32_MAX && b <= UINT32_MAX.
    # Keep the two facts on their original registers across a low-word read.
    for body in bodies:
        for move, combine, shift, branch in zip(body, body[1:], body[2:], body[3:]):
            if ([i.mnemonic for i in (move, combine, shift, branch)] !=
                    ['mov', 'or', 'shr', 'je'] or
                    any(i.addr in incoming for i in (combine, shift, branch)) or
                    any(len(i.operands) != 2 for i in (move, combine, shift))):
                continue
            scratch = isa.reg_info(move.operands[0])
            left = isa.reg_info(move.operands[1])
            right = isa.reg_info(combine.operands[1])
            if (scratch is None or left is None or right is None or
                    any(r[1:] != (64, 0) for r in (scratch, left, right)) or
                    scratch[0] in {left[0], right[0]} or
                    isa.reg_info(combine.operands[0]) != scratch or
                    isa.reg_info(shift.operands[0]) != scratch or
                    not isa.is_int(shift.operands[1]) or
                    isa.parse_int(shift.operands[1]) != 32):
                continue
            target = (branch.reloc_target if branch.reloc_target is not None
                      else isa.branch_target(branch.operands[0]))
            pattern = (rf'\tX86_SIM_X86_(?:SUB_)?JCC\(X86_CC_E, '
                       rf'0x{branch.addr:x}, 0x{target:x}, x86_l_{target:x}\);')
            replacement = '\n'.join([
                '\t{',
                f'\t\t__u64 __x86_left = X86_SIM_L_READ_REG({left[0]});',
                f'\t\t__u64 __x86_right = X86_SIM_L_READ_REG({right[0]});',
                '\t\tif (__x86_left <= 4294967295ULL) {',
                '\t\t\tasm volatile("" : : "r"(__x86_left));',
                f'\t\t\tif (__x86_right <= 4294967295ULL) goto x86_l_{target:x};',
                '\t\t}',
                '\t}',
            ])
            text = re.sub(pattern, lambda match: replacement, text)

    from x86_word_copy import lower_word_copies
    return lower_word_copies(text, bodies, isa=isa, incoming=incoming)


def arm64_stack_aliases_excluded(all_insns, targets_by_addr, *, isa):
    """Pass 2: carry external helper result provenance into arena alias facts."""
    # Each call in this set returns a scalar or external kernel/map storage.
    # Its output-buffer writes retain the destination-aware tag transfer.
    # Other helpers keep conservative invalidation for opaque stack aliases.
    nonalias_calls = {
        "bpf_map_lookup_elem", "bpf_map_lookup_percpu_elem", "bpf_map_update_elem",
        "bpf_map_delete_elem", "bpf_tail_call", "bpf_get_current_pid_tgid",
        "bpf_get_current_uid_gid", "bpf_get_current_comm", "bpf_get_current_task",
        "bpf_get_current_task_btf", "bpf_get_prandom_u32", "bpf_get_smp_processor_id",
        "bpf_ktime_get_ns", "bpf_ktime_get_boot_ns", "bpf_probe_read",
        "bpf_probe_read_user", "bpf_probe_read_kernel", "bpf_probe_read_str",
        "bpf_probe_read_user_str", "bpf_probe_read_kernel_str", "bpf_get_stackid",
        "bpf_get_stack", "bpf_send_signal", "bpf_perf_event_output",
        "bpf_ringbuf_output", "bpf_ringbuf_reserve", "bpf_ringbuf_submit",
        "bpf_ringbuf_discard", "bpf_trace_printk", "bpf_trace_vprintk",
        "bpf_sk_lookup_udp", "bpf_sk_fullsock", "bpf_skc_lookup_tcp",
        "bpf_this_cpu_ptr", "bpf_get_current_cgroup_id", "bpf_copy_from_user",
        # The scalar result cannot alias the arena; the callback wrapper
        # invalidates saved scalar values after callback writes.
        "bpf_loop",
        # The pt_regs object belongs to the kernel task, outside the private arena.
        "bpf_task_pt_regs",
    }
    called_helpers = {i.reloc_symbol for i in all_insns if isa.is_helper_symbol(i.reloc_symbol)}
    called_helpers.update(isa.HELPER_IDENTS[target] for targets in targets_by_addr.values()
                          for kind, target in targets if kind == "scalar")
    return called_helpers <= nonalias_calls


class Arm64RangeProvenance:
    """Pass 2 source facts and their existing arm64 representation, in order."""

    def __init__(self, isa, insns, incoming, headlen_incoming, targets_by_addr,
                 all_addrs, next_by_addr, rodata_idents, reloc_idents, *, packet, bindings, source_states=None,
                 rodata_blobs=None):
        self.isa = isa
        self.insns, self.incoming = insns, incoming
        self.headlen_incoming = headlen_incoming
        self.all_addrs, self.next_by_addr = all_addrs, next_by_addr
        self.targets_by_addr = targets_by_addr
        self.rodata_idents, self.reloc_idents = rodata_idents, reloc_idents
        self.rodata_blobs = {
            sym: (val if isinstance(val, bytes) else val[0].to_bytes(8, 'little') + val[1].to_bytes(8, 'little'))
            for sym, val in (rodata_blobs or {}).items()
        }
        self.rodata_u32_tables = self._build_rodata_u32_tables()
        self.skb_ends = {}
        headlen = self.entry_skb_headlen_branch(insns, headlen_incoming) if packet else None
        guards = self.skb_headlen_guards(insns, headlen_incoming, targets_by_addr) if packet else []
        if headlen is not None:
            guards = [(*headlen, ()), *(g for g in guards if g[0] != headlen[0])]
        self.branches = {g[0]: g for g in guards}
        self.loads = {g[3]: g for g in guards}
        self.intervals = self.map_value_intervals(insns, bindings, targets_by_addr)
        self.zero_tails = self.stack_string_zero_tails(source_states or {})
        # False is the native layout analysis's must fact for non-stack values.
        # Packet ABI writes have separate storage semantics.
        self.nonstack_fills = {pc for (context, pc), state in (source_states or {}).items()
                              if state.aliases[0] is False} if not packet and not any(
                                  context for context, _ in (source_states or {})) else set()
        # Other callback PCs do not erase this PC's unique top-level facts.
        # A PC shared with callbacks keeps its original representation.
        callback_pcs = {pc for context, pc in (source_states or {}) if context}
        self.nonstack_states = {pc: state for (context, pc), state in (source_states or {}).items()
                                if not context and pc not in callback_pcs}

        self.nonstack_fill_bounds = {}
        for pc in self.nonstack_fills:
            bounds = [state.maxima[2] for (_, addr), state in (source_states or {}).items()
                      if addr == pc]
            if bounds and all(bound is not None and bound <= (1 << 23) for bound in bounds):
                self.nonstack_fill_bounds[pc] = max(bounds)

    def _build_rodata_u32_tables(self):
        if not self.rodata_blobs or not self.insns:
            return {}
        # Build basic blocks and CFG successors for forward must-equal dataflow
        # tracking registers proven equal to (rodata_symbol, byte_addend).
        TOP = object()
        BOT = None
        addr_to_idx = {insn.addr: i for i, insn in enumerate(self.insns)}
        starts = {0}
        for i, insn in enumerate(self.insns):
            if insn.addr in self.incoming:
                starts.add(i)
            if (insn.mnemonic in {'b', 'cbz', 'cbnz', 'tbz', 'tbnz', 'ret', 'br'}
                    or insn.mnemonic.startswith('b.')):
                if i + 1 < len(self.insns):
                    starts.add(i + 1)
        block_starts = sorted(starts)
        block_id = {s: bi for bi, s in enumerate(block_starts)}
        blocks = []
        succs = []
        for bi, s in enumerate(block_starts):
            e = block_starts[bi + 1] if bi + 1 < len(block_starts) else len(self.insns)
            blocks.append(self.insns[s:e])
            last = self.insns[e - 1]
            out = set()
            if last.mnemonic in {'b', 'cbz', 'cbnz', 'tbz', 'tbnz'} or last.mnemonic.startswith('b.'):
                if not last.reloc_symbol and last.operands:
                    t = self.isa.branch_target(last.operands[-1])
                    if t in addr_to_idx and addr_to_idx[t] in block_id:
                        out.add(block_id[addr_to_idx[t]])
            if last.mnemonic not in {'b', 'ret', 'br'} and e < len(self.insns):
                out.add(bi + 1)
            succs.append(out)
        non_writers = {'str', 'strb', 'strh', 'stp', 'cmp', 'cmn', 'tst',
                       'cbz', 'cbnz', 'tbz', 'tbnz', 'b', 'ret', 'nop', 'br'}

        def step_block(bi, st_in):
            st = dict(st_in)
            for insn in blocks[bi]:
                if insn.mnemonic == 'adrp' and insn.operands and insn.reloc_symbol in self.rodata_blobs:
                    st[insn.operands[0]] = (insn.reloc_symbol, insn.reloc_addend or 0)
                elif insn.mnemonic == 'add' and len(insn.operands) == 3:
                    dst, src_op, op2 = insn.operands
                    if insn.reloc_symbol in self.rodata_blobs:
                        st[dst] = (insn.reloc_symbol, insn.reloc_addend or 0)
                    elif isinstance(st.get(src_op), tuple) and op2.startswith('#'):
                        sym, off = st[src_op]
                        st[dst] = (sym, off + self.isa.parse_imm(op2))
                    else:
                        st[dst] = BOT
                elif insn.mnemonic == 'mov' and len(insn.operands) == 2 and insn.operands[0].startswith('x'):
                    st[insn.operands[0]] = st.get(insn.operands[1], BOT)
                elif insn.mnemonic in {'bl', 'blr'}:
                    for r in range(19):
                        st[f'x{r}'] = BOT
                elif insn.operands and insn.mnemonic not in non_writers and not insn.mnemonic.startswith('b.'):
                    op0 = insn.operands[0]
                    if len(op0) >= 2 and op0[0] in ('w', 'x') and op0[1:].isdigit():
                        st['x' + op0[1:]] = BOT
                    if insn.mnemonic == 'ldp' and len(insn.operands) >= 2:
                        op1 = insn.operands[1]
                        if len(op1) >= 2 and op1[0] in ('w', 'x') and op1[1:].isdigit():
                            st['x' + op1[1:]] = BOT
            return st

        in_states = [None] * len(blocks)
        in_states[0] = {f'x{r}': BOT for r in range(31)}
        work = [0]
        in_work = {0}
        while work:
            bi = work.pop()
            in_work.remove(bi)
            out_st = step_block(bi, in_states[bi])
            for si in succs[bi]:
                cur = in_states[si]
                if cur is None:
                    in_states[si] = dict(out_st)
                    if si not in in_work:
                        work.append(si); in_work.add(si)
                else:
                    changed = False
                    for r, v in out_st.items():
                        cv = cur.get(r, BOT)
                        nv = cv if cv == v else BOT
                        if nv != cv:
                            cur[r] = nv
                            changed = True
                    if changed and si not in in_work:
                        work.append(si); in_work.add(si)

        tables = {}
        for bi, blk in enumerate(blocks):
            if in_states[bi] is None:
                continue
            st = dict(in_states[bi])
            for insn in blk:
                if (insn.mnemonic == 'ldr' and len(insn.operands) == 2
                        and insn.operands[0].startswith('w')
                        and insn.operands[1].endswith(']')):
                    mem = self.isa.parse_mem(insn.operands, 1)
                    if (mem.flags == 0 and mem.offset == 0
                            and mem.index != 'ARM64_REG_NONE'
                            and mem.mod == 'ARM64_MOD_LSL' and mem.shift == 2
                            and mem.base.startswith('ARM64_X')):
                        base_x = 'x' + mem.base.removeprefix('ARM64_X')
                        fact = st.get(base_x)
                        if isinstance(fact, tuple):
                            sym, addend = fact
                            raw = self.rodata_blobs[sym]
                            if 0 <= addend < len(raw):
                                tail = raw[addend:]
                                count = len(tail) // 4
                                if 1 <= count <= 64:
                                    vals = [int.from_bytes(tail[4*k:4*k+4], 'little') for k in range(count)]
                                    by_val = {}
                                    for k, v in enumerate(vals):
                                        if v != 0:
                                            by_val[v] = by_val.get(v, 0) | (1 << k)
                                    if len(by_val) <= 8:
                                        tables[insn.addr] = (
                                            self.rodata_idents[sym], addend,
                                            self.isa.reg_const(insn.operands[0]),
                                            mem.base, mem.index, count, sorted(by_val.items()),
                                        )
                # Update state for this insn
                if insn.mnemonic == 'adrp' and insn.operands and insn.reloc_symbol in self.rodata_blobs:
                    st[insn.operands[0]] = (insn.reloc_symbol, insn.reloc_addend or 0)
                elif insn.mnemonic == 'add' and len(insn.operands) == 3:
                    dst, src_op, op2 = insn.operands
                    if insn.reloc_symbol in self.rodata_blobs:
                        st[dst] = (insn.reloc_symbol, insn.reloc_addend or 0)
                    elif isinstance(st.get(src_op), tuple) and op2.startswith('#'):
                        sym, off = st[src_op]
                        st[dst] = (sym, off + self.isa.parse_imm(op2))
                    else:
                        st[dst] = BOT
                elif insn.mnemonic == 'mov' and len(insn.operands) == 2 and insn.operands[0].startswith('x'):
                    st[insn.operands[0]] = st.get(insn.operands[1], BOT)
                elif insn.mnemonic in {'bl', 'blr'}:
                    for r in range(19):
                        st[f'x{r}'] = BOT
                elif insn.operands and insn.mnemonic not in non_writers and not insn.mnemonic.startswith('b.'):
                    op0 = insn.operands[0]
                    if len(op0) >= 2 and op0[0] in ('w', 'x') and op0[1:].isdigit():
                        st['x' + op0[1:]] = BOT
                    if insn.mnemonic == 'ldp' and len(insn.operands) >= 2:
                        op1 = insn.operands[1]
                        if len(op1) >= 2 and op1[0] in ('w', 'x') and op1[1:].isdigit():
                            st['x' + op1[1:]] = BOT
        return tables

    def stack_string_zero_tails(self, source_states):
        """Pass 2: propagate native terminating-zero facts into byte-copy values.

        A fact says some byte in a fixed private interval is zero. Joins require
        it on every path; overlapping stores and unknown aliases erase it. At
        the last byte of a zero-based copy, earlier bytes were nonzero, so the
        original read's value is zero. No path or memory bound is added.
        """
        isa, insns = self.isa, self.insns
        if not source_states or any(context for context, _ in source_states):
            return {}
        states = {pc: value for (_, pc), value in source_states.items()}
        if any(i.mnemonic in {'br', 'blr'} or
               i.mnemonic == 'bl' and not i.reloc_symbol for i in insns):
            return {}
        by = {i.addr: i for i in insns}
        edges, parents = {}, {i.addr: set() for i in insns}
        for i in insns:
            successors = [] if i.mnemonic in {'ret', 'b'} else [i.addr + 4]
            if i.mnemonic == 'b' or i.mnemonic.startswith('b.') or i.mnemonic in {'cbz', 'cbnz', 'tbz', 'tbnz'}:
                successors.append(isa.branch_target(i.operands[-1]))
            edges[i.addr] = [pc for pc in successors if pc in by]
            for pc in edges[i.addr]: parents[pc].add(i.addr)

        def location(i):
            state = states.get(i.addr)
            n = next((n for n, a in enumerate(i.operands) if a.startswith('[')), None)
            if state is None or n is None: return None
            mem = isa.parse_mem(i.operands, n)
            r = 31 if mem.base == 'ARM64_SP' else int(mem.base.removeprefix('ARM64_X'))
            origin = state.aliases[r]
            if origin is False: return None if state.ghost[r] else False
            if type(origin) is not int or mem.index != 'ARM64_REG_NONE': return None
            return origin + (0 if mem.flags & 2 else mem.offset)

        def width(i):
            if i.mnemonic in {'strb', 'sturb'}: return 1
            if i.mnemonic in {'strh', 'sturh'}: return 2
            return {'q': 16, 'd': 8, 's': 4, 'h': 2, 'b': 1}.get(i.operands[0][0],
                    8 if i.operands[0].startswith('x') else 4)

        folds = {}
        for n in range(1, len(insns) - 7):
            w = insns[n-1:n+8]
            if [i.mnemonic for i in w] != ['mov', 'cmp', 'b.eq', 'add', 'ldrb', 'tst', 'strb', 'mov', 'b.ne']:
                continue
            init, cmp, exit, step, load, test, store, advance, back = w
            counter = cmp.operands[0]
            if ([len(i.operands) for i in w] != [2, 2, 1, 3, 2, 2, 2, 2, 1]
                    or not counter.startswith('x') or not step.operands[0].startswith('x')
                    or len({isa.reg_const(r) for r in (counter, step.operands[0], load.operands[0])}) != 3
                    or any(i.addr != init.addr+4*j for j, i in enumerate(w))
                    or isa.branch_target(exit.operands[0]) in {i.addr for i in w}):
                continue
            if not (len(cmp.operands) == 2 and cmp.operands[1].startswith('#')
                    and init.operands == (counter, 'xzr')
                    and step.operands[1:] == (counter, '#0x1')
                    and advance.operands == (counter, step.operands[0])
                    and test.operands == (load.operands[0], '#0xff')
                    and store.operands[0] == load.operands[0]
                    and isa.branch_target(back.operands[0]) == cmp.addr
                    and parents[cmp.addr] == {init.addr, back.addr}
                    and all(parents[b.addr] == {a.addr} for a, b in zip(w[1:], w[2:]))
                    and load.operands[1].endswith(', '+counter+']')
                    and store.operands[1].endswith(', '+counter+']')):
                continue
            state = states.get(load.addr)
            if state is None: continue
            mem = isa.parse_mem(load.operands, 1)
            source = state.aliases[int(mem.base.removeprefix('ARM64_X'))]
            if type(source) is not int: continue
            dst = isa.parse_mem(store.operands, 1).base
            dr = int(dst.removeprefix('ARM64_X'))
            if state.aliases[dr] is not False or state.ghost[dr]: continue
            # Candidate lengths come from P's literal byte-zero stores.
            lasts = sorted({location(i)-source for i in insns
                            if i.mnemonic == 'strb' and i.operands[0] == 'wzr'
                            and type(location(i)) is int and 0 <= location(i)-source < isa.parse_imm(cmp.operands[1])})
            for last in lasts:
                if type(state.aliases[31]) is not int or not state.aliases[31] <= source <= source+last < 0:
                    continue
                def overlaps(at, size):
                    return at is None or type(at) is not bool and at <= source+last and at+size > source
                def transfer(i, fact):
                    if i.mnemonic in {'bl', 'blr'}:
                        if i.reloc_symbol in {'bpf_map_lookup_elem', 'bpf_map_delete_elem', 'bpf_perf_event_output'}:
                            return fact
                        if i.reloc_symbol in {'bpf_probe_read', 'bpf_probe_read_user', 'bpf_probe_read_kernel',
                                              'bpf_probe_read_str', 'bpf_probe_read_user_str', 'bpf_probe_read_kernel_str',
                                              'memset', 'memcpy'}:
                            st = states.get(i.addr)
                            return fact and st is not None and st.aliases[0] is False and not st.ghost[0]
                        return False
                    if any(a in {'sp', 'wsp'} for a in i.operands[:1]) and i.mnemonic not in {'cmp', 'cmn'}:
                        return False
                    memory = any(a.startswith('[') for a in i.operands)
                    if memory:
                        m = isa.parse_mem(i.operands, next(n for n, a in enumerate(i.operands) if a.startswith('[')))
                        if m.base == 'ARM64_SP' and m.flags: return False
                    if not memory or i.mnemonic in {'ldr', 'ldrb', 'ldrh', 'ldrsb', 'ldrsh', 'ldrsw',
                                                      'ldur', 'ldurb', 'ldurh', 'ldursb', 'ldursh', 'ldursw', 'ldp'}: return fact
                    if i.mnemonic not in {'str', 'strb', 'strh', 'stur', 'sturb', 'sturh', 'stp'}: return False
                    at, size = location(i), width(i)
                    pair = i.mnemonic == 'stp'
                    if overlaps(at, size*(2 if pair else 1)): fact = False
                    if type(at) is int:
                        for j in range(2 if pair else 1):
                            if i.operands[j] in {'xzr', 'wzr'} and overlaps(at+j*size, size): fact = True
                    return fact
                facts = {insns[0].addr: False}; queue = deque(facts)
                while queue:
                    pc = queue.popleft(); i = by[pc]; out = transfer(i, facts[pc])
                    for dest in edges[pc]:
                        value = out
                        # LDRB/TST/STRB/BEQ stores the tested zero on the taken edge.
                        if i.mnemonic == 'b.eq' and dest == isa.branch_target(i.operands[0]):
                            prev = by.get(pc-4); tst = by.get(pc-8)
                            if (prev and tst and prev.mnemonic == 'strb' and tst.mnemonic == 'tst'
                                    and tst.operands == (prev.operands[0], '#0xff')
                                    and parents[pc] == {pc-4} and parents[pc-4] == {pc-8}
                                    and type(location(prev)) is int and overlaps(location(prev), 1)):
                                value = True
                        merged = value if dest not in facts else facts[dest] and value
                        if dest not in facts or merged != facts[dest]: facts[dest] = merged; queue.append(dest)

                if facts.get(load.addr):
                    folds[load.addr] = (counter, load.operands[0], last)
                    break
        return folds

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
        comparison_flipped = False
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
            if guard is None and op in {"b.cs", "b.hs", "b.cc", "b.lo", "b.hi", "b.ls", "b.ne"}:
                if comparison is None or (not joined and self.isa.branch_target(args[0]) <= insn.addr):
                    return None
                if comparison_flipped:
                    if op not in {"b.hi", "b.ls"}:
                        return None
                else:
                    if op == "b.ls":
                        return None
                    if op == "b.ne" and (data_register is None or not isinstance(comparison, int)):
                        return None
                    if op == "b.hi" and not isinstance(comparison, int):
                        return None
                if isinstance(comparison, str) and (index < 2 or insns[index - 2].mnemonic != "cmp"):
                    return None
                at_least = (op == "b.ls") if comparison_flipped else (op in {"b.cs", "b.hs", "b.hi"})
                if op == "b.hi" and not comparison_flipped:
                    comparison += 1
                if data_register is not None:
                    if index < 2 or insns[index - 2].mnemonic != "cmp":
                        return None
                    found = (insn.addr, comparison, at_least, insn.addr, data_register)
                    return (*found, ()) if joined else found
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
                comparison_flipped = False
                if len(args) == 2 and values.get(args[0]) == "headlen" and args[1].startswith("#"):
                    comparison = self.isa.parse_imm(args[1])
                elif len(args) == 2 and values.get(args[0]) == "headlen" and args[1].startswith("w"):
                    comparison = f"(__u32)ARM64_SIM_L_READ_REG({self.isa.reg_const(args[1])})"
                elif len(args) == 2 and values.get(args[1]) == "headlen" and args[0].startswith("w"):
                    comparison = f"(__u32)ARM64_SIM_L_READ_REG({self.isa.reg_const(args[0])})"
                    comparison_flipped = True
                else:
                    comparison = None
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
                value = before.get(self.isa.reg_const(args[1]))
                if value and (args[0].startswith("x") or value[0] != "data"):
                    after[self.isa.reg_const(args[0])] = value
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
            # skb_headlen is len - data_len, so adding the same skb's data
            # yields its linear data_end. Keep that ABI pointer identity in B.
            # The must facts above are erased by calls and packet-shape stores.
            if (i.mnemonic == "add" and len(i.operands) == 3 and
                    all(re.fullmatch(r"x(?:[0-9]|[12][0-9]|30)", r) for r in i.operands)):
                state = facts.get(i.addr, {})
                left, right = (state.get(self.isa.reg_const(r)) for r in i.operands[1:])
                if left and right and left[0] == "data" and right[0] == "headlen":
                    self.skb_ends[i.addr] = self.isa.reg_const(i.operands[0])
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
                if (guard[0] == guard[3] and guard[2] and isinstance(guard[1], int) and
                        branch.mnemonic == "b.hi" and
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
        # Materialize small immutable .rodata u32 lookup tables directly from
        # their compile-time bytes so the verifier keeps exact scalar ranges
        # instead of erasing them through bpf_probe_read_kernel.
        if insn.addr in self.rodata_u32_tables:
            ident, addend, dst_reg, base_reg, idx_reg, count, by_val = self.rodata_u32_tables[insn.addr]
            base_ptr = (f'(__u64)(unsigned long)((const __u8 *){ident} + {addend})'
                        if addend else f'(__u64)(unsigned long){ident}')
            lines.extend([
                f'	/* 0x{insn.addr:x}: {self.isa.c_comment(insn.raw)} */',
                '	{',
                f'		__u64 __a64_rt_idx = ARM64_SIM_L_READ_REG({idx_reg});',
                f'		if (__a64_rt_idx < {count}ULL) {{',
                '			__u64 __a64_rt_m = 1ULL << (__u32)__a64_rt_idx;',
                '			__u32 __a64_rt_v = 0U;',
            ])
            for idx_i, (val, mask) in enumerate(by_val):
                kw = 'if' if idx_i == 0 else 'else if'
                lines.append(f'			{kw} (__a64_rt_m & 0x{mask:x}ULL) __a64_rt_v = {val}U;')
            lines.extend([
                f'			ARM64_SIM_L_WRITE_REG_WIDTH({dst_reg}, __a64_rt_v, ARM64_WIDTH_32);',
                '		} else {',
            ])
            self.isa.calls.append_insn(lines, insn, self.all_addrs, self.next_by_addr.get(insn.addr),
                        self.targets_by_addr.get(insn.addr), self.rodata_idents, self.reloc_idents)
            lines.extend([
                '		}',
                '	}',
            ])
            return True
        if insn.addr in self.skb_ends:
            lines.extend([
                "\t/* Native skb data + (len - data_len) is linear data_end. */",
                "\t{ __u64 __a64_linear_end;",
                "\t  ARM64_SIM_L_SKB_FIELD_INTO(__a64_linear_end, ctx, data_end);",
                f"\t  ARM64_SIM_L_WRITE_REG_PTR_TAG({self.skb_ends[insn.addr]}, "
                "(void *)(long)__a64_linear_end, ARM64_SIM_TAG_PACKET); }",
            ])
            return True
        # A native bit test consumes the existing numeric bits. A must-nonstack,
        # non-return value has no coordinate base to materialize; retain the
        # original TBZ/TBNZ handler and its complete pair of branch outcomes.
        if insn.mnemonic in {'tbz', 'tbnz'} and len(insn.operands) == 3:
            state = self.nonstack_states.get(insn.addr)
            register = self.isa.target_register(insn.operands[0])
            if (state is not None and register is not None and
                    state.aliases[register] is False and not state.ghost[register]):
                base = self.isa.reg_const(insn.operands[0])
                lines.extend(['#undef ARM64_SIM_L_KNOWN_NONSTACK_BASE',
                              f'#define ARM64_SIM_L_KNOWN_NONSTACK_BASE {base}'])
                self.isa.calls.append_insn(lines, insn, self.all_addrs,
                            self.next_by_addr.get(insn.addr),
                            self.targets_by_addr.get(insn.addr),
                            self.rodata_idents, self.reloc_idents)
                lines.extend(['#undef ARM64_SIM_L_KNOWN_NONSTACK_BASE',
                              '#define ARM64_SIM_L_KNOWN_NONSTACK_BASE (-1)'])
                return True
        if (insn.mnemonic == "bl" and insn.reloc_symbol == "memset"
                and insn.addr in self.nonstack_fills):
            lines.extend([f"	ARM64_SIM_A64_LINK(0x{insn.addr + 4:x}ULL);",
                          (f"	ARM64_SIM_L_NONSTACK_BOUNDED_MEMSET({self.nonstack_fill_bounds[insn.addr]});"
                           if insn.addr in self.nonstack_fill_bounds else
                           "	ARM64_SIM_L_NONSTACK_GROUPED_MEMSET();")])
            return True
        if insn.addr in self.zero_tails:
            counter, byte, last = self.zero_tails[insn.addr]
            lines.extend([
                f"	/* 0x{insn.addr:x}: preceding nonzero bytes leave P's final zero. */",
                f"	if (ARM64_SIM_L_READ_REG({self.isa.reg_const(counter)}) == {last}ULL) {{",
                f"		ARM64_SIM_L_WRITE_REG_WIDTH({self.isa.reg_const(byte)}, 0ULL, ARM64_WIDTH_32);",
                f"		goto {self.isa.label(insn.addr + 4)};", "	}",
            ])
            self.isa.calls.append_insn(lines, insn, self.all_addrs, self.next_by_addr.get(insn.addr),
                        self.targets_by_addr.get(insn.addr), self.rodata_idents, self.reloc_idents)
            return True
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
                self.isa.calls.append_insn(effect, move, self.all_addrs, self.next_by_addr.get(move.addr),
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
        # A halfword's upper-byte comparison is exactly a comparison of the
        # complete halfword. Keep that same operand for the following address.
        if (insn.mnemonic == 'cmp' and len(insn.operands) == 2
                and insn.operands[0].startswith('w') and insn.operands[1].startswith('#')
                and index + 1 < len(self.insns)):
            branch = self.insns[index + 1]
            if (branch.mnemonic == 'b.hi' and branch.addr == insn.addr + 4
                    and insn.addr not in self.incoming and branch.addr not in self.incoming):
                lhs = self.isa.reg_const(insn.operands[0])
                bound = self.isa.parse_imm(insn.operands[1])
                for ex_index in range(index - 1, max(-1, index - 4), -1):
                    extract = self.insns[ex_index]
                    if (extract.mnemonic not in {'lsr', 'ubfx'}
                            or len(extract.operands) != (3 if extract.mnemonic == 'lsr' else 4)
                            or self.isa.reg_const(extract.operands[0]) != lhs):
                        continue
                    source = self.isa.reg_const(extract.operands[1])
                    amount = self.isa.parse_imm(extract.operands[2])
                    bits = (32 - amount if extract.mnemonic == 'lsr' else
                            self.isa.parse_imm(extract.operands[3]))
                    if (source == lhs or not 0 < amount < 16 or amount + bits != 32
                            or extract.mnemonic == 'lsr' and not extract.operands[1].startswith('w')
                            or not 0 <= bound < (1 << (16 - amount)) - 1):
                        continue
                    # Recognize the defining unsigned halfword load. Every
                    # intervening instruction preserves both compared values;
                    # single-entry instruction order establishes this identity.
                    load_index = ex_index - 1
                    if load_index >= 0 and self.insns[load_index].mnemonic == 'ldr':
                        load_index -= 1
                    if load_index < 0:
                        continue
                    load = self.insns[load_index]
                    if (load.mnemonic != 'ldrh' or self.isa.reg_const(load.operands[0]) != source):
                        continue
                    middle = [i for i in self.insns[load_index + 1:index] if i.addr != extract.addr]
                    if (any(i.mnemonic not in {'ldr', 'add', 'csel', 'mov'}
                            or self.isa.reg_const(i.operands[0]) in {source, lhs}
                            or any('!' in op or op.startswith('[') and not op.endswith(']')
                                   for op in i.operands) for i in middle)
                            or any(i.addr in self.incoming for i in self.insns[load_index + 1:index + 1])
                            or any(i.addr != load.addr + 4 * n
                                   for n, i in enumerate(self.insns[load_index:index + 1]))):
                        continue
                    if index + 2 >= len(self.insns):
                        continue
                    address = self.insns[index + 2]
                    if (address.mnemonic != 'add' or len(address.operands) != 3
                            or not all(op.startswith('x') for op in address.operands)
                            or self.isa.reg_const(address.operands[2]) != source
                            or address.addr != branch.addr + 4 or address.addr in self.incoming):
                        continue
                    dst, base = map(self.isa.reg_const, address.operands[:2])
                    limit = ((bound + 1) << amount) - 1
                    failure = self.isa.label(self.isa.branch_target(branch.operands[0]))
                    lines.extend([
                        '\t/* Native shifted-halfword guard, expressed on its full operand. */',
                        '\t{',
                        f'\t\tARM64_SIM_L_SET_SUB_FLAGS(ARM64_SIM_L_READ_REG({lhs}), {bound}U, ARM64_WIDTH_32);',
                        f'\t\t__u64 __a64_header_offset = ARM64_SIM_L_READ_REG({source});',
                        '\t\tasm volatile("" : "+r"(__a64_header_offset));',
                        f'{self.isa.label(branch.addr)}:',
                        f'\t\tif (__a64_header_offset > {limit}U) {{',
                        '#if defined(__bpf__) || defined(__BPF__)',
                        f'\t\t\tasm goto("gotol %l0" : : : : {failure});',
                        '\t\t\t__builtin_unreachable();',
                        '#else',
                        f'\t\t\tgoto {failure};',
                        '#endif',
                        '\t\t}',
                        f'{self.isa.label(address.addr)}:',
                        f'\t\t__u8 __a64_header_tag = ARM64_SIM_L_REG_TAG({base});',
                        '\t\tif (KPROG_ARM64_ALU_USE_POINTER(ARM64_WIDTH_64, ARM64_ALU_ADD, 0, __a64_header_tag == ARM64_SIM_TAG_SCALAR))',
                        f'\t\t\tARM64_SIM_L_WRITE_REG_PTR_TAG({dst}, KPROG_PTR_ADD64_BITS(ARM64_SIM_L_READ_REG_PTR({base}), __a64_header_offset), KPROG_PTR_ADD64_TAG(__a64_header_tag));',
                        '\t\telse',
                        f'\t\t\tARM64_SIM_L_WRITE_REG_WIDTH({dst}, ARM64_SIM_L_READ_REG({base}) + __a64_header_offset, ARM64_WIDTH_64);',
                        '\t}',
                    ])
                    fused.update((branch.addr, address.addr))
                    return True
        # Keep the native full-width AND result as the following ADD operand.
        # One scalar carries its interval across the existing pointer dispatch.
        if (insn.mnemonic == 'and' and len(insn.operands) == 3
                and all(r.startswith('x') and r[1:].isdigit() for r in insn.operands[:2])
                and insn.operands[2].startswith('#') and index + 1 < len(self.insns)):
            address = self.insns[index + 1]
            if (address.mnemonic == 'add' and len(address.operands) == 3
                    and all(r.startswith('x') and r[1:].isdigit() for r in address.operands)
                    and address.operands[2] == insn.operands[0]
                    and address.operands[1] != insn.operands[0]
                    and address.addr == insn.addr + 4 and address.addr not in self.incoming
                    and not any(i.mnemonic == 'adr' and len(i.operands) == 2 and
                                self.isa.branch_target(i.operands[1]) == address.addr
                                for i in self.insns)):
                masked, source = map(self.isa.reg_const, insn.operands[:2])
                dst, base = map(self.isa.reg_const, address.operands[:2])
                mask = self.isa.parse_imm(insn.operands[2]) & ((1 << 64) - 1)
                lines.extend([
                    f'\t/* 0x{insn.addr:x}: native AND; 0x{address.addr:x}: native ADD. */',
                    '\t{',
                    f'\t\t__u64 __a64_mask_add_value = ARM64_SIM_L_READ_REG({source}) & {mask}ULL;',
                    f'\t\tARM64_SIM_L_WRITE_REG_WIDTH({masked}, __a64_mask_add_value, ARM64_WIDTH_64);',
                    f'{self.isa.label(address.addr)}:',
                    f'\t\t__u8 __a64_mask_add_tag = ARM64_SIM_L_REG_TAG({base});',
                    '\t\tif (KPROG_ARM64_ALU_USE_POINTER(ARM64_WIDTH_64, ARM64_ALU_ADD, 0, __a64_mask_add_tag == ARM64_SIM_TAG_SCALAR))',
                    f'\t\t\tARM64_SIM_L_WRITE_REG_PTR_TAG({dst}, KPROG_PTR_ADD64_BITS(ARM64_SIM_L_READ_REG_PTR({base}), __a64_mask_add_value), KPROG_PTR_ADD64_TAG(__a64_mask_add_tag));',
                    '\t\telse',
                    f'\t\t\tARM64_SIM_L_WRITE_REG_WIDTH({dst}, ARM64_SIM_L_READ_REG({base}) + __a64_mask_add_value, ARM64_WIDTH_64);',
                    '\t}',
                ])
                fused.add(address.addr)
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
                self.isa.calls.append_insn(lines, insn, self.all_addrs, self.next_by_addr.get(insn.addr),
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
            extract, branch = self.insns[index - 1], self.insns[index + 1]
            taken = branch.mnemonic == 'b.ls'
            address_index = index + 4 if taken else index + 2
            if address_index >= len(self.insns):
                return False
            address = self.insns[address_index]
            guarded_entry = (branch.mnemonic == 'b.hi' and address.addr not in self.incoming or
                             taken and self.isa.branch_target(branch.operands[0]) == address.addr
                             and self.headlen_incoming.get(address.addr) == {branch.addr}
                             and self.insns[address_index - 1].mnemonic == 'b'
                             and self.isa.branch_target(self.insns[address_index - 1].operands[0]) != address.addr)
            if (extract.mnemonic == 'ubfx' and len(extract.operands) == 4
                    and all(r.startswith('w') for r in extract.operands[:2])
                    and extract.operands[0] == insn.operands[0]
                    and extract.operands[0] != extract.operands[1]
                    and branch.mnemonic in {'b.hi', 'b.ls'} and guarded_entry
                    and address.mnemonic == 'add' and len(address.operands) == 4
                    and all(r.startswith('x') for r in address.operands[:2])
                    and address.operands[2] == extract.operands[1]
                    and address.operands[3] == 'uxth'
                    and all(i.addr not in self.incoming for i in (insn, branch))
                    and (extract.addr + 4, insn.addr + 4) == (insn.addr, branch.addr)
                    and address.addr == branch.addr + (12 if taken else 4)):
                amount, bits = map(self.isa.parse_imm, extract.operands[2:])
                bound = self.isa.parse_imm(insn.operands[1])
                if 0 < amount < 16 and amount + bits == 16 and 0 <= bound < (1 << bits) - 1:
                    source = self.isa.reg_const(extract.operands[1])
                    lhs = self.isa.reg_const(insn.operands[0])
                    dst, base = map(self.isa.reg_const, address.operands[:2])
                    limit = ((bound + 1) << amount) - 1
                    failure = branch.addr + 4 if taken else self.isa.branch_target(branch.operands[0])
                    lines.extend([
                        '\t/* Existing halfword slice guard and its UXTH address. */',
                        '\t{',
                        f'\t\tARM64_SIM_L_SET_SUB_FLAGS(ARM64_SIM_L_READ_REG({lhs}), {bound}U, ARM64_WIDTH_32);',
                        f'\t\t__u64 __a64_halfword_offset = ARM64_SIM_L_READ_REG({source}) & 65535U;',
                        '\t\tasm volatile("" : "+r"(__a64_halfword_offset));',
                        f'{self.isa.label(branch.addr)}:',
                        f'\t\tif (__a64_halfword_offset > {limit}U) {{',
                        '#if defined(__bpf__) || defined(__BPF__)',
                        f'\t\t\tasm goto("gotol %l0" : : : : {self.isa.label(failure)});',
                        '\t\t\t__builtin_unreachable();',
                        '#else',
                        f'\t\t\tgoto {self.isa.label(failure)};',
                        '#endif',
                        '\t\t}',
                        f'{self.isa.label(address.addr)}:',
                        f'\t\t__u8 __a64_halfword_tag = ARM64_SIM_L_REG_TAG({base});',
                        '\t\tif (KPROG_ARM64_ALU_USE_POINTER(ARM64_WIDTH_64, ARM64_ALU_ADD, 0, __a64_halfword_tag == ARM64_SIM_TAG_SCALAR))',
                        f'\t\t\tARM64_SIM_L_WRITE_REG_PTR_TAG({dst}, KPROG_PTR_ADD64_BITS(ARM64_SIM_L_READ_REG_PTR({base}), __a64_halfword_offset), KPROG_PTR_ADD64_TAG(__a64_halfword_tag));',
                        '\t\telse',
                        f'\t\t\tARM64_SIM_L_WRITE_REG_WIDTH({dst}, ARM64_SIM_L_READ_REG({base}) + __a64_halfword_offset, ARM64_WIDTH_64);',
                        *([f'\t\tgoto {self.isa.label(address.addr + 4)};'] if taken else []),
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
        # Plain full-width ADD is commutative. Carry a pointer held in
        # the second source through the same existing pointer-add operation.
        if (insn.mnemonic == 'add' and len(insn.operands) == 3
                and all(r.startswith('x') and r[1:].isdigit() for r in insn.operands)):
            dst, lhs, rhs = map(self.isa.reg_const, insn.operands)
            state = self.nonstack_states.get(insn.addr)
            registers = [self.isa.target_register(x) for x in insn.operands[1:]]
            raw_base = state is not None and all(
                state.aliases[r] is False and not state.ghost[r] for r in registers)
            # Both proved non-stack operands already hold native bits. Keep
            # the offset's interval as well as the base's pointer provenance.
            if raw_base:
                lines.extend(['#undef ARM64_SIM_L_KNOWN_NONSTACK_REG',
                              f'#define ARM64_SIM_L_KNOWN_NONSTACK_REG(REG) ((REG) == {lhs} || (REG) == {rhs})'])
            lines.extend([
                f'	/* 0x{insn.addr:x}: {self.isa.c_comment(insn.raw)} */',
                f'	if (ARM64_SIM_L_REG_TAG({lhs}) == ARM64_SIM_TAG_SCALAR &&',
                f'	    ARM64_SIM_L_REG_TAG({rhs}) != ARM64_SIM_TAG_SCALAR)',
                f'		ARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_ALU_REG, {dst}, {rhs}, {lhs}, ARM64_REG_NONE, ARM64_WIDTH_64, ARM64_AUX_ALU(ARM64_ALU_ADD, ARM64_MOD_NONE, 0), 0);',
                '	else',
                f'		ARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_ALU_REG, {dst}, {lhs}, {rhs}, ARM64_REG_NONE, ARM64_WIDTH_64, ARM64_AUX_ALU(ARM64_ALU_ADD, ARM64_MOD_NONE, 0), 0);',
            ])
            if raw_base:
                lines.extend(['#undef ARM64_SIM_L_KNOWN_NONSTACK_REG',
                              '#define ARM64_SIM_L_KNOWN_NONSTACK_REG(REG) ((REG) == ARM64_SIM_L_KNOWN_NONSTACK_BASE)'])
            return True
        # A must-nonstack base excludes only the stack dispatch arm. All
        # other tags retain the ordinary instruction and recovery routes.
        if (insn.mnemonic in {'ldr', 'ldrb', 'ldrh', 'ldrsb', 'ldrsh', 'ldrsw',
                              'ldur', 'ldurb', 'ldurh',
                              'str', 'strb', 'strh', 'stur', 'sturb', 'sturh'} and len(insn.operands) == 2
                or insn.mnemonic == 'stp' and len(insn.operands) == 3):
            state = self.nonstack_states.get(insn.addr)
            memory_operand = len(insn.operands) - 1
            if state is not None and insn.operands[memory_operand].endswith(']'):
                base = self.isa.parse_mem(insn.operands, memory_operand).base
                if base.startswith('ARM64_X'):
                    register = int(base.removeprefix('ARM64_X'))
                    if state.aliases[register] is False and not state.ghost[register]:
                        lines.extend(['#undef ARM64_SIM_L_KNOWN_NONSTACK_BASE',
                                      f'#define ARM64_SIM_L_KNOWN_NONSTACK_BASE {base}'])
                        self.isa.calls.append_insn(lines, insn, self.all_addrs, self.next_by_addr.get(insn.addr),
                                    self.targets_by_addr.get(insn.addr), self.rodata_idents, self.reloc_idents)
                        lines.extend(['#undef ARM64_SIM_L_KNOWN_NONSTACK_BASE',
                                      '#define ARM64_SIM_L_KNOWN_NONSTACK_BASE (-1)'])
                        return True
        return False

    def append_compare_range(self, lines, index, fused):
        insn = self.insns[index]
        # Preserve the complete modulo-32 recurrence while giving each word
        # write the same complete value through independently loaded halfwords.
        if (insn.mnemonic == 'sub' and len(insn.operands) == 3
                and insn.operands[0] == insn.operands[1]
                and insn.operands[0].startswith('w')
                and insn.operands[2].startswith('w')
                and any(i.mnemonic == 'cmp' and i.operands[0] == insn.operands[0]
                        and i.operands[1].startswith('#') for i in self.insns)):
            enc = self.isa.encode(insn, self.rodata_idents, self.reloc_idents)
            lines.extend([
                f'\t/* 0x{insn.addr:x}: exact recurrent word subtraction */', '\t{',
                f'\t\t__u32 __a64_word = (__u32)ARM64_SIM_L_READ_REG({enc.dst}) - (__u32)ARM64_SIM_L_READ_REG({enc.src2});',
                '\t\tvolatile __u16 __a64_word_low = (__u16)__a64_word;',
                '\t\tvolatile __u16 __a64_word_high = (__u16)(__a64_word >> 16);',
                '\t\t__a64_word = (__u32)__a64_word_low | ((__u32)__a64_word_high << 16);',
                f'\t\tARM64_SIM_L_WRITE_REG_WIDTH({enc.dst}, __a64_word, ARM64_WIDTH_32);',
                '\t}',
            ])
            return True
        # A joined W comparison reads only the low word. Materialize that
        # scalar without a link to a particular incoming copy; keep the full
        # architectural register and all four native comparison flags intact.
        if (insn.mnemonic == 'cmp' and insn.addr in self.incoming
                and insn.operands[0].startswith('w')
                and insn.operands[1].startswith('#')):
            enc = self.isa.encode(insn, self.rodata_idents, self.reloc_idents)
            capacity = self.isa.parse_imm(insn.operands[1])
            if len(insn.operands) > 2:
                shift = re.fullmatch(r'lsl #([0-9]+)', insn.operands[2])
                capacity = capacity << int(shift[1]) if shift else 0
            signed_ops = {'b.lt': '<', 'b.ge': '>=', 'b.le': '<=', 'b.gt': '>'}
            signed_branch = (
                self.insns[index + 1]
                if (index + 1 < len(self.insns) and len(insn.operands) == 2
                    and self.insns[index + 1].mnemonic in signed_ops
                    and self.insns[index + 1].addr not in self.incoming
                    and self.insns[index + 1].addr not in self.branches
                    and 0 <= self.isa.parse_imm(insn.operands[1]) < (1 << 31))
                else None
            )
            recurrent = any(i.mnemonic == 'sub' and len(i.operands) == 3
                            and i.operands[:2] == (insn.operands[0], insn.operands[0])
                            and i.operands[2].startswith('w') for i in self.insns)
            numeric = recurrent and 0 < capacity <= 65536 and signed_branch is None
            lines.extend([
                f'	/* 0x{insn.addr:x}: {self.isa.c_comment(insn.raw)} */',
                '	{',
                f'		__u64 __a64_join_lhs = (__u32)ARM64_SIM_L_READ_REG({enc.dst});',
            ])
            if numeric:
                state = self.nonstack_states.get(insn.addr)
                reg = int(insn.operands[0][1:]) if insn.operands[0][1:].isdigit() else None
                # A source-proven scalar W value is already zero extended.
                # Write the selected equal value back so its next subtraction
                # and this comparison share the iterator's representation.
                canonical = (state is not None and reg is not None
                             and state.aliases[reg] is False
                             and state.maxima[reg] is not None
                             and state.maxima[reg] <= 0xffffffff)
                # Enumerate consumed capacity and derive the remaining value.
                # The equality selects the exact native operand; values outside
                # the iterator domain retain the original comparison below.
                lines.extend([
                    '#if defined(__bpf__) || defined(__BPF__)',
                    '		int __a64_consumed;',
                    f'		bpf_for(__a64_consumed, 0, {capacity + 1}) {{',
                    f'			__u32 __a64_remaining = {capacity}U - (__u32)__a64_consumed;',
                    '			if (__a64_remaining != __a64_join_lhs) continue;',
                    '			__a64_join_lhs = __a64_remaining;',
                    *([f'			ARM64_SIM_L_WRITE_REG_WIDTH({enc.dst}, __a64_join_lhs, ARM64_WIDTH_32);']
                      if canonical else []),
                    '			break;',
                    '		}',
                    '#endif',
                ])
            else:
                lines.extend([
                    '#if defined(__bpf__) || defined(__BPF__)',
                    '		asm volatile("%0 ^= 0" : "+r"(__a64_join_lhs));',
                    '#endif',
                ])
            lines.extend([
                '		KPROG_ARM64_EXEC_ARITH_COMPARE(KPROG_ARM64_ARITH_FAMILY_SUB,',
                '			__a64_n, __a64_z, __a64_c, __a64_v,',
                f'			__a64_join_lhs, {enc.imm}, ARM64_WIDTH_32,',
                '			ARM64_SIM_L_UNSUPPORTED_OPCODE());',
                '	}',
            ])
            if index + 1 < len(self.insns) and len(insn.operands) == 2:
                branch = self.insns[index + 1]
                signed_ops = {'b.lt': '<', 'b.ge': '>=', 'b.le': '<=', 'b.gt': '>'}
                unsigned_ops = {'b.hi': '>', 'b.ls': '<=', 'b.lo': '<',
                                'b.cc': '<', 'b.hs': '>=', 'b.cs': '>='}
                edge_ops = {**signed_ops, **unsigned_ops}
                if (branch.mnemonic in edge_ops
                        and branch.addr not in self.incoming
                        and branch.addr not in self.branches):
                    imm = self.isa.parse_imm(insn.operands[1])
                    signed = branch.mnemonic in signed_ops
                    if 0 <= imm < (1 << (31 if signed else 32)):
                        target_lbl = self.isa.label(self.isa.branch_target(branch.operands[0]))
                        op = edge_ops[branch.mnemonic]
                        cast = '(__s32)(__u32)' if signed else '(__u32)'
                        literal = str(imm) if signed else f'{imm}U'
                        # Read the architectural operand again, so the edge
                        # constrains that value rather than only its NZCV
                        # shadow. W comparison leaves all upper X bits intact.
                        lines.extend([
                            f'{self.isa.label(branch.addr)}:',
                            f'\tif ({cast}ARM64_SIM_L_READ_REG({enc.dst}) {op} {literal}) goto {target_lbl};',
                        ])
                        fused.add(branch.addr)
            return True
        # Express a non-wrapping unsigned affine interval (sub wD, wS, #K;
        # cmn wD, #M; b.lo/b.cc target) directly on the source W register while
        # executing both sub and cmn verbatim so wD and NZCV stay intact.
        if (insn.mnemonic == 'sub' and len(insn.operands) == 3
                and insn.operands[0].startswith('w')
                and insn.operands[1].startswith('w')
                and insn.operands[0] != insn.operands[1]
                and insn.operands[2].startswith('#')
                and index + 2 < len(self.insns)):
            cmn, branch = self.insns[index + 1], self.insns[index + 2]
            if (cmn.mnemonic == 'cmn' and len(cmn.operands) == 2
                    and cmn.operands[0] == insn.operands[0]
                    and cmn.operands[1].startswith('#')
                    and branch.mnemonic in {'b.lo', 'b.cc'}
                    and cmn.addr not in self.incoming
                    and branch.addr not in self.incoming
                    and branch.addr not in self.branches):
                k = self.isa.parse_imm(insn.operands[2])
                m = self.isa.parse_imm(cmn.operands[1])
                if 0 < m <= k < (1 << 32):
                    low, high = k - m, k - 1
                    src_reg = self.isa.reg_const(insn.operands[1])
                    target_lbl = self.isa.label(self.isa.branch_target(branch.operands[0]))
                    self.isa.calls.append_insn(lines, insn, self.all_addrs, self.next_by_addr.get(insn.addr),
                        self.targets_by_addr.get(insn.addr), self.rodata_idents, self.reloc_idents)
                    lines.append(f'{self.isa.label(cmn.addr)}:')
                    self.isa.calls.append_insn(lines, cmn, self.all_addrs, self.next_by_addr.get(cmn.addr),
                        self.targets_by_addr.get(cmn.addr), self.rodata_idents, self.reloc_idents)
                    lines.extend([
                        f'{self.isa.label(branch.addr)}:',
                        '	{',
                        f'		__u32 __a64_affine = (__u32)ARM64_SIM_L_READ_REG({src_reg});',
                        f'		if (__a64_affine < {low}U) goto {target_lbl};',
                        '		asm volatile("" : : "r"(__a64_affine));',
                        f'		if (__a64_affine > {high}U) goto {target_lbl};',
                        '	}',
                    ])
                    fused.update((cmn.addr, branch.addr))
                    return True
        # Express a 32-bit signed immediate compare-and-branch (cmp wS, #imm;
        # b.lt/b.ge/b.le/b.gt target) directly on (__s32)wS so the verifier
        # retains signed 32-bit bounds while cmp executes verbatim for NZCV.
        if (insn.mnemonic == 'cmp' and len(insn.operands) == 2
                and insn.operands[0].startswith('w')
                and insn.operands[1].startswith('#')
                and index + 1 < len(self.insns)):
            branch = self.insns[index + 1]
            signed_ops = {'b.lt': '<', 'b.ge': '>=', 'b.le': '<=', 'b.gt': '>'}
            if (branch.mnemonic in signed_ops
                    and branch.addr not in self.incoming
                    and branch.addr not in self.branches):
                imm = self.isa.parse_imm(insn.operands[1])
                if 0 <= imm < (1 << 31):
                    src_reg = self.isa.reg_const(insn.operands[0])
                    target_lbl = self.isa.label(self.isa.branch_target(branch.operands[0]))
                    op = signed_ops[branch.mnemonic]
                    self.isa.calls.append_insn(lines, insn, self.all_addrs, self.next_by_addr.get(insn.addr),
                        self.targets_by_addr.get(insn.addr), self.rodata_idents, self.reloc_idents)
                    lines.extend([
                        f'{self.isa.label(branch.addr)}:',
                        f'\tif ((__s32)(__u32)ARM64_SIM_L_READ_REG({src_reg}) {op} {imm}) goto {target_lbl};',
                    ])
                    fused.add(branch.addr)
                    return True
        # SUBS writes the same NZCV as CMP and also retains the difference.
        # Expose the carry test on its captured operands before writeback,
        # so a destination alias cannot hide the unsigned interval relation.
        if (insn.mnemonic == 'subs' and len(insn.operands) == 3
                and all(re.fullmatch(r'w(?:[0-9]|[12][0-9]|30)', r)
                        for r in insn.operands)
                and index + 1 < len(self.insns)):
            branch = self.insns[index + 1]
            if (branch.mnemonic in {'b.cc', 'b.lo', 'b.cs', 'b.hs'}
                    and branch.addr not in self.incoming):
                dst, lhs, rhs = map(self.isa.reg_const, insn.operands)
                lines.extend([
                    f'\t/* 0x{insn.addr:x}: {self.isa.c_comment(insn.raw)}; '
                    f'0x{branch.addr:x}: {self.isa.c_comment(branch.raw)} */',
                    f'{self.isa.label(branch.addr)}:',
                    f'\tARM64_SIM_A64_CMP_BRANCH_AFTER(ARM64_OP_CMP_REG, {lhs}, {rhs}, '
                    f'ARM64_WIDTH_32, ARM64_AUX_ALU(ARM64_ALU_SUB, ARM64_MOD_NONE, 0), 0, '
                    f'{self.isa.COND[branch.mnemonic[2:]]}, '
                    f'{self.isa.label(self.isa.branch_target(branch.operands[0]))}, '
                    f'ARM64_SIM_L_WRITE_REG_WIDTH({dst}, '
                    f'(__u32)__a64_cmp_lhs - (__u32)__a64_cmp_rhs, ARM64_WIDTH_32));',
                ])
                fused.add(branch.addr)
                return True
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
                    if branch.mnemonic == 'b.hi' and index + 2 < len(self.insns):
                        address = self.insns[index + 2]
                        if (address.mnemonic == 'add' and len(address.operands) == 3
                                and all(op.startswith('x') for op in address.operands)
                                and self.isa.reg_const(address.operands[2]) == source
                                and address.addr == branch.addr + 4
                                and address.addr not in self.incoming):
                            dst, base = map(self.isa.reg_const, address.operands[:2])
                            failure = self.isa.label(self.isa.branch_target(branch.operands[0]))
                            lines.extend([
                                '\t/* Keep the native W guard and full X address on one scalar spill. */',
                                '\t{',
                                f'\t\tARM64_SIM_L_SET_SUB_FLAGS(ARM64_SIM_L_READ_REG({enc.dst}), {enc.imm}, ARM64_WIDTH_32);',
                                f'\t\tvolatile __u64 __a64_guarded_address_offset = ARM64_SIM_L_READ_REG({source});',
                                f'{self.isa.label(branch.addr)}:',
                                f'\t\tif ((__u32)__a64_guarded_address_offset > {limit}U) goto {failure};',
                                f'{self.isa.label(address.addr)}:',
                                f'\t\t__u64 __a64_full_address_offset = __a64_guarded_address_offset;',
                                f'\t\t__u8 __a64_address_tag = ARM64_SIM_L_REG_TAG({base});',
                                '\t\tif (KPROG_ARM64_ALU_USE_POINTER(ARM64_WIDTH_64, ARM64_ALU_ADD, 0, __a64_address_tag == ARM64_SIM_TAG_SCALAR))',
                                f'\t\t\tARM64_SIM_L_WRITE_REG_PTR_TAG({dst}, KPROG_PTR_ADD64_BITS(ARM64_SIM_L_READ_REG_PTR({base}), __a64_full_address_offset), KPROG_PTR_ADD64_TAG(__a64_address_tag));',
                                '\t\telse',
                                f'\t\t\tARM64_SIM_L_WRITE_REG_WIDTH({dst}, ARM64_SIM_L_READ_REG({base}) + __a64_full_address_offset, ARM64_WIDTH_64);',
                                '\t}',
                            ])
                            fused.update((branch.addr, address.addr))
                            return True
                    lines.extend([f'{self.isa.label(branch.addr)}:',
                                  f'    ARM64_SIM_A64_CMP_LSR32({enc.dst}, {enc.imm}, {source}, {limit}U, '
                                  f'{self.isa.COND[branch.mnemonic[2:]]}, '
                                  f'{self.isa.label(self.isa.branch_target(branch.operands[0]))});'])
                    fused.add(branch.addr)
                    return True
                state = self.nonstack_states.get(insn.addr)
                register = int(enc.dst.removeprefix('ARM64_X')) if enc.dst.removeprefix('ARM64_X').isdigit() else None
                raw_lhs = (state is not None and register is not None and
                           state.aliases[register] is False and not state.ghost[register])
                if raw_lhs:
                    lines.extend(['#undef ARM64_SIM_L_KNOWN_NONSTACK_BASE',
                                  f'#define ARM64_SIM_L_KNOWN_NONSTACK_BASE {enc.dst}'])
                lines.extend([f'\t/* 0x{insn.addr:x}: {self.isa.c_comment(insn.raw)}; '
                              f'0x{branch.addr:x}: {self.isa.c_comment(branch.raw)} */',
                              f'{self.isa.label(branch.addr)}:',
                              f'\tARM64_SIM_A64_CMP_BRANCH({enc.op}, {enc.dst}, {enc.src}, '
                              f'{enc.width}, {enc.aux}, {enc.imm}, '
                              f'{self.isa.COND[branch.mnemonic[2:]]}, '
                              f'{self.isa.label(self.isa.branch_target(branch.operands[0]))});'])
                if raw_lhs:
                    lines.extend(['#undef ARM64_SIM_L_KNOWN_NONSTACK_BASE',
                                  '#define ARM64_SIM_L_KNOWN_NONSTACK_BASE (-1)'])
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


def x86_unsigned_caps(insns, *, isa):
    """Pass 2: retain the scalar range of a native zero-extended unsigned cap."""
    incoming = {isa.branch_target(i.operands[0]) for i in insns
                if i.mnemonic.startswith('j') and i.operands
                and isa.has_direct_branch_target(i.operands[0])}
    caps = {}
    for load, compare, branch, move, following in zip(insns, insns[1:], insns[2:], insns[3:], insns[4:]):
        if (load.mnemonic != 'movzx' or compare.mnemonic != 'cmp'
                or branch.mnemonic not in {'jb', 'jnae', 'jc'} or move.mnemonic != 'mov'
                or any(i.addr in incoming for i in (compare, branch, move))
                or len(compare.operands) != 2 or len(move.operands) != 2
                or load.operands[0] != compare.operands[0] or move.operands != compare.operands
                or isa.branch_target(branch.operands[0]) != following.addr
                or not isa.is_int(compare.operands[1])):
            continue
        register = isa.reg_info(compare.operands[0])
        limit = isa.parse_int(compare.operands[1])
        if register is None or register[1] != 32 or not 0 <= limit < 2**32:
            continue
        caps[compare.addr] = (branch.addr, move.addr, register[0], limit)
    # A 16-bit cursor cap may also write its backing cell before joining
    # at MOVZX. Fold the whole single-entry region so LLVM sees the same
    # bounded scalar on both edges, rather than a merged partial register.
    for load, compare, branch, store, move, join in zip(
            insns, insns[1:], insns[2:], insns[3:], insns[4:], insns[5:]):
        if ([i.mnemonic for i in (load, compare, branch, store, move, join)] !=
                ['movzx', 'cmp', 'jb', 'mov', 'mov', 'movzx']
                or any(len(i.operands) != 2 for i in (load, compare, store, move, join))
                or len(branch.operands) != 1
                or any(i.addr in incoming for i in (compare, branch, store, move))
                or isa.branch_target(branch.operands[0]) != join.addr
                or any(i is not branch and i.mnemonic.startswith('j') and i.operands
                       and isa.has_direct_branch_target(i.operands[0])
                       and isa.branch_target(i.operands[0]) == join.addr for i in insns)
                or compare.operands[0] != load.operands[0]
                or move.operands[0] != load.operands[1]
                or join.operands[1] != move.operands[0]
                or not store.operands[0].startswith('WORD PTR [')
                or not all(isa.is_int(x) for x in
                           (compare.operands[1], store.operands[1], move.operands[1]))):
            continue
        source, output = isa.reg_info(load.operands[1]), isa.reg_info(join.operands[0])
        tested = isa.reg_info(compare.operands[0])
        limit = isa.parse_int(move.operands[1])
        if (source is None or output is None or tested is None
                or source[1:] != (16, 0) or output[1:] != (32, 0)
                or tested[1:] != (32, 0) or source[0] != output[0]
                or not 0 <= limit < 65535
                or isa.parse_int(compare.operands[1]) != limit + 1
                or isa.parse_int(store.operands[1]) != limit):
            continue
        caps[compare.addr] = (branch.addr, move.addr, output[0], limit,
                              store, join, tested[0])
    return caps


def append_x86_unsigned_cap(lines, insn, cap, *, isa, rodata_idents):
    """Keep CMP flags and express the existing JB/MOV as one unsigned minimum."""
    branch, move, register, limit = cap[:4]
    if len(cap) > 4:
        store, join, tested = cap[4:]
        isa.append_step(lines, insn, rodata_idents=rodata_idents)
        lines.extend(['	{',
            f'		__u32 __x86_cap = (__u32)X86_SIM_L_READ_REG({tested});',
            f'		if (__x86_cap > {limit}U) {{'])
        isa.append_step(lines, store, rodata_idents=rodata_idents)
        lines.extend([f'			__x86_cap = {limit}U;', '		}',
            f'		X86_SIM_L_WRITE_REG_WIDTH({register}, __x86_cap, X86_WIDTH_32);',
            '	}'])
        return
    isa.append_step(lines, insn, rodata_idents=rodata_idents)
    lines.extend([
        f'	/* 0x{branch:x}: unsigned cap; 0x{move:x}: native upper bound. */',
        '	{',
        f'		__u32 __x86_cap = (__u32)X86_SIM_L_READ_REG({register});',
        f'		if (__x86_cap > {limit}U) __x86_cap = {limit}U;',
        f'		X86_SIM_L_WRITE_REG_WIDTH({register}, __x86_cap, X86_WIDTH_32);',
        '	}',
    ])


def append_bounded_copy(lines, index, fused, *, isa, insns, incoming, headlen_incoming, all_addrs, source_states=None):
    """Pass 4: preserve the native byte-copy bound, exits and flags."""
    original = insns
    if insns[index].mnemonic != 'cmp':
        return False
    # Alignment NOPs between native definitions and the loop have no effect.
    # Keep any externally entered NOP in the window so it cannot match.
    left, right = index, index + 1
    for _ in range(3):
        if left:
            left -= 1
            while left and insns[left].mnemonic == 'nop' and insns[left].addr not in incoming:
                left -= 1
    for _ in range(7):
        while right < len(insns) and insns[right].mnemonic == 'nop' and insns[right].addr not in incoming:
            right += 1
        if right < len(insns): right += 1
    padding = {i.addr for i in insns[left:right] if i.mnemonic == 'nop' and i.addr not in incoming}
    current = insns[index].addr
    insns = [i for i in insns[left:right] if i.addr not in padding]
    index = next(n for n, i in enumerate(insns) if i.addr == current)
    # Native compilers also increment the counter after the store. Retain
    # that first-zero/count contract with the same recovered byte reads.
    fixed = insns[index - 1:index + 7] if index else []
    entry_gap = set()
    if index >= 2:
        init, gap = insns[index - 2:index]
        gap_is_address = (gap.mnemonic == 'add' and len(gap.operands) == 3
                          and gap.operands[0].startswith('x')
                          and gap.operands[1] == 'sp' and gap.operands[2].startswith('#'))
        if (init.mnemonic == 'mov' and len(init.operands) == 2
                and ((gap.mnemonic == 'mov' and len(gap.operands) == 2) or gap_is_address)
                and init.operands == (insns[index].operands[0], 'xzr')
                and gap.operands[0].startswith(('x', 'w'))
                and isa.reg_const(gap.operands[0]) != isa.reg_const(init.operands[0])
                and gap.addr not in incoming):
            fixed = [init, *insns[index:index + 7]]
            entry_gap = {gap.addr}
    if ([i.mnemonic for i in fixed] ==
            ['mov', 'cmp', 'b.eq', 'ldrb', 'strb', 'add', 'tst', 'b.ne']
            and [len(i.operands) for i in fixed] == [2, 2, 1, 2, 2, 3, 2, 1]):
        init, compare, branch, load, store, step, test, back = fixed
        counter, bound = compare.operands
        byte = load.operands[0]
        if (counter.startswith('x') and byte.startswith('w') and bound.startswith('#')
                and 0 < isa.parse_imm(bound) <= 4095
                and init.operands == (counter, 'xzr')
                and step.operands[:2] == (counter, counter)
                and step.operands[2].startswith('#') and isa.parse_imm(step.operands[2]) == 1
                and store.operands[0] == byte and test.operands[0] == byte
                and test.operands[1].startswith('#') and isa.parse_imm(test.operands[1]) == 255
                and load.operands[1].endswith(', ' + counter + ']')
                and store.operands[1].endswith(', ' + counter + ']')
                and isa.reg_const(counter) != isa.reg_const(byte)
                and isa.branch_target(back.operands[0]) == compare.addr
                and isa.branch_target(branch.operands[0]) not in {i.addr for i in fixed}
                and back.addr + 4 in all_addrs
                and headlen_incoming.get(compare.addr) == {back.addr}
                and all(i.addr not in incoming for i in fixed[1:] if i is not compare)
                and all(all(pc in padding | entry_gap for pc in range(a.addr + 4, b.addr, 4)) for a, b in zip(fixed, fixed[1:]))
                and all(isa.reg_const(isa.split_operands(i.operands[1][1:-1])[0]) not in
                        {isa.reg_const(counter), isa.reg_const(byte)} for i in (load, store))):
            source, destination = (isa.reg_const(isa.split_operands(i.operands[1][1:-1])[0])
                                   for i in (load, store))
            limit = isa.parse_imm(bound)
            lines.extend(['#if defined(ARM64_SIM_L_DEFAULT_READ_FAULT) && (defined(__bpf__) || defined(__BPF__))',
                          '    {',
                          '        int __a64_copy_handled = 0;',
                          '        __u64 __a64_copy_result = 0;',
                          f'        ARM64_SIM_L_COPY_READONLY8_INTO(__a64_copy_handled, __a64_copy_result, {limit}ULL, {source}, {destination});',
                          f'        if (!__a64_copy_handled && (ARM64_SIM_L_REG_TAG({source}) == ARM64_SIM_TAG_SCALAR ||',
                          f'            (ARM64_SIM_L_REG_TAG({source}) == ARM64_SIM_TAG_ABI && __a64_sim_abi_kind == ARM64_SIM_ABI_KIND_RAW)) &&',
                          f'            ARM64_SIM_L_REG_TAG({destination}) == ARM64_SIM_TAG_MAP_VALUE) {{',
                          '            __a64_copy_result = arm64_sim_bpf_copy_scalar8(',
                          f'                ARM64_SIM_L_READ_REG_PTR({destination}), ARM64_SIM_L_READ_REG_RAW({source}), {limit}ULL,',
                          f'                ARM64_SIM_L_REG_TAG({source}) == ARM64_SIM_TAG_SCALAR, 1);',
                          '            __a64_copy_handled = 1;',
                          '        }',
                          '        if (__a64_copy_handled) {',
                          '            __u32 __a64_copy_count = (__u32)(__a64_copy_result >> 8) & 4095U;',
                          '            __u64 __a64_copy_byte = __a64_copy_result & 255ULL;',
                          f'            ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(counter)}, __a64_copy_count, ARM64_WIDTH_64);',
                          f'            ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(byte)}, __a64_copy_byte, ARM64_WIDTH_32);',
                          '            if (!__a64_copy_byte) {',
                          f'                ARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_TST_IMM, {isa.reg_const(byte)}, ARM64_REG_NONE, ARM64_REG_NONE, ARM64_REG_NONE, ARM64_WIDTH_32, ARM64_AUX_ALU(0, ARM64_MOD_NONE, 0), 255ULL);',
                          f'                goto {isa.label(back.addr + 4)};',
                          '            }',
                          f'            ARM64_SIM_L_SET_SUB_FLAGS(__a64_copy_count, {limit}ULL, ARM64_WIDTH_64);',
                          f'            goto {isa.label(isa.branch_target(branch.operands[0]))};',
                          '        }', '    }', '#endif'])
            # The zero initialization, unit step and sole backedge prove
            # exactly the iterator positions. Keep native operations and both
            # exits for every address tag, including private stack copies.
            lines.extend(['    {',
                          '#if defined(__bpf__) || defined(__BPF__)',
                          '        int __a64_copy_iter;',
                          f'        bpf_for(__a64_copy_iter, 0, {limit}) {{',
                          f'            ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(counter)}, (__u32)__a64_copy_iter, ARM64_WIDTH_64);',
                          '#else',
                          f'        while (ARM64_SIM_L_READ_REG({isa.reg_const(counter)}) < {limit}ULL) {{',
                          '#endif'])
            for operation in (compare, load, store, step, test):
                enc = isa.encode(operation, {}, {})
                lines.append(f'            ARM64_SIM_RUN_KNOWN_OP3({enc.op}, {enc.dst}, {enc.src}, {enc.src2}, {enc.src3}, {enc.width}, {enc.aux}, {enc.imm});')
            lines.extend([f'            if (ARM64_SIM_L_EVAL_COND(ARM64_COND_EQ)) goto {isa.label(back.addr + 4)};',
                          '        }',
                          f'        ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(counter)}, {limit}ULL, ARM64_WIDTH_64);',
                          f'        ARM64_SIM_L_SET_SUB_FLAGS({limit}ULL, {limit}ULL, ARM64_WIDTH_64);',
                          f'        goto {isa.label(isa.branch_target(branch.operands[0]))};',
                          '    }'])
            fused.update(i.addr for i in fixed[2:])
            return True
    # The immediate-bound form starts at zero and advances by one only
    # after the byte test. Its reachable counter cannot pass the equality
    # exit, so the same exit exposes the upper range to the checker.
    fixed = insns[index - 1:index + 8] if index else []
    if ([i.mnemonic for i in fixed] ==
            ['mov', 'cmp', 'b.eq', 'add', 'ldrb', 'tst', 'strb', 'mov', 'b.ne']
            and [len(i.operands) for i in fixed] == [2, 2, 1, 3, 2, 2, 2, 2, 1]):
        init, compare, branch, step, load, test, store, advance, back = fixed
        counter, bound = compare.operands
        next_reg, byte = step.operands[0], load.operands[0]
        if (counter.startswith('x') and next_reg.startswith('x')
                and bound.startswith('#') and 0 < isa.parse_imm(bound) < (1 << 63)
                and back.addr + 4 in all_addrs
                and init.operands == (counter, 'xzr')
                and step.operands[1] == counter and step.operands[2].startswith('#')
                and isa.parse_imm(step.operands[2]) == 1
                and test.operands[0] == byte and store.operands[0] == byte
                and test.operands[1].startswith('#') and isa.parse_imm(test.operands[1]) == 255
                and load.operands[1].endswith(', ' + counter + ']')
                and store.operands[1].endswith(', ' + counter + ']')
                and advance.operands == (counter, next_reg)
                and len({isa.reg_const(r) for r in (counter, next_reg, byte)}) == 3
                and isa.branch_target(back.operands[0]) == compare.addr
                and isa.branch_target(branch.operands[0]) not in {i.addr for i in fixed}
                and headlen_incoming.get(compare.addr) == {back.addr}
                and all(i.addr not in incoming for i in fixed[1:] if i is not compare)
                and all(all(pc in padding for pc in range(a.addr + 4, b.addr, 4)) for a, b in zip(fixed, fixed[1:]))
                and all(isa.reg_const(isa.split_operands(i.operands[1][1:-1])[0]) not in
                        {isa.reg_const(r) for r in (counter, next_reg, byte)} for i in (load, store))):
            limit = isa.parse_imm(bound)
            src_base = isa.split_operands(load.operands[1][1:-1])[0]
            dst_base = isa.split_operands(store.operands[1][1:-1])[0]
            # Map storage cannot alias the interpreter's register cells.
            # Resolve these invariant pointers once, retaining byte order and
            # the normal null-map read fault. Custom fault models use the
            # instruction-by-instruction representation below.
            if limit <= 4095:
                # The scalar recovered-read path has the same byte order and
                # first-zero exit; its invariant tags are selected once.
                lines.extend(['#if defined(ARM64_SIM_L_DEFAULT_READ_FAULT) && (defined(__bpf__) || defined(__BPF__))',
                              f'    if ((ARM64_SIM_L_REG_TAG({isa.reg_const(src_base)}) == ARM64_SIM_TAG_SCALAR ||',
                              f'         ((ARM64_SIM_L_REG_TAG({isa.reg_const(src_base)}) == ARM64_SIM_TAG_MAP_VALUE || ARM64_SIM_L_REG_TAG({isa.reg_const(src_base)}) == ARM64_SIM_TAG_STACK) && __a64_sim_abi_kind != KPROG_ABI_KIND_SKB && !__a64_sim_is_xdp) ||',
                              f'         (ARM64_SIM_L_REG_TAG({isa.reg_const(src_base)}) == ARM64_SIM_TAG_ABI && __a64_sim_abi_kind == ARM64_SIM_ABI_KIND_RAW)) &&',
                              f'        ARM64_SIM_L_REG_TAG({isa.reg_const(dst_base)}) == ARM64_SIM_TAG_MAP_VALUE) {{',
                              f'        __u64 __a64_copy_src_addr = ARM64_SIM_L_READ_REG_RAW({isa.reg_const(src_base)});',
                              f'        if (ARM64_SIM_L_REG_TAG({isa.reg_const(src_base)}) == ARM64_SIM_TAG_STACK) {{',
                              '            void *__a64_copy_sp_ptr;',
                              '            ARM64_SIM_L_STACK_PTR_INTO(__a64_copy_sp_ptr, (__s64)__a64_copy_src_addr);',
                              '            __a64_copy_src_addr = (__u64)(long)__a64_copy_sp_ptr;',
                              '        }',
                              '        __u64 __a64_copy_result = arm64_sim_bpf_copy_scalar8(',
                              f'            ARM64_SIM_L_READ_REG_PTR({isa.reg_const(dst_base)}), __a64_copy_src_addr, {limit}ULL,',
                              f'            ARM64_SIM_L_REG_TAG({isa.reg_const(src_base)}) == ARM64_SIM_TAG_SCALAR, 1);',
                              '        __u32 __a64_copy_count = (__u32)(__a64_copy_result >> 8) & 4095U;',
                              '        __u64 __a64_copy_byte = __a64_copy_result & 255ULL;',
                              f'        ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(counter)}, __a64_copy_count, ARM64_WIDTH_64);',
                              f'        ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(next_reg)}, __a64_copy_count, ARM64_WIDTH_64);',
                              f'        ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(byte)}, __a64_copy_byte, ARM64_WIDTH_32);',
                              '        if (!__a64_copy_byte) {',
                              f'            ARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_TST_IMM, {isa.reg_const(byte)}, ARM64_REG_NONE, ARM64_REG_NONE, ARM64_REG_NONE, ARM64_WIDTH_32, ARM64_AUX_ALU(0, ARM64_MOD_NONE, 0), 255ULL);',
                              f'            goto {isa.label(back.addr + 4)};',
                              '        }',
                              f'        ARM64_SIM_L_SET_SUB_FLAGS(__a64_copy_count, {limit}ULL, ARM64_WIDTH_64);',
                              f'        goto {isa.label(isa.branch_target(branch.operands[0]))};',
                              '    }', '#endif'])
            copy_loop = [f'            while (__a64_copy_count < {limit}ULL) {{']
            if limit <= 1 << 23:
                copy_loop = ['#if defined(__bpf__) || defined(__BPF__)',
                             '            int __a64_copy_iter;',
                             f'            bpf_for(__a64_copy_iter, 0, {limit}) {{',
                             '                __a64_copy_count = (__u32)__a64_copy_iter;',
                             '#else', *copy_loop, '#endif']
            lines.extend(['#ifdef ARM64_SIM_L_DEFAULT_READ_FAULT', '    {',
                          f'        if (ARM64_SIM_L_REG_TAG({isa.reg_const(src_base)}) == ARM64_SIM_TAG_MAP_VALUE &&',
                          f'            ARM64_SIM_L_REG_TAG({isa.reg_const(dst_base)}) == ARM64_SIM_TAG_MAP_VALUE) {{',
                          f'            void *__a64_copy_src = ARM64_SIM_L_READ_REG_PTR({isa.reg_const(src_base)});',
                          f'            void *__a64_copy_dst = ARM64_SIM_L_READ_REG_PTR({isa.reg_const(dst_base)});',
                          '            __u64 __a64_copy_count = 0, __a64_copy_byte = 0;',
                          *copy_loop,
                          '                __a64_copy_byte = 0;',
                          '                if (__a64_copy_src)',
                          '                    KPROG_ARM64_LOAD_BYTES_OFFSET_INTO(__a64_copy_byte, __a64_copy_src, __a64_copy_count, ARM64_WIDTH_8);',
                          '                ARM64_SIM_L_STORE_ADDR((__u8 *)__a64_copy_dst + __a64_copy_count, ARM64_WIDTH_8, __a64_copy_byte);',
                          '                ++__a64_copy_count;',
                          '                if (!__a64_copy_byte) break;',
                          '            }',
                          f'            ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(counter)}, __a64_copy_count, ARM64_WIDTH_64);',
                          f'            ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(next_reg)}, __a64_copy_count, ARM64_WIDTH_64);',
                          f'            ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(byte)}, __a64_copy_byte, ARM64_WIDTH_8);',
                          '            if (!__a64_copy_byte) {',
                          f'                ARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_TST_IMM, {isa.reg_const(byte)}, ARM64_REG_NONE, ARM64_REG_NONE, ARM64_REG_NONE, ARM64_WIDTH_32, ARM64_AUX_ALU(0, ARM64_MOD_NONE, 0), 255ULL);',
                          f'                goto {isa.label(back.addr + 4)};',
                          '            }',
                          f'            ARM64_SIM_L_SET_SUB_FLAGS(__a64_copy_count, {limit}ULL, ARM64_WIDTH_64);',
                          f'            goto {isa.label(isa.branch_target(branch.operands[0]))};',
                          '        }', '    }', '#endif'])
            lines.extend(['    {',
                          f'        __u64 __a64_copy_index = ARM64_SIM_L_READ_REG({isa.reg_const(counter)});',
                          f'        ARM64_SIM_L_SET_SUB_FLAGS(__a64_copy_index, {limit}ULL, ARM64_WIDTH_64);',
                          f'        if (__a64_copy_index >= {limit}ULL) goto {isa.label(isa.branch_target(branch.operands[0]))};',
                          '    }', f'{isa.label(branch.addr)}:'])
            fused.add(branch.addr)
            return True
    # A zero-based unit-stride byte copy reaches equality before
    # its counter can exceed the fixed W bound. Expose that bound.
    window = insns[index - 2:index + 8] if index >= 2 else []
    window_gap = set()
    if (not (len(window) == 10 and window[0].mnemonic == 'mov'
             and len(window[0].operands) == 2 and window[0].operands[1] == 'xzr')
            and index >= 3):
        init_g, gap_g, limit_g = insns[index - 3:index]
        if (init_g.mnemonic == 'mov' and len(init_g.operands) == 2
                and gap_g.mnemonic == 'mov' and len(gap_g.operands) == 2
                and limit_g.mnemonic == 'sub' and len(limit_g.operands) == 3
                and gap_g.operands[0].startswith(('x', 'w'))
                and isa.reg_const(gap_g.operands[0]) not in {
                    isa.reg_const(init_g.operands[0]),
                    isa.reg_const(limit_g.operands[0]),
                    isa.reg_const(limit_g.operands[1]),
                }
                and gap_g.addr not in incoming):
            window = [init_g, *insns[index - 1:index + 8]]
            window_gap = {gap_g.addr}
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
                and all(all(pc in padding | window_gap for pc in range(a.addr + 4, b.addr, 4)) for a, b in zip(window, window[1:]))):
            if (test.operands[1].startswith('#') and isa.parse_imm(test.operands[1]) == 255
                    and back.addr + 4 in all_addrs
                    and all(isa.reg_const(isa.split_operands(i.operands[1][1:-1])[0]) not in
                            {isa.reg_const(r) for r in (counter, next_reg, byte)}
                            for i in (load, store))):
                src_base = isa.split_operands(load.operands[1][1:-1])[0]
                dst_base = isa.split_operands(store.operands[1][1:-1])[0]
                # A nonzero fallthrough and the source interval prove that
                # the W subtraction cannot wrap. Stop at every possible entry
                # or source definition instead of assuming lexical dominance.
                maximum = None
                states = [st for (_, pc), st in (source_states or {}).items() if pc == limit.addr]
                source = isa.reg_const(limit.operands[1])
                if states and source.startswith('ARM64_X'):
                    values = [st.maxima[int(source.removeprefix('ARM64_X'))] for st in states]
                    if all(v is not None and 0 < v <= 4095 for v in values):
                        for earlier in reversed([i for i in original if i.addr < limit.addr]):
                            if (earlier.mnemonic == 'cbz' and earlier.operands[0] == limit.operands[1]
                                    and isa.branch_target(earlier.operands[-1]) > limit.addr):
                                maximum = max(values) - 1
                                break
                            writes = earlier.operands[:2 if earlier.mnemonic == 'ldp' else 1] if earlier.mnemonic in isa.GPR_WRITE_OPS else ()
                            if (earlier.addr in incoming or earlier.mnemonic in {'b', 'bl', 'blr', 'ret', 'br'}
                                    or any(isa.reg_const(r) == source for r in writes)
                                    or any('!' in op or (op.startswith('[') and not op.endswith(']')) for op in earlier.operands)):
                                break
                if maximum is not None:
                    mask = (1 << maximum.bit_length()) - 1
                    lines.extend(['    {',
                                  f'        __u64 __a64_copy_bound = ARM64_SIM_L_READ_REG({isa.reg_const(bound)}) & {mask}ULL;',
                                  f'        ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(bound)}, __a64_copy_bound, ARM64_WIDTH_32);',
                                  '#if defined(__bpf__) || defined(__BPF__)',
                                  '        int __a64_copy_iter;',
                                  '        bpf_for(__a64_copy_iter, 0, __a64_copy_bound) {',
                                  f'            ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(counter)}, (__u32)__a64_copy_iter, ARM64_WIDTH_64);',
                                  '#else',
                                  f'        while (ARM64_SIM_L_READ_REG({isa.reg_const(counter)}) < __a64_copy_bound) {{',
                                  '#endif'])
                    for operation in (compare, step, load, test, store, advance):
                        enc = isa.encode(operation, {}, {})
                        lines.append(f'            ARM64_SIM_RUN_KNOWN_OP3({enc.op}, {enc.dst}, {enc.src}, {enc.src2}, {enc.src3}, {enc.width}, {enc.aux}, {enc.imm});')
                    lines.extend([f'            if (ARM64_SIM_L_EVAL_COND(ARM64_COND_EQ)) goto {isa.label(back.addr + 4)};',
                                  '        }',
                                  f'        ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(counter)}, __a64_copy_bound, ARM64_WIDTH_64);',
                                  '        ARM64_SIM_L_SET_SUB_FLAGS(__a64_copy_bound, __a64_copy_bound, ARM64_WIDTH_64);',
                                  f'        goto {isa.label(isa.branch_target(branch.operands[0]))};',
                                  '    }'])
                    fused.update(i.addr for i in window[3:])
                    return True
                lines.extend(['    {', '        int __a64_copy_handled;',
                              '        __u64 __a64_copy_result;',
                              f'        ARM64_SIM_L_COPY_SCALAR8_INTO(__a64_copy_handled, __a64_copy_result, {isa.reg_const(bound)}, {isa.reg_const(src_base)}, {isa.reg_const(dst_base)});',
                              '        if (__a64_copy_handled) {',
                              '            __u64 __a64_copy_byte = __a64_copy_result & 255ULL;',
                              # Keep the two native exits separate through register lowering.
                              '            if (__a64_copy_byte) {',
                              f'                __u64 __a64_copy_count = ARM64_SIM_L_READ_REG({isa.reg_const(bound)});',
                              f'                ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(counter)}, __a64_copy_count, ARM64_WIDTH_64);',
                              f'                ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(next_reg)}, __a64_copy_count, ARM64_WIDTH_64);',
                              f'                ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(byte)}, __a64_copy_byte, ARM64_WIDTH_8);',
                              '                ARM64_SIM_L_SET_SUB_FLAGS(__a64_copy_count, __a64_copy_count, ARM64_WIDTH_64);',
                              f'                goto {isa.label(isa.branch_target(branch.operands[0]))};',
                              '            }',
                              '            __u64 __a64_copy_count = (__a64_copy_result >> 8) & 4095ULL;',
                              f'            ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(counter)}, __a64_copy_count, ARM64_WIDTH_64);',
                              '            if (__a64_copy_count) {',
                              f'                ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(next_reg)}, __a64_copy_count, ARM64_WIDTH_64);',
                              f'                ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(byte)}, 0, ARM64_WIDTH_8);',
                              f'                ARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_TST_IMM, {isa.reg_const(byte)}, ARM64_REG_NONE, ARM64_REG_NONE, ARM64_REG_NONE, ARM64_WIDTH_32, ARM64_AUX_ALU(0, ARM64_MOD_NONE, 0), 255ULL);',
                              f'                goto {isa.label(back.addr + 4)};',
                              '            }',
                              f'            ARM64_SIM_L_SET_SUB_FLAGS(ARM64_SIM_L_READ_REG({isa.reg_const(bound)}), ARM64_SIM_L_READ_REG({isa.reg_const(bound)}), ARM64_WIDTH_64);',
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


def x86_scalar_facts(insns, *, isa):
    """Recover integer intervals from native reaching definitions and branch edges."""
    if any(isa.is_indirect_branch(i) for i in insns): return lambda addr,reg: None
    by = {i.addr:i for i in insns}
    previous = {b.addr:a for a,b in zip(insns,insns[1:])}
    following = {a.addr:b.addr for a,b in zip(insns,insns[1:])}
    parents = {i.addr:set() for i in insns}
    for i in insns:
        edges = [] if i.mnemonic == 'ret' else [following.get(i.addr)]
        if i.mnemonic.startswith('j') and i.operands and isa.has_direct_branch_target(i.operands[0]):
            if i.mnemonic == 'jmp': edges = []
            edges.append(isa.branch_target(i.operands[0]))
        for edge in edges:
            if edge in parents: parents[edge].add(i.addr)

    active = set()
    @cache
    def interval(addr, register, parent=None):
        key = (addr,register,parent)
        if addr == insns[0].addr: return None
        if key in active: return None
        active.add(key)
        try: return walk(addr,register,parent)
        finally: active.remove(key)

    def walk(addr,register,parent):
        seen = set(); floor = 0
        def result(lo,hi):
            return (max(lo,floor),hi) if max(lo,floor) <= hi else None
        while addr not in seen:
            seen.add(addr)
            incoming = {parent} if parent is not None else parents[addr]
            parent = None
            if len(incoming) != 1:
                values = [interval(addr,register,pc) for pc in incoming]
                if not values or any(v is None for v in values): return None
                return result(min(v[0] for v in values),max(v[1] for v in values))
            pc = next(iter(incoming)); i = by[pc]; op = i.mnemonic; a = i.operands
            if op in {'je','jne'}:
                test = previous.get(pc)
                if (test and test.mnemonic == 'test' and len(test.operands) == 2
                        and test.operands[0] == test.operands[1]
                        and isa.reg_info(test.operands[0]) == (register,32,0)):
                    nonzero = (isa.branch_target(a[0]) == addr) == (op == 'jne')
                    if nonzero: floor = 1
            elif op.startswith('j') or op in {'cmp','test'}:
                pass
            elif op == 'call':
                return None
            elif op in {'mov','movzx','lea','and','or','xor','add','sub','inc','dec','shr','shl','neg'}:
                dst = isa.reg_info(a[0]) if a else None
                if dst and dst[0] == register:
                    if dst[2] or dst[1] not in {32,64}: return None
                    if op == 'and' and isa.is_int(a[1]):
                        mask = isa.parse_int(a[1]) & ((1 << dst[1])-1)
                        return result(0,mask)
                    if op == 'xor' and a[0] == a[1]: return result(0,0)
                    if op == 'mov' and isa.is_int(a[1]):
                        value = isa.parse_int(a[1]) & ((1 << dst[1])-1)
                        return result(value,value)
                    if op == 'movzx': return result(0,(1 << isa.operand_width(a[1]))-1)
                    if op == 'mov':
                        source = isa.reg_info(a[1])
                        if source is None or source[2] or source[1] != dst[1]: return None
                        value = interval(pc,source[0])
                    elif op == 'lea':
                        base,index,scale,offset = isa.parse_mem_terms(a[1])
                        value = interval(pc,base) if base != 'X86_REG_NONE' and index == 'X86_REG_NONE' else None
                        if value: value = (value[0]+offset,value[1]+offset)
                    else: return None
                    if value and 0 <= value[0] <= value[1] < (1 << dst[1]): return result(*value)
                    return None
            else: return None
            addr = pc
        return None
    return interval


def x86_stack_string_zero_tails(insns, copies, states, *, isa):
    """Pass 2: carry P's local terminating bytes into its byte-copy loop.

    A must fact records a zero somewhere in a fixed stack interval. Reaching
    the interval's last byte in a zero-based copy proves that byte is zero.
    Stores through uncertain aliases and calls that may write it kill the fact.
    """
    if not copies or any(context for context, _ in states): return {}
    if any(isa.is_indirect_branch(i) for i in insns): return {}
    states = {pc: s for (_, pc), s in states.items()}
    regs = list(dict.fromkeys(r[0] for r in isa.REGS.values()))
    ri = {r: n for n, r in enumerate(regs)}
    by = {i.addr: i for i in insns}
    next_ = {a.addr: b.addr for a, b in zip(insns, insns[1:])}
    positions = {i.addr: n for n, i in enumerate(insns)}
    parents = {i.addr: set() for i in insns}
    edges = {}
    for i in insns:
        out = [] if i.mnemonic in {'ret', 'jmp'} else [next_.get(i.addr)]
        if i.mnemonic.startswith('j') and isa.has_direct_branch_target(i.operands[0]):
            out.append(isa.branch_target(i.operands[0]))
        edges[i.addr] = [pc for pc in out if pc in by]
        for pc in edges[i.addr]: parents[pc].add(i.addr)

    def external(s, reg):
        return s.aliases[ri[reg]] is False and not s.tags[ri[reg]] & (1 << 4)

    def location(i, operand):
        s = states.get(i.addr)
        if s is None or i.reloc_symbol: return None
        base, index, scale, offset = isa.parse_mem_terms(operand)
        if base == 'X86_REG_NONE': return None
        origin = s.aliases[ri[base]]
        if external(s, base):
            return False if index == 'X86_REG_NONE' or external(s, index) else None
        if type(origin) is not int: return None
        if index != 'X86_REG_NONE':
            n = s.constants[ri[index]]
            if n is None: return None
            offset += n << scale
        return origin + ((offset + (1 << 63)) % (1 << 64) - (1 << 63))

    # A zero-based indexed initializer stores its byte before testing it.
    # Its fallthrough therefore establishes a zero inside its finite interval.
    zero_edges = {}
    for n in range(7, len(insns)):
        init, cmp, jump, load, store, inc, test, back = insns[n-7:n+1]
        if [x.mnemonic for x in (init, cmp, jump, load, store, inc, test, back)] != ['xor', 'cmp', 'je', 'movzx', 'mov', 'inc', 'test', 'jne']: continue
        cursor = isa.reg_info(init.operands[0]); byte = isa.reg_info(store.operands[1])
        if cursor is None or byte is None or init.operands[0] != init.operands[1] or cursor[1] not in {32, 64}: continue
        if isa.reg_info(cmp.operands[0]) != (cursor[0], 64, 0) or not isa.is_int(cmp.operands[1]) or isa.reg_info(inc.operands[0]) != (cursor[0], 64, 0): continue
        limit = isa.parse_int(cmp.operands[1])
        if not 0 < limit < 4096 or test.operands != (store.operands[1], store.operands[1]) or isa.reg_info(load.operands[0]) != (byte[0], 32, 0) or isa.operand_width(store.operands[0]) != 8: continue
        base, index, scale, off = isa.parse_mem_terms(store.operands[0]); s = states.get(store.addr)
        if s is None or base != 'X86_RSP' or index != cursor[0] or scale != 0 or type(s.aliases[ri[base]]) is not int: continue
        if byte[0] == cursor[0] or isa.branch_target(back.operands[0]) != cmp.addr or parents[cmp.addr] != {init.addr, back.addr}: continue
        window = [cmp, jump, load, store, inc, test, back]
        if any(parents[y.addr] != {x.addr} or x.end_addr != y.addr for x, y in zip(window, window[1:])): continue
        zero_edges[back.addr] = (s.aliases[ri[base]] + off, limit)

    folds = {}
    for copy in copies.values():
        window, bound, counter, temp, byte, source, destination, save, after = copy
        load = next(i for i in window if i.mnemonic == 'movzx')
        state = states.get(load.addr)
        if state is None or not isinstance(bound, int) or not external(state, destination): continue
        origin = state.aliases[ri[source]]
        guard = None
        if type(origin) is not int and len(getattr(origin, 'offsets', ())) == 1:
            origin = next(iter(origin.offsets))
            guard = (source, origin)
        sp = state.aliases[ri['X86_RSP']]
        if type(origin) is not int or type(sp) is not int or not sp <= origin < 0: continue
        # P's literal stores supply candidate finite intervals, including a zero
        # inside a wider immediate store at an unaligned stack address.
        lasts = set()
        for i in insns:
            if i.mnemonic != 'mov' or not isa.is_mem(i.operands[0]) or not isa.is_int(i.operands[1]): continue
            at = location(i, i.operands[0]); size = isa.operand_width(i.operands[0]) // 8
            if type(at) is not int: continue
            value = isa.parse_int(i.operands[1])
            lasts.update(at+j-origin for j in range(size) if (value >> (8*j)) & 255 == 0
                         and 0 <= at+j-origin < bound and at+j < 0)
        # Keep an exact zero even when earlier bytes of the interval change.
        for last, exact in ((last, exact) for last in sorted(lasts) for exact in (False, True)):
            def overlaps(at, size):
                return at is None or type(at) is int and at <= origin+last and at+size > (origin+last if exact else origin)

            def transfer(i, fact):
                s = states.get(i.addr)
                if s is None: return False
                if i.mnemonic == 'call':
                    if i.reloc_symbol in {'bpf_map_lookup_elem', 'bpf_map_delete_elem', 'bpf_map_update_elem',
                                          'bpf_perf_event_output', 'bpf_get_current_task', 'bpf_get_current_task_btf',
                                          'bpf_get_current_pid_tgid', 'bpf_get_current_uid_gid', 'bpf_get_current_cgroup_id',
                                          'bpf_ktime_get_boot_ns', 'bpf_get_smp_processor_id', 'bpf_task_pt_regs',
                                          'bpf_get_stackid'}: return fact
                    if i.reloc_symbol in {'bpf_probe_read', 'bpf_probe_read_user', 'bpf_probe_read_kernel',
                                          'bpf_probe_read_str', 'bpf_probe_read_user_str', 'bpf_probe_read_kernel_str',
                                          'memset', 'memcpy', 'bpf_get_current_comm'} and external(s, 'X86_RDI'): return fact
                    return False
                dst = isa.reg_info(i.operands[0]) if i.operands else None
                if dst and dst[0] == 'X86_RSP' and i.mnemonic not in {'cmp', 'test'}: return False
                if i.mnemonic in {'push', 'pop', 'rep'}: return False
                memory = [a for a in i.operands if isa.is_mem(a)]
                if not memory or i.mnemonic in {'cmp', 'test', 'lea'}: return fact
                if not isa.is_mem(i.operands[0]):
                    return fact if i.mnemonic in {'mov', 'movabs', 'movzx', 'movsx', 'movsxd', 'add', 'adc', 'sub', 'sbb', 'and', 'or', 'xor', 'imul'} else False
                if i.mnemonic not in {'mov', 'movabs'}:
                    at = location(i, i.operands[0]); size = isa.operand_width(i.operands[0]) // 8
                    return fact if not overlaps(at, size) else False
                at = location(i, i.operands[0]); size = isa.operand_width(i.operands[0]) // 8
                if overlaps(at, size): fact = False
                if i.mnemonic == 'mov' and isa.is_int(i.operands[1]) and type(at) is int:
                    value = isa.parse_int(i.operands[1])
                    if any((origin+last if exact else origin) <= at+j <= origin+last and (value >> (8*j)) & 255 == 0 for j in range(size)): fact = True
                return fact

            facts = {insns[0].addr: False}; queue = deque(facts)
            while queue:
                pc = queue.popleft(); i = by[pc]; out = transfer(i, facts[pc])
                for dest in edges[pc]:
                    value = out
                    # An existing byte-store/test/JE path writes a zero before
                    # leaving an unrolled source-string copy.
                    n = positions[pc] if i.mnemonic == 'je' else None
                    if n is not None and n >= 2 and dest == isa.branch_target(i.operands[0]):
                        store, test = insns[n-2:n]
                        if (store.mnemonic == 'mov' and isa.is_mem(store.operands[0])
                                and isa.operand_width(store.operands[0]) == 8
                                and test.mnemonic == 'test' and test.operands == (store.operands[1], store.operands[1])
                                and store.end_addr == test.addr and test.end_addr == i.addr
                                and parents[test.addr] == {store.addr} and parents[i.addr] == {test.addr}
                                and type(location(store, store.operands[0])) is int
                                and overlaps(location(store, store.operands[0]), 1)):
                            value = True
                    if pc in zero_edges and dest == next_.get(pc):
                        at, size = zero_edges[pc]
                        if (origin+last if exact else origin) <= at and at + size <= origin + last + 1: value = True
                    merged = value if dest not in facts else facts[dest] and value
                    if dest not in facts or merged != facts[dest]: facts[dest] = merged; queue.append(dest)
            if facts.get(load.addr):
                folds[load.addr] = (counter, byte, last, guard) if guard else (counter, byte, last)
                break
    return folds


def x86_scalar_copy_loops(insns, *, isa):
    """Pass 4: recognize the native byte-copy loop with its unchanged exits."""
    incoming = {}
    for i in insns:
        if i.mnemonic.startswith('j') and i.operands and isa.has_direct_branch_target(i.operands[0]):
            incoming.setdefault(isa.branch_target(i.operands[0]), set()).add(i.addr)
    ranges = x86_scalar_facts(insns, isa=isa)
    header_moves = not any(isa.is_indirect_branch(i) for i in insns)
    copies = {}
    for n, init in enumerate(insns):
        if init.mnemonic != 'xor' or len(init.operands) != 2 or init.operands[0] != init.operands[1]:
            continue
        # Register moves before the header preserve the zero induction value.
        # They still execute normally before the fused copy.
        header = n + 1
        counter_init = isa.reg_info(init.operands[0])
        if counter_init is None:
            continue
        while header_moves and header < len(insns):
            move = insns[header]
            dst = isa.reg_info(move.operands[0]) if move.operands else None
            if (move.mnemonic != 'mov' or dst is None
                    or dst[0] == counter_init[0] or move.addr in incoming):
                break
            header += 1
        window = []
        for i in insns[header:]:
            window.append(i)
            if i.mnemonic.startswith('j') and len(window) > 2:
                break
        ops = [i.mnemonic for i in window]
        saved = ops == ['cmp', 'je', 'lea', 'mov', 'movzx', 'mov', 'mov', 'test', 'mov', 'jne']
        stack_restored = ops == ['cmp', 'je', 'lea', 'movzx', 'mov', 'mov', 'test', 'mov', 'jne']
        simple = ops == ['cmp', 'je', 'movzx', 'mov', 'inc', 'test', 'jne']
        if not simple and not saved and not stack_restored and ops != ['cmp', 'je', 'lea', 'movzx', 'mov', 'mov', 'test', 'jne']:
            continue
        compare, branch = window[:2]
        step = None if simple else window[2]
        load, store, advance, test = window[2:6] if simple else (window[4:8] if saved else window[3:7])
        back = window[-1]
        addresses = (load.operands[1], store.operands[0]) + (() if simple else (step.operands[1],))
        if not all(isa.is_mem(a) for a in addresses):
            continue
        if (any(i.addr in incoming for i in window[1:]) or
                incoming.get(compare.addr) != {back.addr} or
                isa.branch_target(back.operands[0]) != compare.addr or
                isa.branch_target(branch.operands[0]) in {i.addr for i in window}):
            continue
        fixed = isa.is_int(compare.operands[1])
        if fixed:
            counter = isa.reg_info(compare.operands[0])
            bound = (None, 64, 0)
            constant = isa.parse_int(compare.operands[1])
        else:
            bound, counter = map(isa.reg_info, compare.operands)
        if any(isa.reg_info(i.operands[0])[0] == bound[0]
               for i in insns[n + 1:header]):
            continue
        temp = (None, 64, 0) if simple else isa.reg_info(step.operands[0])
        byte = isa.reg_info(load.operands[0])
        registers = (bound, counter, byte) if simple else (bound, counter, temp, byte)
        if (not all(registers) or bound[1] != 64 or counter[1] != 64
                or isa.reg_info(init.operands[0]) != (counter[0], 32, 0)
                or temp[1] != 64 or byte[1] != 32 or len({r[0] for r in registers}) != len(registers)
                or advance.operands != ((compare.operands[0 if fixed else 1],) if simple else (compare.operands[0 if fixed else 1], step.operands[0]))
                or test.operands != (store.operands[1], store.operands[1])
                or isa.reg_info(store.operands[1]) != (byte[0], 8, 0)):
            continue
        sb, si, ss, sd = isa.parse_mem_terms(load.operands[1])
        db, di, ds, dd = isa.parse_mem_terms(store.operands[0])
        if not simple:
            tb, ti, ts, td = isa.parse_mem_terms(step.operands[1])
            if tb != counter[0] or ti != 'X86_REG_NONE' or td != 1: continue
        if (si != counter[0] or di != counter[0] or ss != 0 or ds != 0 or sd or dd
                or len({sb,db} & {r[0] for r in registers})
                or isa.operand_width(load.operands[1]) != 8):
            continue
        save = None
        if saved:
            before, restore = window[3], window[8]
            save = isa.reg_info(before.operands[0])
            if isa.reg_info(before.operands[1]) != (byte[0],64,0):
                continue
            if (save is None or save[1] != 64 or save[0] in {bound[0],counter[0],temp[0],byte[0],sb,db}
                    or restore.operands != (before.operands[1],before.operands[0])):
                continue
        if stack_restored:
            restore = window[-2]
            if (isa.reg_info(restore.operands[0]) != (byte[0],64,0)
                    or not isa.is_mem(restore.operands[1])
                    or isa.operand_width(restore.operands[1]) != 64):
                continue
            rb,ri,rs,rd = isa.parse_mem_terms(restore.operands[1])
            if rb != 'X86_RSP' or ri != 'X86_REG_NONE': continue
            save = ('stack', *restore.operands)
        if header + len(window) >= len(insns): continue
        extent = (constant, constant) if fixed else ranges(init.addr,bound[0])
        if extent is None or not 0 <= extent[0] <= extent[1] <= 4096: continue
        copies[compare.addr] = (window, constant if fixed else bound[0],counter[0],temp[0],byte[0],sb,db,save if stack_restored else (save[0] if save else None),insns[header + len(window)].addr)
    return copies


def append_x86_scalar_copy(lines, copy, *, isa, dead_flags=(False, False)):
    start = len(lines)
    window,bound,counter,temp,byte,source,dest,save,after = copy
    branch = window[1]
    limit = f'{bound}ULL' if isinstance(bound, int) else f'X86_SIM_L_READ_REG({bound})'
    left, right = ('__x86_count', limit) if isinstance(bound, int) else (limit, '__x86_count')
    lines.extend(['	{', '		int __x86_copy_handled;', '		__u64 __x86_copy_result = 0;',
        f'		X86_SIM_L_COPY_SCALAR8_INTO(__x86_copy_handled, __x86_copy_result, {limit}, {source}, {dest});',
        # Keep the unhandled result live across a private handled-storage join.
        '\t\tasm volatile("" : "+r"(__x86_copy_result));',
        '		if (__x86_copy_handled) {',
        '			__u64 __x86_count = (__x86_copy_result >> 8) & 8191ULL;',
        '			if (__x86_count > 4096ULL) __x86_count = 4096ULL;',
        '			__u64 __x86_byte = __x86_copy_result & 255ULL;',
        f'			X86_SIM_L_WRITE_REG_WIDTH({counter}, __x86_count, X86_WIDTH_64);',
        '			if (__x86_count) {'])
    if temp is not None:
        lines.append(f'				X86_SIM_L_WRITE_REG_WIDTH({temp}, __x86_count, X86_WIDTH_64);')
    if isinstance(save, tuple):
        isa.append_step(lines, window[-2], indent='				')
    else:
        lines.append(f'				X86_SIM_L_WRITE_REG_PTR_TAG({save}, X86_SIM_L_READ_REG_PTR({byte}), X86_SIM_L_REG_TAG({byte}));' if save else
            f'				X86_SIM_L_WRITE_REG_WIDTH({byte}, __x86_byte, X86_WIDTH_32);')
    lines.extend(['				if (!__x86_byte) {',
        '					X86_SIM_L_SET_LOGIC_FLAGS(__x86_byte, X86_WIDTH_8);',
        f'					goto x86_l_{after:x};',
        '				}', '			}',
        f'			X86_SIM_L_SET_SUB_FLAGS({left}, {right}, {left} - {right}, X86_WIDTH_64);',
        f'			goto x86_l_{isa.branch_target(branch.operands[0]):x};',
        '		}', '	}'])


    emitted = lines[start:]
    lines[start:] = [line for line in emitted
                     if not (dead_flags[0] and 'X86_SIM_L_SET_LOGIC_FLAGS' in line)
                     and not (dead_flags[1] and 'X86_SIM_L_SET_SUB_FLAGS' in line)]


    # Hoist loop-invariant map-value dispatch out of the recognized copy.
    # Its zero induction and dead exit flags leave only the byte operations
    # and the original visible exit registers to carry through each iteration.
    if isinstance(bound, int) and save is None and all(dead_flags):
        lines.extend(['#if defined(__bpf__) || defined(__BPF__)', '	{',
                      f'		if (X86_SIM_L_REG_TAG({source}) == X86_SIM_TAG_MAP_VALUE && X86_SIM_L_REG_TAG({dest}) == X86_SIM_TAG_MAP_VALUE) {{',
                      f'			const __u8 *__x86_src = X86_SIM_L_READ_REG_PTR({source});',
                      f'			__u8 *__x86_dst = X86_SIM_L_READ_REG_PTR({dest});',
                      '\t\t\tint __x86_position;',
                      '\t\t\t__u64 __x86_count = 0, __x86_byte = 0;',
                      f'\t\t\tbpf_for(__x86_position, 0, {bound}) {{',
                      '\t\t\t\t__x86_count = (__u32)__x86_position & 4095U;',
                      '\t\t\t\t__x86_byte = KPROG_X86_MEM_LOAD(__x86_src + __x86_count, X86_WIDTH_8);',
                      '\t\t\t\tKPROG_X86_MEM_STORE(__x86_dst + __x86_count, X86_WIDTH_8, __x86_byte);',
                      '\t\t\t\t++__x86_count;',
                      '\t\t\t\tif (!__x86_byte) break;',
                      '\t\t\t}'])
        if temp is not None:
            lines.append(f'\t\t\tX86_SIM_L_WRITE_REG_WIDTH({temp}, __x86_count, X86_WIDTH_64);')
        lines.extend([f'\t\t\tX86_SIM_L_WRITE_REG_WIDTH({counter}, __x86_count, X86_WIDTH_64);',
                      f'\t\t\tX86_SIM_L_WRITE_REG_WIDTH({byte}, __x86_byte, X86_WIDTH_32);',
                      '\t\t\tif (!__x86_byte)', f'\t\t\t\tgoto x86_l_{after:x};',
                      f'\t\t\tgoto x86_l_{isa.branch_target(branch.operands[0]):x};',
                      '\t\t}', '\t}', '#endif'])


def x86_dead_copy_flags(insns, copies, *, isa):
    """Pass 4: omit exit flag values overwritten before any native use."""
    by={i.addr:n for n,i in enumerate(insns)}
    def killed(pc):
        seen=set()
        while pc in by and pc not in seen:
            seen.add(pc);n=by[pc];i=insns[n]
            if i.mnemonic in {'cmp','test','add','sub','and','or','xor','neg'}:
                return not any(isa.is_mem(a) for a in i.operands)
            if i.mnemonic=='jmp' and i.operands and isa.has_direct_branch_target(i.operands[0]):
                pc=i.reloc_target if i.reloc_target is not None else isa.branch_target(i.operands[0]);continue
            if i.mnemonic not in {'mov','movabs','movzx','movsx','movsxd','lea','nop','push','pop'} or n+1==len(insns):
                return False
            pc=insns[n+1].addr
        return False
    return {pc:(killed(c[-1]),killed(isa.branch_target(c[0][1].operands[0]))) for pc,c in copies.items()}


def x86_component_remainders(insns, copies, *, isa):
    """Pass 4: retain native space-minus-request across the component copy.

    The u32 identity (space-request)+(request-copied) is space-copied.
    Capture dominance and reaching definitions preserve the original SUB bits.
    """
    by = {i.addr:n for n,i in enumerate(insns)}
    edges = {}; reverse = {i.addr:[] for i in insns}
    for n,i in enumerate(insns):
        children = [] if i.mnemonic == 'ret' or n+1 == len(insns) else [insns[n+1].addr]
        if i.mnemonic.startswith('j'):
            if not i.operands or not isa.has_direct_branch_target(i.operands[0]): return {}
            if i.mnemonic == 'jmp': children = []
            children.append(i.reloc_target if i.reloc_target is not None else isa.branch_target(i.operands[0]))
        edges[i.addr] = [a for a in children if a in by]
        for child in edges[i.addr]: reverse[child].append(i.addr)

    def reachable(start, graph, stops=()):
        seen=set();todo=list(start)
        while todo:
            a=todo.pop()
            if a in stops or a in seen:continue
            seen.add(a);todo.extend(graph[a])
        return seen

    def definitions(pc, predicate):
        found=set();seen=set();todo=list(reverse[pc])
        while todo:
            a=todo.pop()
            if a in seen:continue
            seen.add(a)
            if predicate(insns[by[a]]):found.add(a)
            else:todo.extend(reverse[a])
        return found

    def changes(i, reg):
        if i.effects is not None:
            return i.mnemonic=='call' or reg in dict(i.effects.writes)
        return (i.mnemonic == 'call' or
                (reg=='X86_RSP' and i.mnemonic in {'push','pop','leave','enter'}) or
                (i.operands and isa.canonical_reg(i.operands[0]) == reg
                 and i.mnemonic not in {'cmp','test','push'}))

    def stack_loads(pc, reg):
        loads=definitions(pc,lambda i:changes(i,reg))
        if not loads or insns[0].addr in reachable([pc],reverse,loads):return None
        slots=set()
        for a in loads:
            i=insns[by[a]]
            if (i.mnemonic!='mov' or len(i.operands)!=2
                    or isa.reg_info(i.operands[0])!=(reg,64,0)
                    or not isa.is_mem(i.operands[1])
                    or isa.operand_width(i.operands[1])!=64):return None
            base,index,scale,offset=isa.parse_mem_terms(i.operands[1])
            if (base,index,scale)!=('X86_RSP','X86_REG_NONE',0):return None
            region=reachable(edges[a],edges,{pc}) & reachable([pc],reverse,{a})
            if any(changes(insns[by[p]],'X86_RSP') for p in region):return None
            slots.add(offset)
        return (slots.pop(),loads) if len(slots)==1 else None

    def slot_write(i, offset):
        if not i.operands or not isa.is_mem(i.operands[0]) or i.mnemonic in {'cmp','test','lea'}:return False
        base,index,_,disp=isa.parse_mem_terms(i.operands[0])
        return base=='X86_RSP' and (index!='X86_REG_NONE' or
            disp < offset+8 and disp+isa.operand_width(i.operands[0])//8 > offset)

    def stack_capture(sub, lhs, request, init):
        final=stack_loads(sub.addr,lhs[0])
        if final is None:return None
        offset,loads=final
        for guard in reversed(insns[:by[init]]):
            if (guard.mnemonic!='sub' or len(guard.operands)!=2
                    or isa.reg_info(guard.operands[1])!=request):continue
            cap=isa.reg_info(guard.operands[0])
            if cap is None or cap[1:]!=(32,0):continue
            origin=stack_loads(guard.addr,cap[0])
            if origin is None or origin[0]!=offset:continue
            if sub.addr in reachable([insns[0].addr],edges,{guard.addr}):continue
            region=reachable(edges[guard.addr],edges,{sub.addr})
            region &= reachable([sub.addr],reverse,{guard.addr})
            if any(changes(insns[by[a]],'X86_RSP') or insns[by[a]].mnemonic=='call'
                   or slot_write(insns[by[a]],offset) for a in region):continue
            before=reachable(edges[guard.addr],edges,{init}) & reachable([init],reverse,{guard.addr})
            if any(changes(insns[by[a]],request[0]) for a in before):continue
            stores=[definitions(a,lambda i:slot_write(i,offset)) for a in loads|origin[1]]
            if not stores[0] or any(s!=stores[0] for s in stores[1:]):continue
            return dict(capture=guard.addr,capture_capacity=cap[0],capture_request=request[0],
                        capacity_slot=offset,capacity_stores=sorted(stores[0]))
        return None

    saved = {'X86_RBX','X86_RBP','X86_R12','X86_R13','X86_R14','X86_R15'}
    writes = {'mov','movabs','movzx','movsx','movsxd','lea','and','or','xor','add','sub','inc','dec','shr','shl','sar','sal','neg','not','pop'}
    result={}
    for pc,copy in copies.items():
        window,bound,counter,temp,byte,source,dest,save,after=copy
        if isinstance(bound, int): continue
        move=insns[by[after]]
        if move.mnemonic!='mov' or len(move.operands)!=2:continue
        request=isa.reg_info(move.operands[0])
        if request is None or request[1:]!=(32,0) or isa.reg_info(move.operands[1])!=(temp,32,0):continue
        init=insns[by[pc]-1].addr
        undominated=reachable([insns[0].addr],edges,{init})
        distances={after:0};todo=[after]
        for a in todo:
            for child in edges[a]:
                if child not in distances:distances[child]=distances[a]+1;todo.append(child)
        candidates=[]
        for sub in insns:
            if sub.mnemonic!='sub' or len(sub.operands)!=2 or sub.addr not in distances:continue
            lhs,rhs=map(isa.reg_info,sub.operands)
            if lhs is None or lhs[1:]!=(32,0) or rhs!=request or lhs[0]==request[0]:continue
            if sub.addr in undominated:continue
            candidates.append((distances[sub.addr],sub,lhs))
        for _,sub,lhs in sorted(candidates,key=lambda item:item[0]):
            if lhs[0] not in saved:
                bounds=definitions(pc,lambda i:changes(i,bound))
                if len(bounds)!=1:continue
                defining=insns[by[next(iter(bounds))]]
                if (defining.mnemonic!='lea' or len(defining.operands)!=2
                        or isa.reg_info(defining.operands[0])!=(bound,32,0)
                        or isa.parse_mem_terms(defining.operands[1])!=(request[0],'X86_REG_NONE',0,-1)):continue
                capture=stack_capture(sub,lhs,request,init)
                if capture is not None:
                    result[sub.addr]=dict(copy=pc,remaining=lhs[0],request=request[0],bound=bound,**capture)
                    break
                continue
            initial=None
            previous=insns[by[sub.addr]-1]
            if (previous.mnemonic=='mov' and len(previous.operands)==2
                    and isa.reg_info(previous.operands[0])==lhs and isa.is_int(previous.operands[1])
                    and sub.addr not in reachable([insns[0].addr],edges,{previous.addr})):
                initial=isa.parse_int(previous.operands[1]) & 0xffffffff
            else:
                if lhs[0] in {bound,counter,temp,byte,source,dest,save}:continue
                region=(reachable(edges[init],edges,{init,sub.addr}) & reachable([sub.addr],reverse,{init}))
                stable=True
                for a in region:
                    i=insns[by[a]]
                    if i.mnemonic.startswith('j') or i.mnemonic in {'cmp','test','nop','call','ret','push'}:continue
                    if ((i.mnemonic not in writes and not i.mnemonic.startswith(('cmov','set')))
                            or (i.operands and isa.canonical_reg(i.operands[0])==lhs[0])):
                        stable=False;break
                if not stable:continue
            fact=dict(copy=pc,remaining=lhs[0],request=request[0],bound=bound)
            if initial is not None:fact['initial']=initial
            result[sub.addr]=fact
            break
    return result


def append_x86_component_sub(lines, fact):
    """Use the exact native SUB operands for flags and its reassociated bits."""
    name = f"__x86_component_{fact['copy']:x}"
    lhs, rhs = fact['remaining'], fact['request']
    lines.extend(['	{',
        f'		__u32 __left = (__u32)X86_SIM_L_READ_REG({lhs});',
        f'		__u32 __right = (__u32)X86_SIM_L_READ_REG({rhs});',
        f'		__u32 __result = {name}_space + ({name}_request - __right);',
        '		X86_SIM_L_SET_SUB_FLAGS(__left, __right, __result, X86_WIDTH_32);',
        '		volatile __u8 __state[4];',
        '		__state[0] = (__u8)__result; __state[1] = (__u8)(__result >> 8);',
        '		__state[2] = (__u8)(__result >> 16); __state[3] = (__u8)(__result >> 24);',
        '		__result = (__u32)__state[0] | ((__u32)__state[1] << 8) | ((__u32)__state[2] << 16) | ((__u32)__state[3] << 24);',
        f'		X86_SIM_L_WRITE_REG_WIDTH({lhs}, __result, X86_WIDTH_32);', '	}'])


def x86_copy_iterator_bound(insns, index, back, *, isa, targets, bound_at, guards=None):
    """Pass 4: prove the native byte-copy count fits a numeric iterator."""
    limit = insns[index]
    base, extra, scale, displacement = isa.parse_mem_terms(limit.operands[1])
    if extra != 'X86_REG_NONE' or scale or displacement != -1:
        return None
    for n in range(index, -1, -1):
        i = insns[n]
        if n == index:
            if i.addr in targets:
                return None
            continue
        if i.mnemonic in {'call', 'ret', 'jmp'} or i.effects is None:
            return None
        if (i.mnemonic == 'je' and n > 0 and
                insns[n - 1].mnemonic == 'test' and
                insns[n - 1].operands[0] == insns[n - 1].operands[1] and
                isa.reg_info(insns[n - 1].operands[0]) == (base, 32, 0) and
                not insns[n - 1].addr <= isa.branch_target(i.operands[0]) < back.end_addr):
            bound = bound_at(index, base)
            if bound is None or bound >= 1 << 23:
                return None
            if guards is not None:
                guards[i.addr] = (base, isa.branch_target(i.operands[0]))
            return max(0, bound - 1)
        if base in dict(i.effects.writes) or i.addr in targets:
            return None
    return None


def x86_bounded_request_cells(word, request, maximum):
    """Keep a proven nonzero native request in two byte cells."""
    if maximum is None or maximum >= 65536:
        return []
    mask = (1 << maximum.bit_length()) - 1
    return [
        '\t\tvolatile __u8 __x86_request_bytes[2];',
        f'\t\t__x86_request_bytes[0] = (__u8)({word} - 1U);',
        f'\t\t__x86_request_bytes[1] = (__u8)(({word} - 1U) >> 8);',
        # Bias the representation at the existing nonzero guard. Restoring
        # the bias gives the reconstructed request a positive lower bound.
        f'\t\t{word} = (((__u32)__x86_request_bytes[0] | ((__u32)__x86_request_bytes[1] << 8)) & {mask}U) + 1U;',
        f'\t\tX86_SIM_L_WRITE_REG_WIDTH({request}, {word}, X86_WIDTH_32);',
    ]


def x86_countdown_branches(insns, *, isa, incoming=()):
    """Pass 4: expose countdown values and zero-based byte-copy bounds."""
    targets = set(incoming)
    predecessors = {}
    for insn in insns:
        if (insn.operands and (insn.mnemonic in isa.CC_AUX or
                insn.mnemonic in {'jmp', 'call'}) and
                isa.has_direct_branch_target(insn.operands[0])):
            target = insn.reloc_target if insn.reloc_target is not None else isa.branch_target(insn.operands[0])
            targets.add(target)
            predecessors.setdefault(target, set()).add(insn.addr)
    branches = {}
    addresses = {i.addr for i in insns}
    for step, branch in zip(insns, insns[1:]):
        if (step.mnemonic != 'dec' or len(step.operands) != 1
                or branch.mnemonic not in {'je', 'jne'} or branch.addr in targets):
            continue
        register = isa.reg_info(step.operands[0])
        if register is None or register[1] not in {32, 64}:
            continue
        reg, width, _ = register
        value = f'(__u{width})X86_SIM_L_READ_REG({reg})'
        test = '==' if branch.mnemonic == 'je' else '!='
        target = branch.reloc_target if branch.reloc_target is not None else isa.branch_target(branch.operands[0])
        if target not in addresses:
            continue
        branches[branch.addr] = f'\tif ({value} {test} 0) goto x86_l_{target:x};'
    # Preserve the native unsigned subtraction guard as an operand relation.
    # Both edges execute the original SUB, including every outgoing flag.
    for sub, branch in zip(insns, insns[1:]):
        if (sub.mnemonic != 'sub' or len(sub.operands) != 2
                or branch.mnemonic != 'jb' or branch.addr in targets):
            continue
        lhs, rhs = map(isa.reg_info, sub.operands)
        if lhs is None or rhs is None or lhs[1:] != (32, 0) or rhs[1:] != (32, 0):
            continue
        target = branch.reloc_target if branch.reloc_target is not None else isa.branch_target(branch.operands[0])
        if target not in addresses:
            continue
        operation = f'X86_SIM_RUN_OP(X86_OP_ALU_REG, {lhs[0]}, {rhs[0]}, X86_WIDTH_32, X86_ALU_SUB, 0);'
        branches[sub.addr] = '\n'.join([
            f'\tif ((__u32)X86_SIM_L_READ_REG({lhs[0]}) < (__u32)X86_SIM_L_READ_REG({rhs[0]})) {{',
            f'\t\t{operation}', f'\t\tgoto x86_l_{target:x};', '\t}',
            f'\t{operation}',
        ])
        branches[branch.addr] = '\t/* Native borrow edge handled with its subtraction. */'
    bound_at = x86_loop_length_bound(insns, isa=isa, incoming=incoming)
    for index in range(len(insns) - 9):
        window = insns[index:index + 10]
        if ([i.mnemonic for i in window] !=
                ['lea', 'xor', 'cmp', 'je', 'lea', 'movzx', 'mov', 'mov', 'test', 'jne']
                or any(len(i.operands) != (1 if i.mnemonic in {'je', 'jne'} else 2)
                       for i in window)):
            continue
        limit, init, compare, exit_, step, load, store, advance, test, back = window
        bound = isa.reg_info(compare.operands[0])
        counter = isa.reg_info(compare.operands[1])
        next_ = isa.reg_info(step.operands[0])
        byte = isa.reg_info(load.operands[0])
        if (bound is None or counter is None or next_ is None or byte is None
                or bound[1:] != (64, 0) or counter[1:] != (64, 0)
                or next_[1:] != (64, 0) or byte[1:] != (32, 0)
                or len({bound[0], counter[0], next_[0], byte[0]}) != 4
                or isa.reg_info(limit.operands[0]) != (bound[0], 32, 0)
                or isa.reg_info(init.operands[0]) != (counter[0], 32, 0)
                or init.operands[0] != init.operands[1]
                or isa.parse_mem_terms(step.operands[1]) !=
                   (counter[0], 'X86_REG_NONE', 0, 1)
                or advance.operands != (compare.operands[1], step.operands[0])
                or isa.reg_info(store.operands[1]) != (byte[0], 8, 0)
                or test.operands != (store.operands[1], store.operands[1])
                or isa.branch_target(back.operands[0]) != compare.addr
                or compare.addr in incoming
                or predecessors.get(compare.addr) != {back.addr}
                or isa.branch_target(exit_.operands[0]) in {i.addr for i in window}
                or any(i.addr in targets for i in window[1:] if i is not compare)
                or any(a.end_addr != b.addr for a, b in zip(window, window[1:]))):
            continue
        source = isa.parse_mem_terms(load.operands[1])
        destination = isa.parse_mem_terms(store.operands[0])
        modified = {bound[0], counter[0], next_[0], byte[0]}
        if (not isa.is_mem(limit.operands[1]) or not isa.is_mem(load.operands[1])
                or not isa.is_mem(store.operands[0])
                or isa.operand_width(load.operands[1]) != 8
                or isa.operand_width(store.operands[0]) != 8
                or any(m[0] in modified or m[0] == 'X86_REG_NONE'
                       or m[1:] != (counter[0], 0, 0)
                       for m in (source, destination))):
            continue
        # The 32-bit limit is invariant; the 64-bit index starts at zero
        # and advances by one. Equality is reached before overflow, so
        # unsigned >= has precisely the same exit and exposes index < limit.
        target = isa.branch_target(exit_.operands[0])
        branches[exit_.addr] = (f'	if (X86_SIM_L_READ_REG({counter[0]}) >= '
                                f'X86_SIM_L_READ_REG({bound[0]})) goto x86_l_{target:x};')
        # The existing mask and nonzero branch prove a finite signed count.
        # Other native loops retain their existing scalar loop representation.
        iterator_guards = {}
        iterator_bound = x86_copy_iterator_bound(insns, index, back, isa=isa, targets=targets, bound_at=bound_at, guards=iterator_guards)
        # Read the same native low word at its existing nonzero branch.
        # Keep the request identity visible to the following count subtraction;
        # the preceding TEST still computes all native flags.
        for address, (request, zero_target) in iterator_guards.items():
            # The matcher proves request unchanged from this guard to LEA.
            # Reuse the checked low word rather than rereading its tagged cell.
            word = f'__x86_copy_request_{limit.addr:x}'
            branches[address] = '\n'.join([
                '	{',
                f'		__u32 {word} = X86_SIM_L_TRUNC32(X86_SIM_L_READ_REG({request}));',
                f'		if ({word} == 0) goto x86_l_{zero_target:x};',
                *x86_bounded_request_cells(word, request, iterator_bound + 1)])
            branches[limit.addr] = '\n'.join([
                f'		X86_SIM_L_WRITE_REG_WIDTH({bound[0]}, (__u32)({word} - 1U), X86_WIDTH_32);',
                '	}'])
        copy_function = 'x86_sim_bpf_copy_scalar8' + ('_iter' if iterator_bound is not None else '')
        # Unswitch the existing type dispatch: these bases and tags are invariant.
        branches[init.addr] = '\n'.join([
            f'\tX86_SIM_RUN_OP(X86_OP_ALU_REG, {counter[0]}, {counter[0]}, X86_WIDTH_32, X86_ALU_XOR, 0);',
            '#if defined(__bpf__) || defined(__BPF__)',
            '\t{',
            # Preserve the native low-word identity and its linked scalar bound.
            f'\t\t\t__u64 __x86_copy_bound = X86_SIM_L_TRUNC32(X86_SIM_L_READ_REG({bound[0]}));',
            f'\t\t\tX86_SIM_L_WRITE_REG_WIDTH({bound[0]}, __x86_copy_bound, X86_WIDTH_32);',
            f'\t\tint __x86_copy_typed = X86_SIM_L_REG_TAG({source[0]}) == X86_SIM_TAG_SCALAR && '
            f'X86_SIM_L_REG_TAG({destination[0]}) == X86_SIM_TAG_MAP_VALUE;',
            '\t\tif (__x86_copy_typed) {',
            f'\t\t\t__u64 __x86_copy_result = {copy_function}(X86_SIM_L_READ_REG_PTR({destination[0]}), '
            f'X86_SIM_L_READ_REG({source[0]}), (__u32)X86_SIM_L_READ_REG({bound[0]}));',
            f'\t\t\t__u64 __x86_copy_count = (__u32)(__x86_copy_result >> 8)' + (f' & {(1 << iterator_bound.bit_length()) - 1}ULL;' if iterator_bound is not None else ';'),
            # Serialize the proven bounded count once before publishing its
            # native aliases. Byte cells keep equal count values in one scalar
            # representation across the helper's exit paths. The original
            # zero-count branch still preserves the native next register.
            *([ '\t\t\tvolatile __u8 __x86_count_bytes[2];',
                '\t\t\t__x86_count_bytes[0] = (__u8)__x86_copy_count;',
                '\t\t\t__x86_count_bytes[1] = (__u8)(__x86_copy_count >> 8);',
                f'\t\t\t__x86_copy_count = ((__u32)__x86_count_bytes[0] | ((__u32)__x86_count_bytes[1] << 8)) & {(1 << iterator_bound.bit_length()) - 1}U;',
              ] if iterator_bound is not None and iterator_bound < 65536 else []),
            '\t\t\t__u64 __x86_copy_byte = __x86_copy_result & 255U;',
            f'\t\t\tX86_SIM_L_WRITE_REG_WIDTH({counter[0]}, __x86_copy_count, X86_WIDTH_64);',
            '\t\t\tif (__x86_copy_count) {',
            f'\t\t\t\tX86_SIM_L_WRITE_REG_WIDTH({next_[0]}, __x86_copy_count, X86_WIDTH_64);',
            f'\t\t\t\tX86_SIM_L_WRITE_REG_WIDTH({byte[0]}, __x86_copy_byte, X86_WIDTH_32);',
            '\t\t\t\tif (!__x86_copy_byte) {',
            f'\t\t\t\t\tX86_SIM_RUN_OP(X86_OP_TEST_REG, {byte[0]}, {byte[0]}, X86_WIDTH_8, 0, 0);',
            f'\t\t\t\t\tgoto x86_l_{back.end_addr:x};',
            '\t\t\t\t}', '\t\t\t}',
            # At this exit the native count equals its bound, including zero.
            f'\t\t\tX86_SIM_L_WRITE_REG_WIDTH({bound[0]}, __x86_copy_count, X86_WIDTH_32);',
            f'\t\t\tX86_SIM_RUN_OP(X86_OP_CMP_REG, {bound[0]}, {counter[0]}, X86_WIDTH_64, 0, 0);',
            f'\t\t\tgoto x86_l_{target:x};',
            '\t\t}', '\t}', '#endif',
        ])
    return branches


def x86_loop_length_bound(insns, *, isa, incoming=()):
    """Pass 4: recover a native scalar upper bound at each instruction."""
    by_addr = {i.addr: n for n, i in enumerate(insns)}
    predecessors = {n: [] for n in range(len(insns))}
    for n, i in enumerate(insns):
        op = i.mnemonic
        if op not in {'jmp', 'ret'} and n + 1 < len(insns):
            predecessors[n + 1].append(n)
        if i.operands and (op in isa.CC_AUX or op == 'jmp') and isa.has_direct_branch_target(i.operands[0]):
            target = i.reloc_target if i.reloc_target is not None else isa.branch_target(i.operands[0])
            if target in by_addr:
                predecessors[by_addr[target]].append(n)

    def bound_at(index, register):
        if insns[index].addr in incoming:
            return None
        pending = [(n, register) for n in predecessors[index]]
        seen, limits = set(), []
        while pending:
            n, reg = pending.pop()
            if (n, reg) in seen:
                continue
            seen.add((n, reg))
            i = insns[n]
            if i.mnemonic in {'call', 'ret'} or i.effects is None:
                return None
            if reg in dict(i.effects.writes):
                operands = i.operands
                dst = isa.reg_info(operands[0]) if operands else None
                if not dst or dst[0] != reg or dst[1] not in {32, 64} or dst[2]:
                    return None
                if i.mnemonic in {'and', 'mov'} and len(operands) == 2 and isa.is_int(operands[1]):
                    value = isa.parse_int(operands[1]) & ((1 << dst[1]) - 1)
                    limits.append(value)
                    continue
                if i.mnemonic == 'mov' and len(operands) == 2:
                    src = isa.reg_info(operands[1])
                    if not src or src[1:] != dst[1:]:
                        return None
                    reg = src[0]
                elif i.mnemonic == 'xor' and operands[0] == operands[1]:
                    limits.append(0)
                    continue
                else:
                    return None
            if i.addr in incoming or not predecessors[n]:
                return None
            pending.extend((p, reg) for p in predecessors[n])
        return max(limits) if limits else None

    return bound_at


def x86_bounded_fill_calls(insns, *, isa, incoming=(), use_probe=False):
    """Pass 4: retain proven small or dynamic native memset counts."""
    bound_at = x86_loop_length_bound(insns, isa=isa, incoming=incoming)
    calls = {}
    for index, i in enumerate(insns):
        if i.mnemonic != 'call' or i.reloc_symbol != 'memset':
            continue
        bound = bound_at(index, 'X86_RDX')
        if bound is not None and bound > 1 << 23:
            continue
        if i.sim_imm is not None and i.sim_imm <= 64:
            continue
        zero_fill = False
        if use_probe and (bound is None or bound <= 4096):
            for k in range(index - 1, max(-1, index - 5), -1):
                prev = insns[k]
                if prev.addr in incoming:
                    break
                if prev.mnemonic == 'nop':
                    continue
                if prev.mnemonic == 'xor' and len(prev.operands) == 2 and prev.operands[0] == prev.operands[1]:
                    ri = isa.reg_info(prev.operands[0])
                    if ri and ri[0] == 'X86_RSI':
                        zero_fill = True
                        break
                if prev.mnemonic == 'mov' and len(prev.operands) == 2 and isa.is_int(prev.operands[1]):
                    ri = isa.reg_info(prev.operands[0])
                    if ri and ri[0] == 'X86_RSI' and (isa.parse_int(prev.operands[1]) & 0xff) == 0:
                        zero_fill = True
                        break
                if prev.mnemonic in {'call', 'ret', 'jmp'} or prev.mnemonic in isa.CC_AUX:
                    break
                if prev.effects is not None and any(r == 'X86_RSI' for r, _ in prev.effects.writes):
                    break
        if zero_fill:
            calls[i.addr] = '\n'.join([
                '#if defined(__bpf__) || defined(__BPF__)',
                '\t{',
                '\t__u64 __fill_count64 = X86_SIM_L_READ_REG(X86_RDX);',
                '\t__u8 __fill_byte = (__u8)X86_SIM_L_READ_REG(X86_RSI);',
                '\tif (X86_SIM_L_REG_TAG(X86_RDI) == X86_SIM_TAG_MAP_VALUE && __fill_byte == 0U && __fill_count64 <= 4096ULL) {',
                '\t\tvoid *__fill_destination = X86_SIM_L_READ_REG_PTR(X86_RDI);',
                '\t\t__u32 __fill_count = (__u32)__fill_count64;',
                '\t\tbpf_probe_read_kernel(__fill_destination, __fill_count, __x86_sim_zero_4096);',
                '\t\tX86_SIM_L_WRITE_REG_PTR_TAG(X86_RAX, __fill_destination, X86_SIM_TAG_MAP_VALUE);',
                '\t\tX86_SIM_L_STACK_VALUES_CALL_FRAME();',
                '\t\tX86_SIM_L_HELPER_REGISTER_CLOBBERS();',
                '\t} else {',
                '\t\tX86_SIM_RUN_OP(X86_OP_CALL_MEMSET_REG, X86_REG_NONE, X86_REG_NONE, X86_WIDTH_64, 0, 0ULL);',
                '\t}', '\t}',
                '#else',
                '\tX86_SIM_RUN_OP(X86_OP_CALL_MEMSET_REG, X86_REG_NONE, X86_REG_NONE, X86_WIDTH_64, 0, 0ULL);',
                '#endif',
            ])
        else:
            calls[i.addr] = '\n'.join([
                '\t{',
                '\t__u64 __fill_count64 = X86_SIM_L_READ_REG(X86_RDX);',
                '\tif (X86_SIM_L_REG_TAG(X86_RDI) == X86_SIM_TAG_MAP_VALUE && __fill_count64 <= 8388607ULL) {',
                '\t\tvoid *__fill_destination = X86_SIM_L_READ_REG_PTR(X86_RDI);',
                '\t\t__u64 __fill_value = X86_SIM_L_READ_REG(X86_RSI);',
                '\t\t__u32 __fill_count = (__u32)__fill_count64;',
                # Preserve the native fill value in the checker's map state.
                '\t\tint __fill_index;',
                '\t\tbpf_for(__fill_index, 0, __fill_count) {',
                '\t\t\tif ((__u32)__fill_index >= __fill_count) break;',
                '\t\t\tKPROG_X86_MEM_STORE(KPROG_PTR_ADD64_BITS(__fill_destination, (__u32)__fill_index), X86_WIDTH_8, __fill_value);',
                '\t\t}',
                '\t\tX86_SIM_L_WRITE_REG_PTR_TAG(X86_RAX, __fill_destination, X86_SIM_TAG_MAP_VALUE);',
                '\t\tX86_SIM_L_STACK_VALUES_CALL_FRAME();',
                '\t\tX86_SIM_L_HELPER_REGISTER_CLOBBERS();',
                '\t} else {',
                '\t\tX86_SIM_RUN_OP(X86_OP_CALL_MEMSET_REG, X86_REG_NONE, X86_REG_NONE, X86_WIDTH_64, 0, 0ULL);',
                '\t}', '\t}',
            ])
    return calls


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


class X86CallReturnShaping:
    """Pass 5: retain native call targets, continuations and actual-value dispatch."""

    def __init__(self, isa):
        self.isa = isa

    def indirect_targets(self, insns: list[NativeInsn], exit_addr: int | None = None,
                         function_starts: set[int] | None = None
                         ) -> dict[int, frozenset[tuple[str, int]]]:
        """Join finite reaching definitions on the native CFG, without execution fuel.

        Only literal definitions, code addresses and exact register/stack copies
        create values. Other writes become unknown, so cycles terminate on a finite
        lattice of source definitions rather than a guessed iteration bound. This analysis
        selects dispatch cases; C still dispatches on the actual architectural value.
        """
        registers = tuple(dict.fromkeys(info[0] for info in self.isa.REGS.values()))
        indices = {reg: i for i, reg in enumerate(registers)}
        helpers = self.isa.helper_idents()
        helper_numbers = {name: number for number, name in helpers.items()}
        by_addr = {i.addr: i for i in insns}
        following = {a.addr: b.addr for a, b in zip(insns, insns[1:])}
        starts = sorted(function_starts or {insns[0].addr})
        owners = {addr: max(start for start in starts if start <= addr) for addr in by_addr}
        returns: dict[int, set[int]] = {}
        # The last state component holds full-width RSP-relative spill definitions.
        # A stack adjustment or call discards them, so offsets never cross frames.
        states = {insns[0].addr: (None,) * len(registers) + ({},)}
        queue = self.isa.deque(states)

        def stack_slot(operand):
            if self.isa.re.fullmatch(
                    r"(?:byteptr|wordptr|dwordptr|qwordptr)?"
                    r"\[rsp(?:[+-](?:0x[0-9a-f]+|[0-9]+))?\]",
                    operand.replace(" ", "").lower()):
                return self.isa.mem_disp(operand)
            return None

        def read(state, operand):
            if self.isa.is_mem(operand):
                slot = stack_slot(operand)
                return state[-1].get(slot) if self.isa.operand_width(operand) == 64 else None
            reg = self.isa.reg_info(operand)
            if reg is None:
                return None
            values = state[indices[reg[0]]]
            if values is None or reg[1] == 64:
                return values
            if any(kind == "code" for kind, value in values):
                return None
            return frozenset((kind, (value >> reg[2]) & ((1 << reg[1]) - 1))
                             for kind, value in values)

        def joined(a, b):
            return None if a is None or b is None else a | b

        def push(target, state):
            if target == exit_addr:
                return
            if target not in by_addr:
                raise ValueError(f"native CFG target 0x{target:x} is not an instruction")
            old = states.get(target)
            merged = state if old is None else (
                tuple(joined(a, b) for a, b in zip(old[:-1], state[:-1])) +
                ({slot: joined(old[-1][slot], state[-1][slot])
                  for slot in old[-1].keys() & state[-1].keys()},))
            if merged != old:
                states[target] = merged
                queue.append(target)

        def call_edge(target, addr, state):
            push(target, state[:-1] + ({},))
            continuation = following[addr]
            destinations = returns.setdefault(owners[target], set())
            if continuation not in destinations:
                destinations.add(continuation)
                queue.extend(a for a in states if by_addr[a].mnemonic == "ret"
                             and owners[a] == owners[target])

        while queue:
            addr = queue.popleft()
            insn = by_addr[addr]
            op, args = insn.mnemonic, insn.operands
            incoming = states[addr]
            outgoing = list(incoming)
            outgoing[-1] = dict(incoming[-1])
            dst = self.isa.reg_info(args[0]) if args else None
            if dst and op not in {"cmp", "test", "bt", "push", "jmp", "call"}:
                outgoing[indices[dst[0]]] = None
            implicit = []
            if op in {"mul", "imul", "div", "idiv"} and len(args) == 1:
                implicit = ["X86_RAX", "X86_RDX"]
            elif op in {"cqo", "cdq", "cwd"}:
                implicit = ["X86_RDX"]
            elif op == "cdqe":
                implicit = ["X86_RAX"]
            elif op == "rep":
                implicit = (["X86_RDI", "X86_RCX"] if args and
                            args[0].startswith("stos ") else
                            ["X86_RSI", "X86_RDI", "X86_RCX"])
            elif op in {"xchg", "xadd", "mulx"}:
                implicit = [self.isa.canonical_reg(a) for a in args[:2]]
            elif op == "cmpxchg":
                implicit = ["X86_RAX"]
            for reg in implicit:
                if reg is not None:
                    outgoing[indices[reg]] = None
            if ("X86_RSP" in implicit or (dst and dst[0] == "X86_RSP" and
                 op not in {"cmp", "test", "bt", "jmp", "call", "push"}) or
                    op in {"push", "pop", "enter", "leave", "rep", "stos", "movs"}):
                outgoing[-1].clear()
            if args and self.isa.is_mem(args[0]) and op in {"mov", "movabs"}:
                slot = stack_slot(args[0])
                if slot is None:
                    outgoing[-1].clear()
                else:
                    width = self.isa.operand_width(args[0]) // 8
                    outgoing[-1] = {offset: value for offset, value in outgoing[-1].items()
                                    if offset + 8 <= slot or slot + width <= offset}
                    value = read(incoming, args[1])
                    if width == 8 and value is not None:
                        outgoing[-1][slot] = value
            elif any(self.isa.is_mem(arg) for arg in args) and op not in {
                    "mov", "movabs", "lea", "cmp", "test", "bt", "jmp", "call"}:
                # Includes RMW and implicit/second-operand writes; unknown aliases
                # cannot leave an old spill definition live.
                outgoing[-1].clear()
            if dst and op in {"mov", "movabs"} and dst[1] in {32, 64}:
                value = None
                if insn.code_table is not None:
                    value = frozenset(('code', target) for _, target in insn.code_table)
                elif insn.map_table is not None:
                    pass  # A selected capability is not a scalar/code address.
                elif self.isa.is_int(args[1]):
                    value = frozenset({("scalar", self.isa.parse_int(args[1]) & ((1 << dst[1]) - 1))})
                elif insn.reloc_symbol in helper_numbers:
                    value = frozenset({("scalar", helper_numbers[insn.reloc_symbol])})
                elif self.isa.reg_info(args[1]) or self.isa.is_mem(args[1]):
                    value = read(incoming, args[1])
                if dst[1] == 32 and value is not None:
                    value = None if any(k == "code" for k, v in value) else frozenset(
                        (k, v & 0xffffffff) for k, v in value)
                outgoing[indices[dst[0]]] = value
            elif dst and op.startswith("cmov") and dst[1] == 64:
                outgoing[indices[dst[0]]] = joined(read(incoming, args[0]), read(incoming, args[1]))
            elif dst and self.isa.code_address(insn) in by_addr and dst[1] == 64:
                outgoing[indices[dst[0]]] = frozenset({("code", self.isa.code_address(insn))})
            outgoing = tuple(outgoing)
            indirect = self.isa.is_indirect_branch(insn)
            if indirect:
                values = read(incoming, args[0])
                if values is not None:
                    for kind, target in values:
                        if kind == "code":
                            if op == "call":
                                call_edge(target, addr, outgoing)
                            else:
                                push(target, outgoing)
                helper_call = values is not None and any(k == "scalar" for k, v in values)
            else:
                helper_call = op == "call" and (insn.kernel_function is not None or self.isa.is_helper_symbol(insn.reloc_symbol) or
                                                 insn.reloc_symbol in {"memcpy", "memset"})
                if op in {"jmp", "call"} and not helper_call:
                    target = insn.reloc_target if insn.reloc_target is not None else self.isa.branch_target(args[0])
                    if op == "call":
                        call_edge(target, addr, outgoing)
                    else:
                        push(target, outgoing)
            if op == "ret":
                # Join return contexts of this callee; don't assume ABI preservation.
                for target in returns.get(owners[addr], set()):
                    push(target, outgoing[:-1] + ({},))
            elif helper_call:
                clobbered = list(outgoing)
                clobbered[-1] = {}
                for reg in ("RAX", "RCX", "RDX", "RSI", "RDI", "R8", "R9", "R10", "R11"):
                    clobbered[indices["X86_" + reg]] = None
                if addr in following:
                    push(following[addr], tuple(clobbered))
            elif op not in {"jmp", "call"}:
                if op in self.isa.CC_AUX and op.startswith("j"):
                    push(insn.reloc_target if insn.reloc_target is not None
                         else self.isa.branch_target(args[0]), outgoing)
                if addr in following:
                    push(following[addr], outgoing)

        targets = {}
        for insn in insns:
            if not self.isa.is_indirect_branch(insn):
                continue
            if insn.addr not in states:
                continue
            values = read(states[insn.addr], insn.operands[0])
            if values is None:
                raise ValueError(f"unresolved finite indirect target at 0x{insn.addr:x}: {insn.raw}")
            for kind, target in values:
                if kind == "code" and target in by_addr:
                    continue
                if insn.mnemonic == "call" and kind == "scalar" and target in helpers:
                    continue
                raise ValueError(f"invalid indirect target {kind}:0x{target:x} at 0x{insn.addr:x}")
            targets[insn.addr] = values
        return targets

    def append_indirect(self, lines: list[str], insn: NativeInsn,
                        targets: frozenset[tuple[str, int]], next_addr: int | None,
                        indent: str) -> None:
        reg = self.isa.reg_info(insn.operands[0])
        if reg is None or reg[1] != 64:
            raise ValueError(f"indirect target needs a 64-bit register: {insn.raw}")
        helpers = self.isa.helper_idents()
        lines.extend([f"{indent}/* 0x{insn.addr:x}: {self.isa.c_comment(insn.raw)} */",
                      f"{indent}{{",
                      f"{indent}\t__u64 __x86_target = X86_SIM_L_READ_REG({reg[0]});",
                      f"{indent}\tswitch (X86_SIM_L_REG_TAG({reg[0]})) {{"])
        for kind, tag in (("code", "X86_SIM_TAG_CODE"), ("scalar", "X86_SIM_TAG_SCALAR"),
                          ("scalar", "X86_SIM_TAG_HELPER_ID")):
            choices = sorted(target for k, target in targets if k == kind)
            if not choices:
                continue
            lines.extend([f"{indent}\tcase {tag}:", f"{indent}\t\tswitch (__x86_target) {{"])
            for target in choices:
                if kind == "code":
                    if insn.mnemonic == "call":
                        if next_addr is None:
                            raise ValueError(f"missing CALL continuation: {insn.raw}")
                        action = f"X86_SIM_X86_CALL(x86_l_{target:x}, 0x{next_addr:x}ULL);"
                    else:
                        action = f"goto x86_l_{target:x};"
                else:
                    action = f"X86_SIM_RUN_OP(X86_OP_CALL_HELPER, 0, 0, 0, 0, X86_SIM_HELPER_{helpers[target]}); break;"
                lines.append(f"{indent}\t\tcase 0x{target:x}ULL: {action}")
            lines.extend([f"{indent}\t\tdefault: __x86_sim_unresolved_indirect_target();",
                          f"{indent}\t\t}}", f"{indent}\t\tbreak;"])
        lines.extend([f"{indent}\tdefault: __x86_sim_unresolved_indirect_target();",
                      f"{indent}\t}}", f"{indent}}}"])

    def append_branch_or_ret(self, lines: list[str], insn: NativeInsn, addrs: set[int],
                             indent: str = "\t", next_addr: int | None = None,
                             call_functions: dict[int, str] | None = None,
                             subroutine: bool = False,
                             step_macro: str = "X86_SIM_RUN_OP",
                             ret_statement: str = "X86_SIM_X86_RET();",
                             return_targets: set[int] | None = None,
                             rodata_idents: dict[str, str] | None = None,
                             targets: dict[int, frozenset[tuple[str, int]]] | None = None) -> None:
        branch_macro = "X86_SIM_X86_SUB_JCC" if subroutine else "X86_SIM_X86_JCC"
        jump_macro = "X86_SIM_X86_SUB_JMP" if subroutine else "X86_SIM_X86_JMP"
        return_targets = return_targets or set()
        if insn.map_table is not None:
            dst, index = (self.isa.reg_info(operand)[0] for operand in insn.operands)
            lines.extend([f'{indent}/* Image-bound immutable capability table; private base is dead. */',
                          f'{indent}switch (X86_SIM_L_READ_REG({index}) << 3) {{'])
            for offset, value in insn.map_table:
                if isinstance(value, tuple):
                    is_value, expression = value
                    encoded = self.isa.enc('X86_OP_MOV_LOAD_MAP_PTR', dst=dst,
                                  aux='X86_MAP_PTR_AUX_VALUE' if is_value else '0', imm=self.isa.c_ptr_u64(expression))
                else:
                    encoded = self.isa.enc('X86_OP_MOV_IMM', dst=dst, imm=self.isa.c_u64(value))
                step = f'{step_macro}({encoded.op}, {encoded.dst}, {encoded.src}, {encoded.flags}, {encoded.aux}, {encoded.imm});'
                lines.append(f'{indent}case {offset}ULL: {step.rstrip(";")}; break;')
            lines.extend([f'{indent}default: X86_SIM_L_ARCHITECTURAL_FAULT();', f'{indent}}}'])
            return
        if insn.code_table is not None:
            destination, index = [self.isa.reg_info(operand)[0] for operand in insn.operands]
            lines.extend([f'{indent}/* Capture image-bound code identity before scheduled instructions. */',
                          f'{indent}switch (X86_SIM_L_READ_REG({index}) << 2) {{'])
            for offset, target in insn.code_table:
                lines.append(f'{indent}case {offset}ULL: X86_SIM_X86_CODE_ADDRESS({destination}, 0x{target:x}ULL); break;')
            lines.extend([f'{indent}default: __x86_sim_unresolved_indirect_target();', f'{indent}}}'])
            return
        if self.isa.is_indirect_branch(insn):
            self.append_indirect(lines, insn, (targets or {}).get(insn.addr, frozenset()), next_addr, indent)
            return
        if insn.mnemonic == "call" and insn.kernel_function is not None:
            lines.extend(self.isa.kfunc_codegen.call(insn.kernel_function, indent))
            return
        if (insn.kernel_function is not None and insn.mnemonic in {"cmp", "test"}
                and insn.reloc_type and "GOTPCREL" in insn.reloc_type
                and not insn.symbol_offset and self.isa.is_mem(insn.operands[0])):
            width = self.isa.operand_width(insn.operands[0])
            rhs = self.isa.reg_info(insn.operands[1])
            right = f'X86_SIM_L_READ_REG({rhs[0]})' if rhs else self.isa.c_u64(self.isa.parse_int(insn.operands[1]))
            operator = '-' if insn.mnemonic == 'cmp' else '&'
            lines.extend([indent + 'do {',
                indent + f'    __u64 __kf_left = (__u64)(long)&{insn.reloc_symbol};',
                indent + f'    __u64 __kf_right = {right};',
                indent + f'    __u64 __kf_value = x86_apply_width(__kf_left {operator} __kf_right, X86_WIDTH_{width});'])
            if insn.mnemonic == 'cmp':
                lines.append(indent + f'    X86_SIM_L_SET_SUB_FLAGS(__kf_left, __kf_right, __kf_value, X86_WIDTH_{width});')
            else:
                lines.append(indent + f'    X86_SIM_L_SET_LOGIC_FLAGS(__kf_value, X86_WIDTH_{width});')
            lines.append(indent + '} while (0);')
            return
        if (insn.kernel_function is None and insn.mnemonic == "mov"
                and insn.reloc_type == "R_X86_64_PC32" and insn.reloc_symbol
                and not self.isa.is_helper_symbol(insn.reloc_symbol)
                and len(insn.operands) == 2 and self.isa.is_mem(insn.operands[0])
                and (self.isa.is_int(insn.operands[1]) or
                     (self.isa.reg_info(insn.operands[1]) and not self.isa.reg_info(insn.operands[1])[2]))):
            # A RIP-relative store writes the relocated native data object.
            # Native-link embeds that object in P's image, so the store targets
            # the same read-only bytes that the PC32 loads read.
            rhs = self.isa.reg_info(insn.operands[1])
            width = self.isa.operand_width(insn.operands[0], rhs[1] if rhs else 64)
            address = self.isa.relocated_data_address(insn, rodata_idents or {})
            value = f'X86_SIM_L_READ_REG({rhs[0]})' if rhs else self.isa.c_u64(self.isa.parse_int(insn.operands[1]))
            size = {8: 'u8', 16: 'u16', 32: 'u32', 64: 'u64'}[width]
            lines.extend([f"{indent}/* 0x{insn.addr:x}: {self.isa.c_comment(insn.raw)} */",
                indent + f'asm volatile("*({size} *)(%0 + 0) = %1" :: "r"((__u64)({address})), "r"((__u64)({value})) : "memory");'])
            return
        if (insn.kernel_function is None and insn.mnemonic in {"cmp", "test"}
                and insn.reloc_type == "R_X86_64_PC32" and insn.reloc_symbol
                and not self.isa.is_helper_symbol(insn.reloc_symbol)
                and len(insn.operands) == 2 and self.isa.is_mem(insn.operands[0])
                and (self.isa.is_int(insn.operands[1]) or self.isa.reg_info(insn.operands[1]))):
            # A RIP-relative data operand reads the relocated address, as the
            # PC32 MOV_LOAD form does; flags follow the memory CMP/TEST step.
            rhs = self.isa.reg_info(insn.operands[1])
            width = self.isa.operand_width(insn.operands[0], rhs[1] if rhs else 64)
            address = self.isa.relocated_data_address(insn, rodata_idents or {})
            right = f'X86_SIM_L_READ_REG({rhs[0]})' if rhs else self.isa.c_u64(self.isa.parse_int(insn.operands[1]))
            operator = '-' if insn.mnemonic == 'cmp' else '&'
            lines.extend([f"{indent}/* 0x{insn.addr:x}: {self.isa.c_comment(insn.raw)} */",
                indent + 'do {',
                indent + f'    __u64 __rip_left = X86_SIM_L_READ_MEM_VALUE(X86_REG_NONE, {self.isa.mem_aux(insn.operands[0])}, {address}, X86_WIDTH_{width}, 0);',
                indent + f'    __u64 __rip_right = x86_apply_width({right}, X86_WIDTH_{width});',
                indent + f'    __u64 __rip_value = x86_apply_width(__rip_left {operator} __rip_right, X86_WIDTH_{width});'])
            if insn.mnemonic == 'cmp':
                lines.extend([indent + f'    X86_SIM_L_SET_SUB_FLAGS(__rip_left, __rip_right, __rip_value, X86_WIDTH_{width});',
                    indent + f'    __x86_of = __x86_sf ^ ((__s64)x86_sign_extend(__rip_left, X86_WIDTH_{width}) < (__s64)x86_sign_extend(__rip_right, X86_WIDTH_{width}));'])
            else:
                lines.append(indent + f'    X86_SIM_L_SET_LOGIC_FLAGS(__rip_value, X86_WIDTH_{width});')
            lines.append(indent + '} while (0);')
            return
        if insn.mnemonic == "mul":
            source = self.isa.reg_info(insn.operands[0]) if len(insn.operands) == 1 else None
            if source is None or source[1] != 64:
                raise ValueError(f"unsupported unsigned multiply form: {insn.raw}")
            lines.extend([f"{indent}/* 0x{insn.addr:x}: {self.isa.c_comment(insn.raw)} */",
                          f"{indent}x86_sim_inline_mul(&__x86_inline_bindings, {source[0]});"])
            return
        address = self.isa.code_address(insn)
        if address in addrs and self.isa.reg_info(insn.operands[0])[1] == 64:
            lines.append(f"{indent}/* 0x{insn.addr:x}: {self.isa.c_comment(insn.raw)} */")
            lines.append(f"{indent}X86_SIM_X86_CODE_ADDRESS({self.isa.reg_info(insn.operands[0])[0]}, 0x{address:x}ULL);")
            return
        if insn.mnemonic in self.isa.CC_AUX and insn.mnemonic.startswith("j"):
            lines.append(f"{indent}/* 0x{insn.addr:x}: {self.isa.c_comment(insn.raw)} */")
            target = (
                insn.reloc_target
                if insn.reloc_target is not None
                else self.isa.branch_target(insn.operands[0]) if insn.operands else 0
            )
            if target in return_targets:
                lines.append(f"{indent}if (X86_SIM_L_EVAL_CC({self.isa.CC_AUX[insn.mnemonic]}))")
                lines.append(f"{indent}\t{ret_statement}")
                return
            if target in addrs:
                lines.append(
                    f"{indent}{branch_macro}({self.isa.CC_AUX[insn.mnemonic]}, "
                    f"0x{insn.addr:x}, 0x{target:x}, x86_l_{target:x});"
                )
            else:
                raise ValueError(f"unsupported external branch target in {insn.raw}")
            return
        if insn.mnemonic == "jmp":
            if self.isa.is_helper_symbol(insn.reloc_symbol):
                # A sibling helper call returns to this function's caller, rather
                # than the placeholder displacement carried by the proof ELF.
                encoded = self.isa.encode(self.isa.replace(insn, mnemonic="call"), rodata_idents or {})
                self.isa.append_encoded_step(lines, encoded, indent, step_macro)
                lines.append(f"{indent}{ret_statement}")
                return
            if len(insn.operands) != 1 or not self.isa.has_direct_branch_target(insn.operands[0]):
                raise ValueError(f"unsupported indirect jump target in {insn.raw}")
            lines.append(f"{indent}/* 0x{insn.addr:x}: {self.isa.c_comment(insn.raw)} */")
            target = (
                insn.reloc_target
                if insn.reloc_target is not None
                else self.isa.branch_target(insn.operands[0]) if insn.operands else 0
            )
            if target in return_targets:
                lines.append(f"{indent}{ret_statement}")
                return
            if target in addrs:
                lines.append(
                    f"{indent}{jump_macro}(0x{insn.addr:x}, 0x{target:x}, "
                    f"x86_l_{target:x});"
                )
            else:
                raise ValueError(f"unsupported external jump target in {insn.raw}")
            return
        if insn.mnemonic == "call":
            lines.append(f"{indent}/* 0x{insn.addr:x}: {self.isa.c_comment(insn.raw)} */")
            if self.isa.is_helper_symbol(insn.reloc_symbol) or insn.reloc_symbol in {"memcpy", "memset"}:
                encoded = self.isa.encode(insn, rodata_idents or {})
                self.isa.append_encoded_step(lines, encoded, indent, step_macro)
                return
            if insn.operands:
                call_reg = self.isa.reg_info(insn.operands[0])
                if call_reg is not None:
                    encoded = self.isa.encode(insn, rodata_idents or {})
                    self.isa.append_encoded_step(lines, encoded, indent, step_macro)
                    return
            target = (
                insn.reloc_target
                if insn.reloc_target is not None
                else self.isa.branch_target(insn.operands[0]) if insn.operands else 0
            )
            if call_functions and target in call_functions:
                if next_addr is None:
                    raise ValueError(f"cannot compute return address for {insn.raw}")
                lines.append(
                    f"{indent}X86_SIM_X86_CALL({call_functions[target]}, "
                    f"0x{next_addr:x}ULL);"
                )
                return
            raise ValueError(f"unsupported unresolved call target in {insn.raw}")
            return
        if insn.mnemonic == "ud2":
            lines.append(f"{indent}/* 0x{insn.addr:x}: {self.isa.c_comment(insn.raw)} */")
            lines.append(f"{indent}X86_SIM_L_INVALID_OPCODE_FAULT();")
            return
        if insn.mnemonic == "ret":
            lines.append(f"{indent}/* 0x{insn.addr:x}: {self.isa.c_comment(insn.raw)} */")
            lines.append(f"{indent}{ret_statement}")
            return
        self.isa.append_step(lines, insn, indent, step_macro, rodata_idents)


class Arm64CallReturnShaping:
    """Pass 5: retain native call targets, continuations and actual-value dispatch."""

    def __init__(self, isa):
        self.isa = isa

    def indirect_targets(self, insns: list[NativeInsn]) -> dict[int, frozenset[tuple[str, int]]]:
        """Finite reaching constants, joined over the native CFG, never last-seen guesses.

        This is specialization analysis, not an executable ISA reference. Unknown
        values stay unknown; every emitted dispatch also checks the actual value.
        Code pointers are offsets in the same local code space as call/ret labels.
        """
        by_addr = {i.addr: i for i in insns}
        next_addr = {a.addr: b.addr for a, b in zip(insns, insns[1:])}
        # An adjacent CMP fact is usable only if every edge executes that CMP.
        entries = {self.isa.branch_target(i.operands[-1]) for i in insns
                   if i.mnemonic in {"b", "cbz", "cbnz", "tbz", "tbnz"}
                   or i.mnemonic.startswith("b.")}
        entries |= {self.isa.branch_target(i.operands[1]) for i in insns if i.mnemonic == "adr"}
        entries |= {self.isa.branch_target(i.operands[0]) for i in insns
                    if i.mnemonic == "bl" and not i.reloc_symbol}
        entries |= {next_addr[i.addr] for i in insns if i.mnemonic in {"bl", "blr"}}
        states = {insns[0].addr: (None,) * 31}
        queue = self.isa.deque([insns[0].addr])
        # Scalars come only from literal definitions; arithmetic is not guessed.
        def read(state, reg):
            index = self.isa.target_register(reg)
            if reg in {"xzr", "wzr"}:
                return frozenset({("scalar", 0)})
            return state[index] if index is not None else None

        def joined(left, right):
            return None if left is None or right is None else left | right

        def push(addr, state):
            if addr not in by_addr:
                raise ValueError(f"branch target 0x{addr:x} is outside the linked program")
            old = states.get(addr)
            merged = state if old is None else tuple(joined(a, b) for a, b in zip(old, state))
            if old != merged:
                states[addr] = merged
                queue.append(addr)

        while queue:
            addr = queue.popleft()
            insn = by_addr[addr]
            op, args = insn.mnemonic, insn.operands
            incoming = states[addr]
            outgoing = list(incoming)
            if op in self.isa.GPR_WRITE_OPS or op == "adr":
                written = [args[0]]
                if op == "ldp":
                    written.append(args[1])
                for reg in written:
                    index = self.isa.target_register(reg)
                    if index is not None:
                        outgoing[index] = None
            if op == "mov":
                index = self.isa.target_register(args[0])
                if index is not None:
                    if args[1].startswith("#"):
                        value = self.isa.parse_shifted_imm(args, 1) & ((1 << (self.isa.reg_width(args[0]) * 8)) - 1)
                        outgoing[index] = frozenset({("scalar", value)})
                    else:
                        values = read(incoming, args[1])
                        if self.isa.reg_width(args[0]) == 8:
                            outgoing[index] = values
                        elif values is not None and all(k == "scalar" for k, v in values):
                            outgoing[index] = frozenset((k, v & 0xffffffff) for k, v in values)
            elif op == "adr":
                index = self.isa.target_register(args[0])
                if index is not None:
                    outgoing[index] = frozenset({("code", self.isa.branch_target(args[1]))})
            elif op == "csel" and self.isa.reg_width(args[0]) == 8:
                index = self.isa.target_register(args[0])
                if index is not None:
                    outgoing[index] = joined(read(incoming, args[1]), read(incoming, args[2]))
            # Pre/post-index loads and stores also write their address register.
            for position, arg in enumerate(args):
                if arg.startswith("[") and (arg.endswith("!") or position + 1 < len(args)):
                    base = self.isa.split_operands(arg.removeprefix("[").split("]", 1)[0])[0]
                    index = self.isa.target_register(base)
                    if index is not None:
                        outgoing[index] = None
            if op in {"bl", "blr"}:
                # AAPCS caller-saved registers cannot retain an old helper ID.
                outgoing[:19] = [None] * 19
                outgoing[30] = None
                if op == "bl" and not insn.reloc_symbol:
                    callee = list(incoming)
                    callee[30] = frozenset({("code", next_addr[addr])})
                    push(self.isa.branch_target(args[0]), tuple(callee))
            if op == "b" and self.isa.is_kfunc_symbol(insn.reloc_symbol):
                continue
            if op == "b":
                push(self.isa.branch_target(args[0]), tuple(outgoing))
            elif op.startswith("b.") or op in {"cbz", "cbnz", "tbz", "tbnz"}:
                taken, fallthrough = tuple(outgoing), tuple(outgoing)
                previous = by_addr.get(addr - 4)
                # This fact comes from the actual hardware CMP/branch pair. In
                # particular, Cilium reuses a map value proven ==1 as helper ID1.
                if (op in {'b.eq', 'b.ne'} and addr not in entries and previous is not None
                        and previous.mnemonic == 'cmp' and self.isa.reg_width(previous.operands[0]) == 8
                        and previous.operands[1].startswith('#')):
                    index = self.isa.target_register(previous.operands[0])
                    if index is not None:
                        equal = list(outgoing)
                        equal[index] = frozenset({('scalar', self.isa.parse_shifted_imm(previous.operands, 1))})
                        if op == 'b.eq':
                            taken = tuple(equal)
                        else:
                            fallthrough = tuple(equal)
                push(self.isa.branch_target(args[-1]), taken)
                if addr in next_addr:
                    push(next_addr[addr], fallthrough)
            elif op in {"br", "blr"}:
                values = read(incoming, args[0])
                if values is not None:
                    for kind, target in values:
                        if kind == "code":
                            callee = list(incoming)
                            if op == "blr":
                                callee[30] = frozenset({("code", next_addr[addr])})
                            push(target, tuple(callee))
                if op == "blr" and addr in next_addr:
                    push(next_addr[addr], tuple(outgoing))
            elif op != "ret" and addr in next_addr:
                push(next_addr[addr], tuple(outgoing))

        targets = {}
        for insn in insns:
            if insn.mnemonic not in {"br", "blr"}:
                continue
            if insn.addr not in states:
                # The instructions remain emitted; LLVM removes unreachable labels.
                continue
            values = read(states[insn.addr], insn.operands[0])
            if values is None:
                raise ValueError(f"unbounded indirect target at 0x{insn.addr:x}: {insn.raw}")
            for kind, target in values:
                if kind == "code" and target in by_addr:
                    continue
                if kind == "scalar" and target in self.isa.HELPER_IDENTS:
                    continue
                raise ValueError(f"invalid indirect target {kind}:0x{target:x} at 0x{insn.addr:x}")
            targets[insn.addr] = values
        return targets

    def return_targets(self, insns, indirect):
        """Call-site continuations reaching each return, excluding callee CFGs.

        Each emitted return still tests actual LR. This removes impossible
        cross-subroutine edges from the global return ladder, not value checks.
        """
        by_addr = {i.addr: i for i in insns}
        following = {a.addr: b.addr for a, b in zip(insns, insns[1:])}
        callers = {insns[0].addr: set()}
        for i in insns:
            targets = ({self.isa.branch_target(i.operands[0])} if i.mnemonic == 'bl' and not i.reloc_symbol
                       else {v for k, v in indirect.get(i.addr, ()) if k == 'code'}
                       if i.mnemonic == 'blr' else set())
            for target in targets:
                callers.setdefault(target, set()).add(following[i.addr])
        returns = {i.addr: set() for i in insns if i.mnemonic in {'ret', 'br'}
                   or (i.mnemonic == 'b' and self.isa.is_kfunc_symbol(i.reloc_symbol))}
        for entry, continuations in callers.items():
            pending, seen = [entry], set()
            while pending:
                addr = pending.pop()
                if addr in seen:
                    continue
                seen.add(addr)
                i = by_addr[addr]
                op = i.mnemonic
                external_tail = op == 'b' and self.isa.is_kfunc_symbol(i.reloc_symbol)
                if op in {'ret', 'br'} or external_tail:
                    returns.setdefault(addr, set()).update(continuations)
                if op == 'ret' or external_tail:
                    continue
                if op == 'br':
                    pending.extend(v for k, v in indirect.get(addr, ()) if k == 'code')
                    continue
                if op == 'b' or op.startswith('b.') or op in {'cbz', 'cbnz', 'tbz', 'tbnz'}:
                    pending.append(self.isa.branch_target(i.operands[-1]))
                if op != 'b' and addr in following:
                    pending.append(following[addr])
        return returns

    def append_indirect(self, lines, insn, targets, next_addr):
        register = self.isa.reg_const(insn.operands[0])
        lines.extend(["\t{", f"\t\t__u64 __a64_target = ARM64_SIM_L_READ_REG({register});",
                      f"\t\tif (ARM64_SIM_L_REG_TAG({register}) == ARM64_SIM_TAG_CODE) {{",
                      "\t\t\tswitch (__a64_target) {"])
        for kind, target in sorted(targets):
            if kind == "code":
                action = (f"ARM64_SIM_A64_CALL({self.isa.label(target)}, 0x{next_addr:x}ULL);"
                          if insn.mnemonic == "blr" else f"goto {self.isa.label(target)};")
                lines.append(f"\t\t\tcase 0x{target:x}ULL: {action} break;")
        lines.extend(["\t\t\tdefault: ARM64_SIM_L_REJECT_PC(); break;", "\t\t\t}",
                      "\t\t} else {", "\t\t\tswitch (__a64_target) {"])
        for kind, target in sorted(targets):
            if kind == "scalar":
                link = f"ARM64_SIM_A64_LINK(0x{next_addr:x}ULL); " if insn.mnemonic == "blr" else ""
                tail = " ARM64_SIM_A64_RET();" if insn.mnemonic == "br" else ""
                lines.append(f"\t\t\tcase {target}ULL: {link}ARM64_SIM_BPF_CALL_{self.isa.HELPER_IDENTS[target]}();{tail} break;")
        lines.extend(["\t\t\tdefault: ARM64_SIM_L_REJECT_PC(); break;", "\t\t\t}", "\t\t}", "\t}"])

    def append_insn(self, lines: list[str], insn: NativeInsn, all_addrs: set[int],
                    next_addr: int | None,
                    targets: frozenset[tuple[str, int]] | None,
                    rodata_idents: dict[str, str],
                    reloc_idents: dict[str, str]) -> None:
        lines.append(f"\t/* 0x{insn.addr:x}: {self.isa.c_comment(insn.raw)} */")
        op = insn.mnemonic
        if insn.source_pointer is not None and op == "ldr":
            mem = self.isa.parse_mem(insn.operands, 1)
            if self.isa.reg_width(insn.operands[0]) != 8 or mem.index != "ARM64_REG_NONE" or mem.offset or mem.flags or insn.reloc_addend:
                raise ValueError(f"source-map GOT load must retain its exact base: {insn.raw}")
            value, _ = insn.source_pointer
            tag = "ARM64_SIM_TAG_MAP_VALUE" if value else "ARM64_SIM_TAG_MAP_PTR"
            lines.append(f"\tARM64_SIM_L_WRITE_REG_PTR_TAG({self.isa.reg_const(insn.operands[0])}, ARM64_SIM_L_READ_REG_PTR({mem.base}), {tag});")
            return
        if op.startswith("b."):
            target = self.isa.branch_target(insn.operands[0])
            lines.append(f"\tARM64_SIM_A64_JCC({self.isa.COND[op.split('.', 1)[1]]}, 0x{insn.addr:x}, 0x{target:x}, {self.isa.label(target)});")
            return
        if op == "b" and self.isa.is_kfunc_symbol(insn.reloc_symbol):
            lines.append(f"\tARM64_SIM_KFUNC_VOID_CALL({insn.reloc_symbol});")
            lines.append(f"\tARM64_SIM_A64_RET_TO(ARM64_X30, ARM64_SIM_RET_CASES_{insn.addr:x});")
            return
        if op == "b":
            target = self.isa.branch_target(insn.operands[0])
            lines.append(f"\tARM64_SIM_A64_JMP(0x{insn.addr:x}, 0x{target:x}, {self.isa.label(target)});")
            return
        if op in {"cbz", "cbnz"}:
            target = self.isa.branch_target(insn.operands[1])
            macro = "ARM64_SIM_A64_CBZ" if op == "cbz" else "ARM64_SIM_A64_CBNZ"
            if insn.operands[0].lower().startswith("w"):
                macro += "_W"
            lines.append(f"\t{macro}({self.isa.reg_const(insn.operands[0])}, 0x{insn.addr:x}, 0x{target:x}, {self.isa.label(target)});")
            return
        if op in {"tbz", "tbnz"}:
            target = self.isa.branch_target(insn.operands[2])
            macro = "ARM64_SIM_A64_TBZ" if op == "tbz" else "ARM64_SIM_A64_TBNZ"
            lines.append(f"\t{macro}({self.isa.reg_const(insn.operands[0])}, {self.isa.parse_imm(insn.operands[1])}, 0x{insn.addr:x}, 0x{target:x}, {self.isa.label(target)});")
            return
        if op == "bl":
            if insn.reloc_symbol in {"memcpy", "memset"}:
                lines.append(f"\tARM64_SIM_A64_LINK(0x{next_addr:x}ULL);")
                if insn.reloc_symbol == "memset":
                    # The compiler selects this representation only when native
                    # facts prove a bounded zero fill into map storage. The
                    # checker still checks the complete destination extent.
                    lines.extend([
                        '#if defined(__bpf__) || defined(__BPF__)',
                        '\t{',
                        '\t\t__u64 __fill_length = ARM64_SIM_L_READ_REG(ARM64_X2);',
                        '\t\tint __fill_contract = ARM64_SIM_L_REG_TAG(ARM64_X0) == ARM64_SIM_TAG_MAP_VALUE &&',
                        '\t\t\t(__u8)ARM64_SIM_L_READ_REG(ARM64_X1) == 0 && __fill_length <= 4096ULL;',
                        '\t\tif (__builtin_constant_p(__fill_contract) && __fill_contract) {',
                        '\t\t\tstatic const __u8 __fill_zero[4096] = {0};',
                        '\t\t\tif (__fill_length)',
                        '\t\t\t\tbpf_probe_read_kernel(ARM64_SIM_L_READ_REG_PTR(ARM64_X0), __fill_length, __fill_zero);',
                        '\t\t\tARM64_SIM_L_MEMORY_TAG_TRANSFER((__s64)(long)ARM64_SIM_L_READ_REG_PTR(ARM64_X0), ARM64_SIM_TAG_MAP_VALUE, 0, ARM64_SIM_TAG_SCALAR, __fill_length, 0);',
                        '\t\t\tARM64_SIM_L_HELPER_CLOBBERS();',
                        '\t\t} else { ARM64_SIM_LIBC_MEMSET(); }',
                        '\t}',
                        '#else',
                        '\tARM64_SIM_LIBC_MEMSET();',
                        '#endif',
                    ])
                else:
                    lines.append("\tARM64_SIM_LIBC_MEMCPY();")
                return
            if self.isa.is_kfunc_symbol(insn.reloc_symbol):
                lines.append(f"\tARM64_SIM_A64_LINK(0x{next_addr:x}ULL);")
                lines.append(f"\tARM64_SIM_KFUNC_VOID_CALL({insn.reloc_symbol});")
                return
            if self.isa.is_helper_symbol(insn.reloc_symbol):
                lines.append(f"\tARM64_SIM_A64_LINK(0x{next_addr:x}ULL);")
                lines.append(f"\tARM64_SIM_BPF_CALL_{insn.reloc_symbol}();")
                return
            target = self.isa.branch_target(insn.operands[0])
            if target not in all_addrs or next_addr is None:
                raise ValueError(f"unsupported call target in {insn.raw}")
            lines.append(f"\tARM64_SIM_A64_CALL({self.isa.label(target)}, 0x{next_addr:x}ULL);")
            return
        if op == "adr":
            lines.append(f"\tARM64_SIM_A64_ADR({self.isa.reg_const(insn.operands[0])}, 0x{self.isa.branch_target(insn.operands[1]):x}ULL);")
            return
        if op in {"br", "blr"}:
            self.append_indirect(lines, insn, targets or frozenset(), next_addr)
            return
        if op == "ret":
            register = self.isa.reg_const(insn.operands[0]) if insn.operands else "ARM64_X30"
            lines.append(f"\tARM64_SIM_A64_RET_TO({register}, ARM64_SIM_RET_CASES_{insn.addr:x});")
            return
        if op == "orr" and insn.operands[2].startswith("#") and self.isa.reg_width(insn.operands[0]) == 4:
            # Clear the immediate's bits before adding them: exactly the same OR,
            # while the checker retains the incoming upper bound across the AND.
            # The empty tied-register barrier keeps LLVM from folding it back.
            mask = self.isa.parse_imm(insn.operands[2]) & 0xffffffff
            lines.extend([
                "\t{",
                f"\t\t__u64 __a64_or = ARM64_SIM_L_READ_REG({self.isa.reg_const(insn.operands[1])}) & {0xffffffff ^ mask}ULL;",
                "\t\tARM64_SIM_L_ADDRESS_OPACITY(__a64_or);",
                f"\t\tARM64_SIM_L_WRITE_REG_WIDTH({self.isa.reg_const(insn.operands[0])}, __a64_or + {mask}ULL, ARM64_WIDTH_32);",
                "\t}",
            ])
            return
        enc = self.isa.encode(insn, rodata_idents, reloc_idents)
        lines.append(
            f"\tARM64_SIM_RUN_KNOWN_OP3({enc.op}, {enc.dst}, {enc.src}, {enc.src2}, {enc.src3}, "
            f"{enc.width}, {enc.aux}, {enc.imm});"
        )
        # A recovered native read resumes at PC+4. The explicit edge also keeps
        # that continuation when function/section layout differs from listing order.
        if enc.op in {"ARM64_OP_LOAD", "ARM64_OP_LDRSB", "ARM64_OP_LDRSH",
                      "ARM64_OP_LDRSW", "ARM64_OP_LDP", "ARM64_OP_LOAD_D0",
                      "ARM64_OP_LOAD_Q0", "ARM64_OP_LDADD", "ARM64_OP_LDSET",
                      "ARM64_OP_LDCLR"}:
            lines.append(f"\tgoto {self.isa.label(insn.addr + 4)};")


def _arm64_counted_region_plan(insns, *, isa, incoming, predecessors, _skip_reverse=False, _skip_byte=False):
    """Structure a single-entry native counting loop with its exact induction values."""
    successors = {i.addr: set() for i in insns}
    by_addr = {i.addr: n for n, i in enumerate(insns)}
    for n, i in enumerate(insns):
        if i.mnemonic not in {'b', 'ret'} and n + 1 < len(insns):
            successors[i.addr].add(insns[n + 1].addr)
        if (i.mnemonic == 'b' or i.mnemonic.startswith('b.') or
                i.mnemonic in {'cbz', 'cbnz', 'tbz', 'tbnz'}):
            if not i.reloc_symbol:
                successors[i.addr].add(isa.branch_target(i.operands[-1]))
    live, todo = set(), [insns[0].addr] if insns else []
    while todo:
        pc = todo.pop()
        if pc in live or pc not in by_addr:
            continue
        live.add(pc)
        todo.extend(successors[pc])
        i = insns[by_addr[pc]]
        if i.mnemonic == 'bl' and not i.reloc_symbol:
            todo.append(isa.branch_target(i.operands[0]))
    reverse = {i.addr: set() for i in insns}
    for pc, targets in successors.items():
        for target in targets:
            if target in reverse:
                reverse[target].add(pc)
    def writes_reg(i, reg):
        if i.mnemonic in {'bl', 'blr'}:
            return True
        destinations = i.operands[:2 if i.mnemonic == 'ldp' else 1] if i.mnemonic in isa.GPR_WRITE_OPS else ()
        if any(isa.reg_const(r) == reg for r in destinations):
            return True
        # A post/pre-index memory base is also a definition.
        return any('!' in op or (op.startswith('[') and not op.endswith(']'))
                   for op in i.operands)

    # Keep a zero-based two-byte comparison induction in a numeric iterator.
    # The original loads, comparisons, flags and early exits execute in order.
    order, cursor = [], 0
    for n in range(1, len(insns) - 15):
        if n < cursor:
            continue
        body = insns[n:n + 16]
        if [i.mnemonic for i in body] != [
                'add', 'ldrb', 'cmp', 'b.ne', 'cmp', 'b.eq', 'add', 'ldrb',
                'cbz', 'ldrb', 'cmp', 'b.ne', 'add', 'add', 'ldrb', 'cbnz']:
            continue
        head, load, cmp1, ne1, limit, eq, addr, read, zero, read2, cmp2, ne2, addr2, step, read3, back = body
        counter = step.operands[0]
        reg = isa.reg_const(counter)
        if (not counter.startswith('x') or
                step.operands != (counter, counter, '#0x2') or
                limit.operands[0] != 'w' + counter[1:] or
                not limit.operands[1].startswith('#') or
                head.operands[2] != counter or addr.operands[2] != counter or
                addr2.operands[1:] != (addr.operands[1], counter) or
                load.operands[1] != '[' + head.operands[0] + ']' or
                read.operands[1] != '[' + addr.operands[0] + ', #1]' or
                read2.operands[1] != '[' + head.operands[0] + ', #1]' or
                read3.operands != (read.operands[0], '[' + addr2.operands[0] + ', #2]') or
                cmp1.operands != (read.operands[0], load.operands[0]) or
                cmp2.operands != (read.operands[0], read2.operands[0]) or
                zero.operands[0] != read.operands[0] or
                back.operands[0] != read.operands[0] or
                isa.branch_target(back.operands[1]) != head.addr or
                any(b.addr != a.addr + 4 for a, b in zip(body, body[1:]))):
            continue
        bound = isa.parse_imm(limit.operands[1])
        nodes = {i.addr for i in body}
        if (not 0 < bound < (1 << 23) or bound % 2 or
                any(writes_reg(i, reg) for i in body if i is not step) or
                any((reverse[i.addr] & live) - nodes for i in body[1:]) or
                (reverse[head.addr] & live) - nodes != {insns[n - 1].addr} or
                any((predecessors.get(i.addr, set()) & live) - nodes
                    for i in body[1:]) or
                any(isa.branch_target(i.operands[-1]) in nodes
                    for i in (ne1, eq, zero, ne2))):
            continue
        initialized = False
        for earlier in reversed(insns[:n]):
            if earlier.mnemonic == 'mov' and earlier.operands == (counter, 'xzr'):
                initialized = True
                break
            if (earlier.addr in incoming or writes_reg(earlier, reg) or
                    earlier.mnemonic in {'bl', 'blr', 'ret', 'b'}):
                break
        if not initialized:
            continue
        order.extend(range(cursor, n))
        order.extend(['#if defined(__bpf__) || defined(__BPF__)',
                      '{ int __a64_path_iter;',
                      f'bpf_for(__a64_path_iter, 0, {bound // 2 + 1}) {{'])
        order.append(('header', n,
                      f'ARM64_SIM_L_WRITE_REG_WIDTH({reg}, (__u64)__a64_path_iter * 2U, ARM64_WIDTH_64);'))
        order.extend(range(n + 1, n + 12))
        # The iterator gives even offsets 0..bound; the earlier equality exit
        # excludes bound here. The local clamp is therefore an identity on P.
        # Keep this bound at the final +2 read rather than in the loop state.
        order.append(('header', n + 12,
                      f'{{ __u64 __a64_path_read_offset = ARM64_SIM_L_READ_REG({reg}); '
                      'asm volatile("" : "+r"(__a64_path_read_offset)); '
                      f'if (__a64_path_read_offset > {bound - 2}ULL) __a64_path_read_offset = {bound - 2}ULL; '
                      f'ARM64_SIM_L_WRITE_REG_WIDTH({reg}, __a64_path_read_offset, ARM64_WIDTH_64); }}'))
        order.extend(range(n + 13, n + 15))
        order.append(('branch', n + 15,
                      f'if (!ARM64_SIM_L_READ_REG({isa.reg_const(back.operands[0])})) goto {isa.label(back.addr + 4)};'))
        order.extend(['}', f'goto {isa.label(isa.branch_target(eq.operands[0]))};',
                      '}', '#else'])
        order.extend(range(n, n + 16))
        order.append('#endif')
        cursor = n + 16
    if order:
        order.extend(range(cursor, len(insns)))
        return order

    # Keep a zero-based byte-copy induction in the numeric iterator. The
    # dominating masked, nonzero length proves the terminal comparison fits.
    order, cursor = [], 0
    byte_rewrites = []
    for n in (() if _skip_byte else range(2, len(insns) - 7)):
        if n < cursor:
            continue
        body = insns[n:n + 8]
        compare, equal, step, load, test, store, advance, back = body
        if [i.mnemonic for i in body] != ['cmp', 'b.eq', 'add', 'ldrb', 'tst', 'strb', 'mov', 'b.ne']:
            continue
        if len(compare.operands) != 2:
            continue
        limit, counter = compare.operands
        if not (counter.startswith('x') and limit.startswith('x')):
            continue
        bounddef = insns[n - 1]
        if (bounddef.addr in incoming or bounddef.mnemonic != 'sub' or len(bounddef.operands) != 3 or
                bounddef.operands[0] != 'w' + limit[1:] or
                not bounddef.operands[1].startswith('w') or
                bounddef.operands[2] != '#0x1'):
            continue
        length = bounddef.operands[1]
        if (len(step.operands) != 3 or step.operands[1:] != (counter, '#0x1') or
                advance.operands != (counter, step.operands[0]) or
                len(load.operands) != 2 or len(store.operands) != 2 or
                store.operands[0] != load.operands[0] or
                test.operands != (load.operands[0], '#0xff') or
                isa.branch_target(back.operands[0]) != compare.addr or
                any(b.addr != a.addr + 4 for a, b in zip(body, body[1:]))):
            continue
        source = re.fullmatch(r'\[(x[0-9]+), ' + re.escape(counter) + r'\]', load.operands[1])
        dest = re.fullmatch(r'\[(x[0-9]+), ' + re.escape(counter) + r'\]', store.operands[1])
        if not source or not dest:
            continue
        changed = {isa.reg_const(r) for r in (counter, step.operands[0], load.operands[0])}
        if (len(changed) != 3 or changed & {isa.reg_const(r) for r in (limit, length, source[1], dest[1])}):
            continue
        nodes = {i.addr for i in body}
        exit_pc = isa.branch_target(equal.operands[0])
        if (exit_pc in nodes or (reverse[compare.addr] & live) - nodes != {bounddef.addr} or
                any((reverse[i.addr] & live) - nodes for i in body[1:]) or
                any((predecessors.get(i.addr, set()) & live) - nodes for i in body[1:])):
            continue
        # This straight-line predecessor region has no alternate entrances.
        # Other conditional edges leave it; its CBZ excludes zero before SUB.
        mask, zero, initialized = None, False, False
        nonzero = set()
        for earlier in reversed(insns[:n - 1]):
            if earlier.mnemonic == 'mov' and earlier.operands == (counter, 'xzr'):
                initialized = True
            elif writes_reg(earlier, isa.reg_const(counter)):
                break
            if (earlier.mnemonic == 'cbz' and earlier.operands[0] == length and
                    isa.branch_target(earlier.operands[1]) not in nodes and
                    isa.branch_target(earlier.operands[1]) <= earlier.addr):
                zero = True
            nonzero = {r for r in nonzero if not writes_reg(earlier, isa.reg_const(r))}
            if (earlier.mnemonic == 'cbz' and
                    not earlier.addr < isa.branch_target(earlier.operands[1]) <= bounddef.addr):
                nonzero.add(earlier.operands[0])
            if writes_reg(earlier, isa.reg_const(length)):
                if earlier.mnemonic == 'csel' and len(earlier.operands) == 4:
                    k = by_addr[earlier.addr]
                    literal, comparison = insns[k - 2:k] if k >= 2 else (None, None)
                    src, cap, condition = earlier.operands[1:]
                    if (literal is not None and condition in {'lo', 'cc'} and src in nonzero and src != cap and
                            literal.mnemonic == 'mov' and literal.operands[0] == cap and
                            literal.operands[1].startswith('#') and
                            comparison.mnemonic == 'cmp' and
                            comparison.operands == (src, literal.operands[1]) and
                            comparison.addr not in incoming and earlier.addr not in incoming):
                        mask = isa.parse_imm(literal.operands[1])
                        zero = True
                if (earlier.mnemonic == 'and' and len(earlier.operands) == 3 and
                        earlier.operands[0] == length and earlier.operands[2].startswith('#')):
                    mask = isa.parse_imm(earlier.operands[2])
                break
            if (earlier.addr in incoming or earlier.mnemonic in {'b', 'bl', 'blr', 'ret'} or
                    (earlier.mnemonic.startswith('b.') or earlier.mnemonic in {'cbz', 'cbnz', 'tbz', 'tbnz'}) and
                    earlier.addr < isa.branch_target(earlier.operands[-1]) <= bounddef.addr):
                break
        if not (zero and initialized and mask is not None and 0 < mask < (1 << 23)):
            continue
        enc = isa.encode(compare, {}, {})
        order.extend(range(cursor, n))
        rewrite_start = len(order)
        order.extend(['#if defined(__bpf__) || defined(__BPF__)',
                      '{ int __a64_path_iter;',
                      f'bpf_for(__a64_path_iter, 0, {mask}) {{'])
        order.append(('branch', n,
                      f'ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(counter)}, (__u64)__a64_path_iter, ARM64_WIDTH_64); '
                      f'ARM64_SIM_RUN_KNOWN_OP3({enc.op}, {enc.dst}, {enc.src}, {enc.src2}, {enc.src3}, {enc.width}, {enc.aux}, {enc.imm});'))
        order.append(('branch', n + 1,
                      f'if (ARM64_SIM_L_EVAL_COND(ARM64_COND_EQ)) goto {isa.label(exit_pc)};'))
        order.extend(range(n + 2, n + 7))
        order.append(('branch', n + 7,
                      f'if (!ARM64_SIM_L_EVAL_COND(ARM64_COND_NE)) goto {isa.label(back.addr + 4)};'))
        order.extend(['}', f'goto {isa.label(exit_pc)};', '}', '#else'])
        order.extend(range(n, n + 8))
        order.append('#endif')
        byte_rewrites.append((n, n + 8, order[rewrite_start:]))
        cursor = n + 8
    if order:
        # Independent native loops keep their own exact induction plans.
        # Replace only an untouched contiguous native region in that plan;
        # overlapping representations retain the existing byte-copy plan.
        order.extend(range(cursor, len(insns)))
        prior = arm64_counted_region_plan(
            insns, isa=isa, incoming=incoming, predecessors=predecessors,
            _skip_reverse=_skip_reverse, _skip_byte=True)
        for begin, end, replacement in byte_rewrites:
            original = list(range(begin, end))
            matches = [k for k in range(len(prior) - len(original) + 1)
                       if prior[k:k + len(original)] == original]
            if len(matches) != 1:
                return order
            k = matches[0]
            prior[k:k + len(original)] = replacement
        return prior

    # Derive both indices of a reverse byte copy from the numeric iterator.
    # The native ANDS supplies the exact nonzero byte count on this path.
    for n in (() if _skip_reverse else range(len(insns) - 14)):
        body = insns[n:n + 15]
        if [i.mnemonic for i in body] != [
                'ands', 'b.eq', 'add', 'mov', 'mov', 'sub', 'lsr', 'cmp',
                'b.hi', 'ldrb', 'sub', 'strb', 'add', 'cmp', 'b.ne']:
            continue
        mask, zero, base, init, count, pre, shift, guard, fail, load, dec, store, step, compare, back = body
        value, index, counter, bound = mask.operands[0], pre.operands[0], init.operands[0], count.operands[0]
        if (not value.startswith('w') or not index.startswith('w') or
                not counter.startswith('x') or not bound.startswith('w') or
                mask.operands[2:] != ('#0xff',) or
                base.operands != (index, index, value) or
                init.operands != (counter, 'xzr') or count.operands != (bound, value) or
                pre.operands != (index, index, '#0x1') or
                shift.operands != (value, index, '#8') or
                guard.operands != (value, '#0x7c') or
                dec.operands != pre.operands or
                step.operands != (counter, counter, '#0x1') or
                compare.operands != ('x' + bound[1:], counter) or
                isa.branch_target(back.operands[0]) != shift.addr or
                isa.branch_target(zero.operands[0]) in {i.addr for i in body[2:]} or
                any(b.addr != a.addr + 4 for a, b in zip(body, body[1:]))):
            continue
        src = re.fullmatch(r'\[(x\d+), ' + re.escape(index) + r', uxtw\]', load.operands[1])
        dst = re.fullmatch(r'\[(x\d+), ' + re.escape(counter) + r'\]', store.operands[1])
        regs = {isa.reg_const(r) for r in (value, index, counter, bound)}
        if (len(regs) != 4 or not src or not dst or
                load.operands[0] != value or store.operands[0] != value or
                any(isa.reg_const(m.group(1)) in regs for m in (src, dst)) or
                isa.branch_target(fail.operands[0]) in {i.addr for i in body[2:]}):
            continue
        entries = reverse[base.addr] & live
        valid_entries = {zero.addr}
        for pc in entries - valid_entries:
            k = by_addr[pc]
            edge, literal = insns[k], insns[k - 1]
            if (edge.mnemonic == 'b' and isa.branch_target(edge.operands[0]) == base.addr and
                    literal.mnemonic == 'mov' and literal.operands == (value, '#0xff') and
                    literal.addr + 4 == edge.addr and (reverse[pc] & live) == {literal.addr} and
                    pc not in incoming):
                valid_entries.add(pc)
        if (entries != valid_entries or
                predecessors.get(base.addr, set()) - valid_entries):
            continue
        if any((reverse[i.addr] & live) !=
               ({pre.addr, back.addr} if i == shift else {body[k - 1].addr}) or
                predecessors.get(i.addr, set()) -
                ({pre.addr, back.addr} if i == shift else {body[k - 1].addr})
               for k, i in enumerate(body[3:], 3)):
            continue
        enc = isa.encode(compare, {}, {})
        order = []
        order.extend(['#if defined(__bpf__) || defined(__BPF__)',
                      '{ __u32 __a64_reverse_start = (__u32)ARM64_SIM_L_READ_REG(' + isa.reg_const(index) + ');',
                      'int __a64_reverse_iter;',
                      'bpf_for(__a64_reverse_iter, 0, (__u32)ARM64_SIM_L_READ_REG(' + isa.reg_const(bound) + ')) {'])
        order.append(('header', n + 6,
                      f'ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(index)}, (__u32)(__a64_reverse_start - (__u32)__a64_reverse_iter), ARM64_WIDTH_32); '
                      f'ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(counter)}, (__u32)__a64_reverse_iter, ARM64_WIDTH_64);'))
        order.extend(range(n + 7, n + 13))
        order.append(('branch', n + 13,
                      f'ARM64_SIM_RUN_KNOWN_OP3({enc.op}, {enc.dst}, {enc.src}, {enc.src2}, {enc.src3}, {enc.width}, {enc.aux}, {enc.imm});'))
        order.append(('branch', n + 14,
                      f'if (!ARM64_SIM_L_EVAL_COND(ARM64_COND_NE)) goto {isa.label(back.addr + 4)};'))
        order.extend(['}', f'goto {isa.label(back.addr + 4)};', '}', '#else'])
        order.extend(range(n + 6, n + 15))
        order.append('#endif')
        prior = arm64_counted_region_plan(insns, isa=isa, incoming=incoming,
                                          predecessors=predecessors, _skip_reverse=True,
                                           _skip_byte=_skip_byte)
        original = list(range(n + 6, n + 15))
        for k in range(len(prior) - len(original) + 1):
            if prior[k:k + len(original)] == original:
                return prior[:k] + order + prior[k + len(original):]

    # The compact memcpy loop advances X by eight and compares its next
    # W position. A native clamp proves the W comparison cannot wrap.
    for n in range(len(insns) - 6):
        init, load, store, step, temp, compare, back = insns[n:n + 7]
        if ([i.mnemonic for i in insns[n:n + 7]] !=
                ['mov', 'ldr', 'str', 'add', 'add', 'cmp', 'b.ls']):
            continue
        counter, value = init.operands[0], load.operands[0]
        reg = isa.reg_const(counter)
        if (not counter.startswith('x') or init.operands != (counter, 'xzr')
                or len(load.operands) != 2 or len(store.operands) != 2
                or not value.startswith('x') or store.operands[0] != value
                or step.operands != (counter, counter, '#0x8')
                or len(temp.operands) != 3 or not temp.operands[0].startswith('w')
                or isa.reg_const(temp.operands[0]) != isa.reg_const(value)
                or not temp.operands[1].startswith('w')
                or isa.reg_const(temp.operands[1]) != reg
                or temp.operands[2] != '#0x8'
                or len(compare.operands) != 2
                or compare.operands[0] != temp.operands[0]
                or not compare.operands[1].startswith('w')
                or isa.branch_target(back.operands[0]) != load.addr
                or any(b.addr != a.addr + 4 for a, b in zip(insns[n:n + 6], insns[n + 1:n + 7]))):
            continue
        bound_reg = isa.reg_const(compare.operands[1])
        if bound_reg in {reg, isa.reg_const(value)}:
            continue
        memory_ok = True
        for op in (load, store):
            mem = re.fullmatch(r'\[(x\d+), ' + re.escape(counter) + r'\]', op.operands[1])
            if (not mem or isa.reg_const(mem.group(1)) in
                    {reg, isa.reg_const(value), bound_reg}):
                memory_ok = False
        body = {i.addr for i in insns[n + 1:n + 7]}
        if (not memory_ok or any((reverse[pc] & live) - body - {init.addr} for pc in body)
                or any(pc in incoming for pc in body if pc != load.addr)):
            continue
        upper = 4095
        seen, pending, valid = set(), [init.addr], True
        while pending and valid:
            pc = pending.pop()
            if pc in seen:
                continue
            seen.add(pc)
            preds = reverse[pc] & live
            if not preds or pc == insns[0].addr:
                valid = False
                break
            for pred in preds:
                i = insns[by_addr[pred]]
                if (i.mnemonic == 'mov' and len(i.operands) == 2
                        and i.operands[0] == compare.operands[1]
                        and i.operands[1].startswith('#')
                        and 0 <= isa.parse_imm(i.operands[1]) <= upper):
                    continue
                if (i.mnemonic in {'b.lo', 'b.cc'} and by_addr[pred]
                        and isa.branch_target(i.operands[0]) == pc):
                    test = insns[by_addr[pred] - 1]
                    if (test.mnemonic == 'cmp' and len(test.operands) in {2, 3}
                            and test.operands[0] == compare.operands[1]
                            and test.operands[1].startswith('#')
                            and 0 < isa.parse_shifted_imm(test.operands, 1) <= upper + 1
                            and reverse[pred] & live == {test.addr}
                            and pred not in incoming):
                        continue
                if writes_reg(i, bound_reg):
                    valid = False
                    break
                pending.append(pred)
        if not valid:
            continue
        order = list(range(n + 1))
        order.extend(['#if defined(__bpf__) || defined(__BPF__)', '{'])
        # Peel sixteen native iterations at their exact byte offsets. Each
        # iteration retains load-before-store ordering, both register updates,
        # the 32-bit CMP flags and the original stopping condition. No length
        # restriction is added: longer copies continue in the numeric iterator.
        from dataclasses import replace
        for offset in range(0, 128, 8):
            for native in (load, store, step, temp, compare):
                if native in (load, store):
                    base = native.operands[1][1:].split(',')[0]
                    native = replace(native, operands=(native.operands[0],
                                                       f'[{base}, #{offset}]'))
                enc = isa.encode(native, {}, {})
                order.append(
                    f'ARM64_SIM_RUN_KNOWN_OP3({enc.op}, {enc.dst}, {enc.src}, '
                    f'{enc.src2}, {enc.src3}, {enc.width}, {enc.aux}, {enc.imm});')
            order.append(
                f'if (!ARM64_SIM_L_EVAL_COND(ARM64_COND_LS)) goto {isa.label(back.addr + 4)};')
        order.extend(['int __a64_path_iter;',
                      f'__u32 __a64_copy_length = (__u32)ARM64_SIM_L_READ_REG({bound_reg});',
                      '__u32 __a64_copy_iterations = __a64_copy_length >> 3;',
                      'bpf_for(__a64_path_iter, 16, __a64_copy_iterations) {'])
        # The body copies at 0,8,...,8*(max(1,length/8)-1).
        # Keep the native comparison and its final register/flag state.
        order.append(('header', n + 1,
                      f'ARM64_SIM_L_WRITE_REG_WIDTH({reg}, (__u64)__a64_path_iter * 8ULL, ARM64_WIDTH_64);'))
        order.extend(range(n + 2, n + 5))
        enc = isa.encode(compare, {}, {})
        order.append(('branch', n + 5,
                      f'ARM64_SIM_RUN_KNOWN_OP3({enc.op}, {enc.dst}, {enc.src}, {enc.src2}, {enc.src3}, {enc.width}, {enc.aux}, {enc.imm});'))
        order.append(('branch', n + 6,
                      f'if (!ARM64_SIM_L_EVAL_COND(ARM64_COND_LS)) goto {isa.label(back.addr + 4)};'))
        order.extend(['}', f'goto {isa.label(back.addr + 4)};', '}', '#else'])
        order.extend(range(n + 1, n + 7))
        order.append('#endif')
        order.extend(range(n + 7, len(insns)))
        return order

    # A native stride-eight copy can use the existing numeric iterator when
    # a dominating unsigned comparison proves that its counter cannot wrap.
    # Keep each load/store and its metadata operations in their original order.
    for n in range(len(insns) - 8):
        init, base, load, store, temp, step, compare, advance, back = insns[n:n + 9]
        if ([i.mnemonic for i in insns[n:n + 9]] !=
                ['mov', 'add', 'ldr', 'str', 'add', 'add', 'cmp', 'mov', 'b.ls']):
            continue
        counter = init.operands[0]
        if (not counter.startswith('w') or init.operands != (counter, 'wzr') or
                len(compare.operands) != 2 or compare.operands[0] != counter or
                not compare.operands[1].startswith('w') or
                len(temp.operands) != 3 or temp.operands[1:] != (counter, '#0x8') or
                step.operands != (counter, counter, '#0x10') or
                advance.operands != (counter, temp.operands[0]) or
                isa.reg_const(temp.operands[0]) != isa.reg_const(load.operands[0]) or
                len(load.operands) != 2 or len(store.operands) != 2 or
                not temp.operands[0].startswith('w') or
                isa.reg_const(temp.operands[0]) == isa.reg_const(counter) or
                writes_reg(base, isa.reg_const(counter)) or
                (reverse[base.addr] & live) != {init.addr} or
                base.addr in incoming or
                store.operands[0] != load.operands[0] or
                not load.operands[0].startswith('x') or
                isa.branch_target(back.operands[0]) != load.addr or
                any(b.addr != a.addr + 4 for a, b in zip(insns[n:n + 8], insns[n + 1:n + 9]))):
            continue
        body = {i.addr for i in insns[n + 2:n + 9]}
        bound_reg = isa.reg_const(compare.operands[1])
        if (bound_reg in {isa.reg_const(counter), isa.reg_const(temp.operands[0])} or
                any(writes_reg(i, bound_reg) for i in insns[n:n + 9]) or
                any((reverse[pc] & live) - body - {base.addr} for pc in body) or
                any(pc in incoming for pc in body if pc != load.addr)):
            continue
        # Prove an existing native upper-bound edge dominates this entry.
        # Walking backwards stops only on that edge; other predecessors of
        # the same block still have to satisfy the proof.
        upper = None
        for j in range(1, n):
            test, guard = insns[j - 1:j + 1]
            if (test.mnemonic != 'cmp' or len(test.operands) != 2 or
                    isa.reg_const(test.operands[0]) != bound_reg or
                    not test.operands[1].startswith('#') or guard.mnemonic not in {'b.hs', 'b.cs'} or
                    guard.addr != test.addr + 4 or guard.addr in incoming):
                continue
            limit = isa.parse_imm(test.operands[1])
            if not 0 < limit <= 0xfffffff8:
                continue
            seen, pending, valid = set(), [init.addr], True
            while pending and valid:
                pc = pending.pop()
                if pc in seen:
                    continue
                seen.add(pc)
                preds = reverse[pc] & live
                if not preds or pc == insns[0].addr:
                    valid = False
                    break
                for pred in preds:
                    if pred == guard.addr and pc == guard.addr + 4:
                        continue
                    if writes_reg(insns[by_addr[pred]], bound_reg):
                        valid = False
                        break
                    pending.append(pred)
            if valid:
                upper = limit
                break
        if upper is None:
            continue
        order = list(range(n + 2))
        order.extend(['#if defined(__bpf__) || defined(__BPF__)',
                      '{ int __a64_path_iter;',
                      f'bpf_for(__a64_path_iter, 0, {max(1, (upper - 1) // 8)}) {{'])
        order.append(('header', n + 2,
                      f'ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(counter)}, (__u32)__a64_path_iter * 8U, ARM64_WIDTH_32);'))
        order.extend(range(n + 3, n + 6))
        # Preserve the native CMP separately so compare/branch fusion cannot
        # reintroduce the native back edge inside the numeric iterator.
        enc = isa.encode(compare, {}, {})
        order.append(('branch', n + 6,
                      f'ARM64_SIM_RUN_KNOWN_OP3({enc.op}, {enc.dst}, {enc.src}, {enc.src2}, {enc.src3}, {enc.width}, {enc.aux}, {enc.imm});'))
        order.append(n + 7)
        order.append(('branch', n + 8,
                      f'if (!ARM64_SIM_L_EVAL_COND(ARM64_COND_LS)) goto {isa.label(back.addr + 4)};'))
        order.extend(['}', f'goto {isa.label(back.addr + 4)};', '}', '#else'])
        order.extend(range(n + 2, n + 9))
        order.append('#endif')
        order.extend(range(n + 9, len(insns)))
        return order

    for n in range(1, len(insns) - 2):
        compare, branch, header = insns[n:n + 3]
        if branch.mnemonic == 'strb' and n + 3 < len(insns):
            branch, header = insns[n + 2:n + 4]
        if (compare.mnemonic != 'cmp' or len(compare.operands) != 2 or
                branch.mnemonic != 'b.eq' or not compare.operands[0].startswith('w') or
                not compare.operands[1].startswith('#')):
            continue
        bound = isa.parse_imm(compare.operands[1])
        if not 0 < bound < (1 << 23):
            continue
        counter = compare.operands[0]
        reachable, todo = set(), [header.addr]
        while todo:
            pc = todo.pop()
            if pc in reachable or pc not in by_addr:
                continue
            reachable.add(pc)
            todo.extend(successors[pc])
        if branch.addr not in reachable:
            continue
        nodes, todo = {header.addr}, [branch.addr]
        while todo:
            pc = todo.pop()
            if pc in nodes:
                continue
            nodes.add(pc)
            todo.extend(reverse[pc] & reachable)
        entries = {(pc, pred) for pc in nodes for pred in (reverse[pc] & live) - nodes}
        if len(entries) != 1:
            continue
        target, entry_pc = next(iter(entries))
        entry = insns[by_addr[entry_pc]]
        if (target != header.addr or entry.mnemonic != 'b' or
                entry_pc in incoming or entry_pc >= min(nodes) or
                any((predecessors.get(pc, set()) & live) - nodes - {entry_pc} for pc in nodes)):
            continue
        # A straight-line zero definition dominates the unique entry.
        initialized = False
        reg = isa.reg_const(counter)
        for earlier in reversed(insns[:by_addr[entry_pc]]):
            if earlier.mnemonic == 'mov' and earlier.operands == (counter, 'wzr'):
                initialized = True
                break
            if (earlier.addr in incoming or writes_reg(earlier, reg) or
                    earlier.mnemonic in {'bl', 'blr', 'ret', 'b'}):
                break
        if not initialized:
            continue
        writes = [insns[by_addr[pc]] for pc in nodes
                  if writes_reg(insns[by_addr[pc]], reg)]
        if (len(writes) != 1 or writes[0].mnemonic != 'add' or
                (writes[0].operands[:2] != (counter, counter) or len(writes[0].operands) != 3 or isa.parse_imm(writes[0].operands[2]) != 1) or
                any(insns[by_addr[pc]].mnemonic in {'bl', 'blr', 'ret'} for pc in nodes)):
            continue
        step = writes[0]
        # Every route to the equality test passes through its one increment.
        if not step.addr < compare.addr or any(
                pc in incoming for pc in nodes if pc != header.addr and
                predecessors.get(pc, set()) - nodes):
            continue
        test_reachable, todo = set(), [header.addr]
        while todo:
            pc = todo.pop()
            if pc == step.addr or pc in test_reachable or pc not in nodes:
                continue
            test_reachable.add(pc)
            todo.extend(successors[pc])
        if compare.addr in test_reachable:
            continue
        # One increment belongs to one outer iteration, including inner cycles.
        revisited, todo = set(), list(successors[step.addr])
        while todo:
            pc = todo.pop()
            if pc == header.addr or pc in revisited or pc not in nodes:
                continue
            revisited.add(pc)
            todo.extend(successors[pc])
        if step.addr in revisited:
            continue
        exit_pc = isa.branch_target(branch.operands[0])
        if exit_pc in nodes:
            continue
        chosen = nodes | {entry_pc}
        order = []
        for k, i in enumerate(insns):
            if i.addr == entry_pc:
                order.append('#if defined(__bpf__) || defined(__BPF__)')
                order.append('{ int __a64_path_iter;')
                order.append(f'bpf_for(__a64_path_iter, 0, {bound}) {{')
                order.append(k)
                for pc in sorted(nodes):
                    if pc == header.addr:
                        order.append(('header', by_addr[pc], f'ARM64_SIM_L_WRITE_REG_WIDTH({reg}, (__u32)__a64_path_iter, ARM64_WIDTH_32);'))
                        continue
                    i = insns[by_addr[pc]]
                    if i.mnemonic.startswith('b.'):
                        condition = 'ARM64_COND_' + i.mnemonic[2:].upper()
                        order.append(('branch', by_addr[pc],
                                      f'if (ARM64_SIM_L_EVAL_COND({condition})) goto {isa.label(isa.branch_target(i.operands[0]))};'))
                    else:
                        order.append(by_addr[pc])
                    if pc == branch.addr:
                        order.append('continue;')
                    elif (by_addr[pc] + 1 < len(insns) and
                          insns[by_addr[pc] + 1].addr not in nodes and
                          insns[by_addr[pc]].mnemonic not in {'b', 'ret'}):
                        order.append(f'goto {isa.label(insns[by_addr[pc] + 1].addr)};')
                order.extend(['}', f'goto {isa.label(exit_pc)};', '}', '#else'])
                for pc in sorted(chosen):
                    order.append(by_addr[pc])
                    kpc = by_addr[pc]
                    if (kpc + 1 < len(insns) and insns[kpc + 1].addr not in chosen
                            and insns[kpc].mnemonic not in {'b', 'ret'}):
                        order.append(f'goto {isa.label(insns[kpc + 1].addr)};')
                order.append('#endif')
            elif i.addr not in chosen:
                order.append(k)
        return order
    return list(range(len(insns)))


def arm64_copy_tail_entries(insns, *, isa, incoming, predecessors):
    """Select the exact native 4/2/1-byte tail sequence once per entry."""
    rewrites = {}
    for n in range(1, len(insns) - 17):
        body = insns[n:n + 18]
        if [i.mnemonic for i in body] != [
                'tbnz', 'tbnz', 'tbz', 'b', 'add', 'ldr', 'str', 'orr',
                'tbz', 'add', 'ldrh', 'strh', 'add', 'tbz', 'add',
                'ldrb', 'strb', 'b']:
            continue
        if any(i.reloc_symbol or i.source_pointer for i in body):
            continue
        exit_pc = isa.branch_target(body[17].operands[0])
        target = lambda k: body[k].operands[-1]
        expected = [
            ('w8', '#0x2', target(0)), ('w8', '#0x1', target(1)),
            ('w8', '#0x0', target(2)), (target(3),),
            ('x11', 'sp', '#0x68'), ('w10', '[x2, w9, uxtw]'),
            ('w10', '[x11, w9, uxtw]'), ('w9', 'w9', '#0x4'),
            ('w8', '#0x1', target(8)), ('x11', 'sp', '#0x68'),
            ('w10', '[x2, w9, uxtw]'), ('w10', '[x11, w9, uxtw]'),
            ('w9', 'w9', '#0x2'), ('w8', '#0x0', target(13)),
            ('x10', 'sp', '#0x68'), ('w8', '[x2, w9, uxtw]'),
            ('w8', '[x10, w9, uxtw]'), (target(17),)]
        def same_operands(actual, wanted):
            return len(actual) == len(wanted) and all(
                isa.parse_imm(a) == isa.parse_imm(b)
                if a.startswith('#') and b.startswith('#') else a == b
                for a, b in zip(actual, wanted))
        if any(not same_operands(i.operands, ops) for i, ops in zip(body, expected)):
            continue
        if (any(b.addr != a.addr + 4 for a, b in zip(body, body[1:])) or
                [isa.branch_target(target(k)) for k in (0, 1, 2, 3, 8, 13)] !=
                [body[4].addr, body[9].addr, exit_pc, body[14].addr,
                 body[2].addr, exit_pc]):
            continue
        nodes = {i.addr for i in body}
        if exit_pc in nodes or any(
                predecessors.get(i.addr, set()) - nodes for i in body[1:]):
            continue
        # Dispatch only on the native residual bits. Keep the incoming index
        # in its bounded register instead of cloning the tail for every index.
        # Each selected sequence performs exactly the native 4/2/1-byte accesses
        # and retains every architectural register update.
        lines = ['{', 'switch ((__u32)ARM64_SIM_L_READ_REG(ARM64_X8) & 7U) {']
        def emit(i):
            if i.mnemonic in {'ldr', 'ldrh', 'ldrb'}:
                # The embedded load continues at its adjacent selected store.
                enc = isa.encode(i, {}, {})
                lines.extend([
                    f'\t/* 0x{i.addr:x}: {isa.c_comment(i.raw)} */',
                    f'\tARM64_SIM_RUN_KNOWN_OP3({enc.op}, {enc.dst}, {enc.src}, '
                    f'{enc.src2}, {enc.src3}, {enc.width}, {enc.aux}, {enc.imm});',
                ])
            elif i.mnemonic in {'str', 'strh', 'strb'}:
                # The matched block sets the destination to SP + 0x68 immediately
                # before its load/store pair. Lower that known stack coordinate
                # directly; do not redispatch the destination's register tag.
                # UXTW and the current architectural W9 retain the native index,
                # including ORR's behavior for an arbitrary incoming index.
                width = {'str': 4, 'strh': 2, 'strb': 1}[i.mnemonic]
                value_reg = 'ARM64_X8' if width == 1 else 'ARM64_X10'
                lines.extend([
                    f'\t/* 0x{i.addr:x}: {isa.c_comment(i.raw)} */',
                    '\tARM64_SIM_L_STACK_WRITE(__a64_sp + 0x68 + '
                    '(__u32)ARM64_SIM_L_READ_REG(ARM64_X9), '
                    f'{width}, ARM64_SIM_L_READ_REG({value_reg}));',
                ])
            else:
                isa.calls.append_insn(lines, i, nodes | {exit_pc}, None, None, {}, {})
        for bits in range(8):
            lines.append(f'case {bits}U: {{')
            for mask, block, count in ((4, 4, 4), (2, 9, 4), (1, 14, 3)):
                if bits & mask:
                    for i in body[block:block + count]:
                        emit(i)
            lines.extend([f'goto {isa.label(exit_pc)};', '}'])
        lines.extend(['}', '}'])
        emit(body[0])
        rewrites[n] = ('branch', n, '\n'.join(lines), nodes)
    return rewrites


def _arm64_indexed_qword_loops(plan, insns, *, isa, incoming, predecessors):
    """Count stride-eight copies when native definitions bound their length."""
    by_addr = {i.addr: n for n, i in enumerate(insns)}
    reverse = {i.addr: set() for i in insns}
    for n, i in enumerate(insns):
        if i.mnemonic not in {'b', 'ret'} and n + 1 < len(insns):
            reverse[insns[n + 1].addr].add(i.addr)
        if not i.reloc_symbol and (i.mnemonic == 'b' or i.mnemonic.startswith('b.') or
                                  i.mnemonic in {'cbz', 'cbnz', 'tbz', 'tbnz'}):
            target = isa.branch_target(i.operands[-1])
            if target in reverse:
                reverse[target].add(i.addr)

    def writes(i, reg):
        destinations = i.operands[:2 if i.mnemonic == 'ldp' else 1] if i.mnemonic in isa.GPR_WRITE_OPS else ()
        if any(isa.reg_const(r) == reg for r in destinations):
            return True
        for idx, op in enumerate(i.operands):
            is_pre = '!' in op and op.startswith('[')
            is_post = (op.startswith('[') and op.endswith(']') and
                       idx + 1 == len(i.operands) - 1 and i.operands[idx + 1].startswith('#'))
            is_split = op.startswith('[') and not op.endswith(']')
            if is_pre or is_post or is_split:
                m = re.match(r'^\[(x\d+|sp)\b', op)
                if m is None or isa.reg_const(m.group(1)) == reg:
                    return True
        return False

    def guarded_upper(branch, successor, reg, low_word):
        conditions = {'b.ls': (True, 0), 'b.cc': (True, -1), 'b.lo': (True, -1),
                      'b.eq': (True, 0), 'b.hi': (False, 0), 'b.cs': (False, -1),
                      'b.hs': (False, -1), 'b.ne': (False, 0)}
        if branch.mnemonic not in conditions or branch.reloc_symbol:
            return None
        taken, adjustment = conditions[branch.mnemonic]
        target = isa.branch_target(branch.operands[-1])
        position = by_addr[branch.addr]
        if position + 1 >= len(insns) or target == insns[position + 1].addr:
            return None
        if (successor == target) != taken:
            return None
        # Only flag-preserving moves/stores may separate CMP and its edge.
        # An alternate entry after CMP cannot inherit its comparison fact.
        for k in range(position - 1, -1, -1):
            if insns[k + 1].addr in incoming:
                return None
            compare = insns[k]
            if compare.mnemonic == 'cmp':
                if (len(compare.operands) < 2 or isa.reg_const(compare.operands[0]) != reg or
                        not compare.operands[1].startswith('#') or
                        compare.operands[0].startswith('w') and not low_word):
                    return None
                limit = isa.parse_shifted_imm(compare.operands, 1) + adjustment
                return limit if 0 <= limit < (1 << 23) else None
            if compare.mnemonic not in {'mov', 'str', 'strb', 'strh', 'stp', 'nop'} or writes(compare, reg):
                return None
        return None

    _cycle_invariant = object()

    def upper_before(pc, reg, seen, low_word=False, pass_seen=frozenset()):
        key = pc, reg, low_word
        if pc in pass_seen:
            return _cycle_invariant
        if key in seen or not reverse[pc]:
            return None
        seen = seen | {key}
        next_pass_seen = pass_seen | {pc}
        bounds = []
        saw_cycle = False
        for pred in reverse[pc]:
            i = insns[by_addr[pred]]
            guard = guarded_upper(i, pc, reg, low_word)
            if guard is not None:
                bounds.append(guard)
                continue
            if i.mnemonic in {'bl', 'blr'}:
                if (i.mnemonic != 'bl' or not i.reloc_symbol or
                        not (isa.is_helper_symbol(i.reloc_symbol) or isa.is_kfunc_symbol(i.reloc_symbol) or
                             i.reloc_symbol in {'memset', 'memcpy', 'memmove'}) or
                        reg not in {isa.reg_const('x' + str(n)) for n in range(19, 29)}):
                    return None
            if writes(i, reg):
                if i.mnemonic == 'and' and i.operands[-1].startswith('#'):
                    bound = isa.parse_imm(i.operands[-1])
                elif i.mnemonic == 'mov' and i.operands[1].startswith('#'):
                    bound = isa.parse_imm(i.operands[1])
                elif i.mnemonic == 'mov':
                    operand = i.operands[1]
                    bound = 0 if operand in {'wzr', 'xzr'} else upper_before(pred, isa.reg_const(operand), seen, low_word or i.operands[0].startswith('w'))
                elif i.mnemonic == 'csel' and len(i.operands) == 4:
                    dst_op, t_op, f_op, csel_cond = i.operands
                    lw = low_word or dst_op.startswith('w')
                    # Check if a preceding CMP/SUBS clamps one arm of CSEL (e.g. cmp/subs w21, #0xff; mov w8, #0xff; csel w2, w21, w8, cc).
                    clamped = {}
                    clamped_arm = 0 if csel_cond in {'cc', 'lo', 'ls'} else (1 if csel_cond in {'hi', 'cs', 'hs'} else None)
                    clamped_op = (t_op, f_op)[clamped_arm] if clamped_arm is not None else None
                    if clamped_op and clamped_op not in {'wzr', 'xzr'}:
                        clamped_reg = isa.reg_const(clamped_op)
                        pos = by_addr[pred]
                        for k in range(pos - 1, -1, -1):
                            if insns[k + 1].addr in incoming:
                                break
                            c_i = insns[k]
                            if ((c_i.mnemonic == 'cmp' and len(c_i.operands) >= 2) or
                                    (c_i.mnemonic == 'subs' and len(c_i.operands) >= 3)):
                                op_idx = 0 if c_i.mnemonic == 'cmp' else 1
                                imm_idx = op_idx + 1
                                c_reg = isa.reg_const(c_i.operands[op_idx])
                                c_narrow = c_i.operands[op_idx].startswith('w')
                                if c_reg == clamped_reg and (not c_narrow or lw):
                                    lim = None
                                    rhs_op = c_i.operands[imm_idx]
                                    if rhs_op.startswith('#'):
                                        lim = isa.parse_shifted_imm(c_i.operands, imm_idx)
                                    elif (len(c_i.operands) == imm_idx + 1 and
                                          rhs_op not in {'wzr', 'xzr'} and
                                          re.fullmatch(r'[xw]\d+', rhs_op)):
                                        v = upper_before(c_i.addr, isa.reg_const(rhs_op), seen, rhs_op.startswith('w'))
                                        if v is not None and v is not _cycle_invariant:
                                            lim = v
                                    if lim is not None:
                                        if csel_cond in {'cc', 'lo', 'cs', 'hs'} and 1 <= lim < (1 << 23):
                                            clamped[clamped_arm] = lim - 1
                                        elif csel_cond in {'ls', 'hi'} and 0 <= lim < (1 << 23):
                                            clamped[clamped_arm] = lim
                                break
                            if (c_i.mnemonic in {'adds', 'subs', 'ands', 'bics', 'adcs', 'sbcs', 'ngcs', 'cmp', 'cmn', 'tst', 'ccmp', 'ccmn', 'b', 'bl', 'blr', 'br', 'ret', 'cbz', 'cbnz', 'tbz', 'tbnz'} or c_i.mnemonic.startswith('b.') or writes(c_i, clamped_reg)):
                                break
                    values = []
                    for arm_idx, operand in enumerate((t_op, f_op)):
                        if arm_idx in clamped:
                            values.append(clamped[arm_idx])
                        elif operand in {'wzr', 'xzr'}:
                            values.append(0)
                        else:
                            v = upper_before(pred, isa.reg_const(operand), seen, lw)
                            values.append(None if v is _cycle_invariant else v)
                    bound = max(values) if values and all(v is not None for v in values) else None
                else:
                    return None
                if bound is _cycle_invariant:
                    return None
                if bound is not None and i.operands[0].startswith('w'):
                    bound = bound & 0xffffffff if i.mnemonic in {'and', 'mov'} else min(bound, 0xffffffff)
            else:
                bound = upper_before(pred, reg, seen, low_word, next_pass_seen)
            if bound is _cycle_invariant:
                saw_cycle = True
                continue
            if bound is None or not 0 <= bound < (1 << 23):
                return None
            bounds.append(bound)
        if not bounds:
            return _cycle_invariant if saw_cycle else None
        return max(bounds)

    for n in range(1, len(insns) - 6):
        load, store, temp, step, compare, back = insns[n:n + 6]
        if [i.mnemonic for i in insns[n:n + 6]] != ['ldr', 'str', 'add', 'add', 'cmp', 'b.ls']:
            continue
        counter, value = step.operands[0], load.operands[0]
        if (not re.fullmatch(r'x\d+', counter) or not re.fullmatch(r'x\d+', value) or
                step.operands != (counter, counter, '#0x8') or
                temp.operands != (value, counter, '#0x10') or
                len(compare.operands) != 2 or compare.operands[0] != value or
                not re.fullmatch(r'x\d+', compare.operands[1]) or
                store.operands[0] != value or
                isa.branch_target(back.operands[0]) != load.addr or
                any(b.addr != a.addr + 4 for a, b in zip(insns[n:n + 5], insns[n + 1:n + 6]))):
            continue
        regs = {isa.reg_const(r) for r in (counter, value, compare.operands[1])}
        if len(regs) != 3:
            continue
        memories = [re.fullmatch(r'\[(x\d+), ' + re.escape(counter) + r'\]', i.operands[1]) for i in (load, store)]
        if any(m is None or isa.reg_const(m[1]) in regs for m in memories):
            continue
        body = {i.addr for i in insns[n:n + 6]}
        if any(i.mnemonic == 'bl' and not i.reloc_symbol and
               isa.branch_target(i.operands[0]) in body for i in insns):
            continue
        if (reverse[load.addr] != {insns[n - 1].addr, back.addr} or
                any(reverse[i.addr] != {insns[k - 1].addr} or predecessors.get(i.addr, set()) - body
                    for k, i in enumerate(insns[n + 1:n + 6], n + 1))):
            continue
        initialized = False
        for i in reversed(insns[:n]):
            if writes(i, isa.reg_const(counter)):
                initialized = i.mnemonic == 'mov' and i.operands in {(counter, 'xzr'), ('w' + counter[1:], 'wzr')}
                break
            if i.addr in incoming or i.mnemonic in {'b', 'bl', 'blr', 'ret'} or i.mnemonic.startswith('b.') or i.mnemonic in {'cbz', 'cbnz', 'tbz', 'tbnz'}:
                break
        upper = upper_before(insns[n - 1].addr, isa.reg_const(compare.operands[1]), set()) if initialized else None
        if upper is None or upper is _cycle_invariant:
            continue
        original = list(range(n, n + 6))
        positions = [k for k in range(len(plan) - 5) if plan[k:k + 6] == original]
        if len(positions) != 1:
            continue
        exit_label = isa.label(insns[n + 6].addr)
        enc = isa.encode(compare, {}, {})
        replacement = ['#if defined(__bpf__) || defined(__BPF__)',
                       '{ int __a64_qword_iter;',
                       f'bpf_for(__a64_qword_iter, 0, {max(1, upper // 8)}) {{',
                       ('header', n, f'ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(counter)}, (__u64)__a64_qword_iter * 8ULL, ARM64_WIDTH_64);'),
                       *range(n + 1, n + 4),
                       ('branch', n + 4, f'ARM64_SIM_RUN_KNOWN_OP3({enc.op}, {enc.dst}, {enc.src}, {enc.src2}, {enc.src3}, {enc.width}, {enc.aux}, {enc.imm});'),
                       ('branch', n + 5, f'if (!ARM64_SIM_L_EVAL_COND(ARM64_COND_LS)) goto {exit_label};'),
                       '}', f'goto {exit_label};', '}', '#else', *original, '#endif']
        pos = positions[0]
        plan[pos:pos + 6] = replacement
    # The word-index form compares counter+16, then restores counter+8
    # before testing LS. Its CMP flags survive MOV and remain live at exit.
    for n in range(1, len(insns) - 7):
        load, store, advance, endpoint, compare, move, back = insns[n:n + 7]
        if [i.mnemonic for i in insns[n:n + 7]] != ['ldr', 'str', 'add', 'add', 'cmp', 'mov', 'b.ls']:
            continue
        counter, temporary = endpoint.operands[0], advance.operands[0]
        if (not re.fullmatch(r'w\d+', counter) or not re.fullmatch(r'w\d+', temporary) or
                load.operands[0] != 'x' + temporary[1:] or store.operands[0] != load.operands[0] or
                advance.operands != (temporary, counter, '#0x8') or
                endpoint.operands != (counter, counter, '#0x10') or
                len(compare.operands) != 2 or compare.operands[0] != counter or
                not re.fullmatch(r'w\d+', compare.operands[1]) or
                move.operands != (counter, temporary) or
                isa.branch_target(back.operands[0]) != load.addr or
                any(b.addr != a.addr + 4 for a, b in zip(insns[n:n + 6], insns[n + 1:n + 7]))):
            continue
        regs = {isa.reg_const(r) for r in (counter, temporary, compare.operands[1])}
        if len(regs) != 3:
            continue
        memories = [re.fullmatch(r'\[(x\d+), ' + re.escape(counter) + r', uxtw\]', i.operands[1])
                    for i in (load, store)]
        if any(m is None or isa.reg_const(m[1]) in regs for m in memories):
            continue
        body = {i.addr for i in insns[n:n + 7]}
        if any(i.mnemonic == 'bl' and not i.reloc_symbol and
               isa.branch_target(i.operands[0]) in body for i in insns):
            continue
        if (reverse[load.addr] != {insns[n - 1].addr, back.addr} or
                any(reverse[i.addr] != {insns[k - 1].addr} or predecessors.get(i.addr, set()) - body
                    for k, i in enumerate(insns[n + 1:n + 7], n + 1))):
            continue
        initialized = False
        for i in reversed(insns[:n]):
            if writes(i, isa.reg_const(counter)):
                initialized = (i.mnemonic == 'mov' and
                               i.operands in {(counter, 'wzr'), ('x' + counter[1:], 'xzr')})
                break
            if (i.addr in incoming or i.mnemonic in {'b', 'bl', 'blr', 'ret'} or
                    i.mnemonic.startswith('b.') or i.mnemonic in {'cbz', 'cbnz', 'tbz', 'tbnz'}):
                break
        upper = upper_before(insns[n - 1].addr, isa.reg_const(compare.operands[1]), set(), True) if initialized else None
        if upper is None:
            continue
        original = list(range(n, n + 7))
        positions = [k for k in range(len(plan) - 6) if plan[k:k + 7] == original]
        if len(positions) != 1:
            continue
        exit_label = isa.label(insns[n + 7].addr)
        enc = isa.encode(compare, {}, {})
        replacement = ['#if defined(__bpf__) || defined(__BPF__)',
                       '{ int __a64_word_qword_iter; __u32 __a64_word_last = 0;',
                       f'bpf_for(__a64_word_qword_iter, 0, {max(1, upper // 8)}) {{',
                       '__a64_word_last = (__u32)__a64_word_qword_iter;',
                       ('header', n, f'ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(counter)}, (__u32)__a64_word_qword_iter * 8U, ARM64_WIDTH_32);'),
                       *range(n + 1, n + 4),
                       ('branch', n + 4, f'ARM64_SIM_RUN_KNOWN_OP3({enc.op}, {enc.dst}, {enc.src}, {enc.src2}, {enc.src3}, {enc.width}, {enc.aux}, {enc.imm});'),
                       n + 5,
                       ('branch', n + 6, 'if (!ARM64_SIM_L_EVAL_COND(ARM64_COND_LS)) break;'),
                       '}',
                       '__u32 __a64_word_end = (__a64_word_last + 1U) * 8U;',
                       f'ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(temporary)}, __a64_word_end, ARM64_WIDTH_32);',
                       f'ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(counter)}, __a64_word_end, ARM64_WIDTH_32);',
                       f'goto {exit_label};', '}', '#else', *original, '#endif']
        pos = positions[0]
        plan[pos:pos + 7] = replacement
    return plan


def _arm64_literal_countdowns(plan, insns, *, isa, incoming, predecessors):
    """Use exact literal W countdown values, including the final zero round."""
    by_addr = {i.addr: n for n, i in enumerate(insns)}
    edges = {i.addr: set() for i in insns}
    for n, i in enumerate(insns):
        if i.mnemonic not in {'b', 'ret'} and n + 1 < len(insns):
            edges[i.addr].add(insns[n + 1].addr)
        if not i.reloc_symbol and (i.mnemonic == 'b' or i.mnemonic.startswith('b.') or
                                  i.mnemonic in {'cbz', 'cbnz', 'tbz', 'tbnz'}):
            edges[i.addr].add(isa.branch_target(i.operands[-1]))

    def writes(i, reg):
        # Native calls preserve X19..X28. Other destination writes and
        # memory writeback must still be included in the recurrence proof.
        destinations = i.operands[:2 if i.mnemonic == 'ldp' else 1] if i.mnemonic in isa.GPR_WRITE_OPS else ()
        return (any(isa.reg_const(r) == reg for r in destinations) or
                any('!' in op or (op.startswith('[') and not op.endswith(']')) for op in i.operands))

    for end, back in enumerate(insns):
        if back.mnemonic != 'cbnz' or back.reloc_symbol or end < 3:
            continue
        begin = by_addr.get(isa.branch_target(back.operands[-1]))
        if begin is None or begin >= end - 2 or end + 1 == len(insns):
            continue
        header, sub, move = insns[begin], insns[end - 2], insns[end - 1]
        counter = back.operands[0]
        if (not re.fullmatch(r'w(?:19|2[0-8])', counter) or
                header.mnemonic != 'mov' or len(header.operands) != 2 or
                header.operands[0] != counter or not re.fullmatch(r'w\d+', header.operands[1])):
            continue
        seed = header.operands[1]
        if (isa.reg_const(seed) == isa.reg_const(counter) or sub.mnemonic != 'sub' or
                sub.operands != (seed, counter, '#0x1') or move.mnemonic != 'mov' or
                len(move.operands) != 2 or not all(re.fullmatch(r'x(?:19|2[0-8])', r) for r in move.operands)):
            continue
        body = {i.addr for i in insns[begin:end + 1]}
        if any(i.mnemonic == 'bl' and not i.reloc_symbol and
               isa.branch_target(i.operands[0]) in body for i in insns):
            continue
        def outside_entries(i):
            outside = predecessors.get(i.addr, set()) - body
            previous = insns[by_addr[i.addr] - 1]
            # Rendering marks every call return with a None predecessor.
            # A modeled helper returns to its immediate successor; that
            # edge already belongs to this single-entry native loop.
            if (previous.addr + 4 == i.addr and previous.mnemonic == 'bl' and
                    previous.reloc_symbol and
                    (isa.is_helper_symbol(previous.reloc_symbol) or isa.is_kfunc_symbol(previous.reloc_symbol))):
                outside = outside - {None}
            return outside
        if (any(writes(i, isa.reg_const(counter)) for i in insns[begin + 1:end]) or
                any(outside_entries(i) for i in insns[begin + 1:end + 1]) or
                any(target <= i.addr and target in body
                    for i in insns[begin:end] for target in edges[i.addr]) or
                any(i.mnemonic in {'blr', 'ret'} or
                    i.mnemonic == 'bl' and (not i.reloc_symbol or
                        not (isa.is_helper_symbol(i.reloc_symbol) or isa.is_kfunc_symbol(i.reloc_symbol)))
                    for i in insns[begin:end])):
            continue
        # All external edges enter the header. The seed is a literal built
        # by MOV/MOVK on its straight-line predecessor path.
        if any(pc not in body and target in body and target != header.addr
               for pc, targets in edges.items() for target in targets):
            continue
        if {pc for pc, targets in edges.items() if pc not in body and header.addr in targets} != {insns[begin - 1].addr}:
            continue
        reachable, pending = set(), [header.addr]
        while pending:
            pc = pending.pop()
            if pc == sub.addr or pc not in body or pc in reachable:
                continue
            reachable.add(pc)
            pending.extend(edges[pc])
        if back.addr in reachable:
            continue
        literal, patches = None, []
        for i in reversed(insns[:begin]):
            if i.mnemonic in {'b', 'bl', 'blr', 'ret', 'cbz', 'cbnz', 'tbz', 'tbnz'} or i.mnemonic.startswith('b.'):
                break
            if writes(i, isa.reg_const(seed)):
                if i.mnemonic == 'movk' and i.operands[0] == seed:
                    shift = int(i.operands[2].split('#')[1], 0) if len(i.operands) == 3 else 0
                    patches.append((shift, isa.parse_imm(i.operands[1])))
                elif i.mnemonic == 'mov' and i.operands[0] == seed and i.operands[1].startswith('#'):
                    literal = isa.parse_imm(i.operands[1]) & 0xffffffff
                    for shift, value in reversed(patches):
                        literal = (literal & ~(0xffff << shift)) | (value << shift)
                    break
                else:
                    break
            if i.addr in incoming:
                break
        if literal is None or not 0 <= literal < (1 << 23):
            continue
        original = list(range(begin, end + 1))
        positions = [n for n in range(len(plan) - len(original) + 1)
                     if plan[n:n + len(original)] == original]
        if len(positions) != 1:
            continue
        exit_label = isa.label(insns[end + 1].addr)
        replacement = ['#if defined(__bpf__) || defined(__BPF__)',
                       '{ int __a64_countdown_iter;',
                       f'bpf_for(__a64_countdown_iter, 0, {literal + 1}) {{',
                       ('header', begin,
                        f'ARM64_SIM_L_WRITE_REG_WIDTH({isa.reg_const(seed)}, '
                        f'{literal}U - (__u32)__a64_countdown_iter, ARM64_WIDTH_32);')]
        replacement.extend(range(begin + 1, end))
        replacement.append(('branch', end,
                            f'if (!ARM64_SIM_L_READ_REG({isa.reg_const(counter)})) goto {exit_label};'))
        replacement.extend(['}', f'goto {exit_label};', '}', '#else', *original, '#endif'])
        pos = positions[0]
        plan[pos:pos + len(original)] = replacement
    return plan


def _arm64_multi_latch_counted_loops(plan, insns, *, isa, incoming, predecessors):
    """Retain native exits while deriving a callee-saved induction at each header."""
    by_addr = {i.addr: n for n, i in enumerate(insns)}
    edges = {i.addr: set() for i in insns}
    for n, i in enumerate(insns):
        if i.mnemonic not in {'b', 'br', 'ret'} and n + 1 < len(insns):
            edges[i.addr].add(insns[n + 1].addr)
        if not i.reloc_symbol and (i.mnemonic == 'b' or i.mnemonic.startswith('b.') or
                i.mnemonic in {'cbz', 'cbnz', 'tbz', 'tbnz'}):
            edges[i.addr].add(isa.branch_target(i.operands[-1]))
    live, todo = set(), [insns[0].addr] if insns else []
    while todo:
        pc = todo.pop()
        if pc in live or pc not in edges:
            continue
        live.add(pc)
        todo.extend(edges[pc])
        i = insns[by_addr[pc]]
        if i.mnemonic == 'bl' and not i.reloc_symbol:
            todo.append(isa.branch_target(i.operands[0]))
    reverse = {pc: set() for pc in by_addr}
    for pc, targets in edges.items():
        for target in targets & by_addr.keys() if pc in live else ():
            reverse[target].add(pc)
    for header in insns:
        if len(reverse[header.addr]) < 3:
            continue
        reachable, todo = set(), [header.addr]
        while todo:
            pc = todo.pop()
            if pc in reachable or pc not in edges:
                continue
            reachable.add(pc)
            todo.extend(edges[pc])
        nodes, todo = {header.addr}, list(reverse[header.addr] & reachable)
        while todo:
            pc = todo.pop()
            if pc in nodes:
                continue
            nodes.add(pc)
            todo.extend(reverse[pc] & reachable)
        latches = reverse[header.addr] & nodes
        entries = {(pc, pred) for pc in nodes for pred in reverse[pc] - nodes}
        if len(latches) < 2 or len(entries) != 1:
            continue
        target, entry_pc = next(iter(entries))
        entry = insns[by_addr[entry_pc]]
        if (target != header.addr or entry.mnemonic != 'b' or entry.reloc_symbol or
                entry_pc >= min(nodes) or entry_pc in incoming or
                any((predecessors.get(pc, set()) & live) - nodes - {entry_pc} for pc in nodes)):
            continue
        tests = []
        for pc in sorted(latches):
            n = by_addr[pc]
            branch, compare = insns[n], insns[n - 1]
            if (compare.addr + 4 != pc or compare.mnemonic != 'cmp' or
                    len(compare.operands) != 2 or not compare.operands[0].startswith('w') or
                    not compare.operands[1].startswith('#') or pc in incoming):
                break
            destination = isa.branch_target(branch.operands[-1])
            if not ((branch.mnemonic == 'b.ne' and destination == header.addr and
                     pc + 4 not in nodes) or
                    (branch.mnemonic == 'b.eq' and pc + 4 == header.addr and destination not in nodes)):
                break
            tests.append((compare, branch))
        if len(tests) != len(latches):
            continue
        counter, immediate = tests[0][0].operands
        bound = isa.parse_imm(immediate)
        # Helpers preserve X19..X29. Internal/indirect calls have no local proof.
        if (not 19 <= int(counter[1:]) <= 29 or not 0 < bound < (1 << 23) or
                any(test.operands != (counter, immediate) for test, _ in tests)):
            continue
        reg = isa.reg_const(counter)
        def writes(i):
            destinations = i.operands[:2 if i.mnemonic == 'ldp' else 1] if i.mnemonic in isa.GPR_WRITE_OPS else ()
            if any(isa.reg_const(r) == reg for r in destinations):
                return True
            for n, operand in enumerate(i.operands):
                if operand.startswith('['):
                    memory = isa.parse_mem(i.operands, n)
                    if memory.flags and memory.base == reg:
                        return True
            return False
        initialized = False
        for earlier in reversed(insns[:by_addr[entry_pc]]):
            if earlier.mnemonic == 'mov' and earlier.operands == (counter, 'wzr'):
                initialized = True
                break
            if earlier.addr in incoming or writes(earlier) or earlier.mnemonic in {'b', 'bl', 'blr', 'br', 'ret'}:
                break
        if not initialized:
            continue
        steps = {pc for pc in nodes if writes(insns[by_addr[pc]])}
        if (not steps or any(insns[by_addr[pc]].mnemonic != 'add' or
                insns[by_addr[pc]].operands != (counter, counter, '#0x1') for pc in steps) or
                any((i.mnemonic in {'br', 'blr', 'ret'} or
                     i.mnemonic == 'bl' and not (isa.is_helper_symbol(i.reloc_symbol) or
                         i.reloc_symbol in {'memcpy', 'memmove', 'memset'}))
                    for pc in nodes for i in [insns[by_addr[pc]]])):
            continue
        # Every returning path increments exactly once. Saturating at two
        # rejects bypasses and increment cycles without expanding inner loops.
        counts = {pc: set() for pc in nodes}
        counts[header.addr].add(0)
        todo = [header.addr]
        while todo:
            pc = todo.pop()
            after = {min(2, count + (pc in steps)) for count in counts[pc]}
            for target in edges[pc] & nodes - {header.addr}:
                added = after - counts[target]
                if added:
                    counts[target] |= added
                    todo.append(target)
        if any({min(2, count + (pc in steps)) for count in counts[pc]} != {1} for pc in latches):
            continue
        begin, end = by_addr[entry_pc], max(by_addr[pc] for pc in nodes)
        region = {i.addr for i in insns[begin:end + 1]}
        if any(reverse[pc] - region for pc in region - {entry_pc}):
            continue
        if end + 1 == len(insns) or plan.count(begin) != 1 or plan.count(end + 1) != 1:
            continue
        start, stop = plan.index(begin), plan.index(end + 1)
        segment = plan[start:stop]
        indexes = [item[1] if isinstance(item, tuple) else item for item in segment if not isinstance(item, str)]
        if not indexes or any(not begin <= index <= end for index in indexes):
            continue
        tag = f'{header.addr:x}'
        advance = f'__a64_counted_next_{tag}'
        changes = {}
        for compare, branch in tests:
            enc = isa.encode(compare, {}, {})
            changes[by_addr[compare.addr]] = ('branch', by_addr[compare.addr],
                f'ARM64_SIM_RUN_KNOWN_OP3({enc.op}, {enc.dst}, {enc.src}, {enc.src2}, {enc.src3}, {enc.width}, {enc.aux}, {enc.imm});')
            if branch.mnemonic == 'b.ne':
                code = f'if (ARM64_SIM_L_EVAL_COND(ARM64_COND_NE)) goto {advance};'
            else:
                code = f'if (ARM64_SIM_L_EVAL_COND(ARM64_COND_EQ)) goto {isa.label(isa.branch_target(branch.operands[0]))}; goto {advance};'
            changes[by_addr[branch.addr]] = ('branch', by_addr[branch.addr], code)
        changes[by_addr[header.addr]] = ('header', by_addr[header.addr],
            f'ARM64_SIM_L_WRITE_REG_WIDTH({reg}, (__u32)__a64_counted_iter_{tag}, ARM64_WIDTH_32);')
        rewritten = [changes.get(item, item) if isinstance(item, int) else item for item in segment]
        if not any(branch.mnemonic == 'b.eq' for _, branch in tests):
            continue
        exit_pc = next(isa.branch_target(branch.operands[0]) for _, branch in tests if branch.mnemonic == 'b.eq')
        # Keep native asm-goto edges inside the iterator cleanup scope.
        # Exit trampolines then take ordinary C edges through that cleanup.
        exits = sorted({target for pc in region for target in edges[pc] - region} |
                       {insns[end + 1].addr})
        aliases = {pc: f'__a64_counted_exit_{tag}_{pc:x}' for pc in exits}
        replacement = ['#if defined(__bpf__) || defined(__BPF__)',
                       *(f'#define {isa.label(pc)} {name}' for pc, name in aliases.items()),
                       f'{{ int __a64_counted_iter_{tag};',
                       f'bpf_for(__a64_counted_iter_{tag}, 0, {bound}) {{', *rewritten,
                       f'goto {aliases[insns[end + 1].addr]};',
                       *(f'#undef {isa.label(pc)}' for pc in exits),
                       *(f'{name}: goto {isa.label(pc)};' for pc, name in aliases.items()),
                       f'{advance}: ;', '}', f'goto {isa.label(exit_pc)};', '}', '#else',
                       *range(begin, end + 1), '#endif']
        plan[start:stop] = replacement
    return plan




def _arm64_guarded_counted_loops(plan, insns, *, isa, incoming, predecessors):
    """Wrap a zero-based straight-line counted loop whose upper bound is a pre-latch cmp+b.hi/b.hs guard."""
    by_addr = {i.addr: n for n, i in enumerate(insns)}
    edges = {i.addr: set() for i in insns}
    for n, i in enumerate(insns):
        if i.mnemonic not in {'b', 'br', 'ret'} and n + 1 < len(insns):
            edges[i.addr].add(insns[n + 1].addr)
        if not i.reloc_symbol and (i.mnemonic == 'b' or i.mnemonic.startswith('b.') or
                i.mnemonic in {'cbz', 'cbnz', 'tbz', 'tbnz'}):
            edges[i.addr].add(isa.branch_target(i.operands[-1]))
    reverse = {pc: set() for pc in by_addr}
    for pc, targets in edges.items():
        for target in targets & by_addr.keys():
            reverse[target].add(pc)

    def writes(i, reg):
        if i.mnemonic in {'bl', 'blr'}:
            return True
        destinations = i.operands[:2 if i.mnemonic == 'ldp' else 1] if i.mnemonic in isa.GPR_WRITE_OPS else ()
        if any(isa.reg_const(r) == reg for r in destinations):
            return True
        return any('!' in op or (op.startswith('[') and not op.endswith(']')) for op in i.operands)

    for n, latch in enumerate(insns):
        if latch.reloc_symbol or not latch.mnemonic.startswith('b.'):
            continue
        header_pc = isa.branch_target(latch.operands[0])
        if header_pc not in by_addr or header_pc >= latch.addr:
            continue
        begin, end = by_addr[header_pc], n
        if end + 1 >= len(insns):
            continue
        body = insns[begin:end + 1]
        nodes = {i.addr for i in body}
        # Require single-entry contiguous loop body with no internal branches (only exits and the single back-edge)
        if any(i.mnemonic in {'bl', 'blr', 'ret', 'br'} for i in body):
            continue
        if any(reverse[i.addr] - nodes for i in body[1:]):
            continue
        entry_preds = reverse[header_pc] - nodes
        if len(entry_preds) != 1 or len(reverse[header_pc] & nodes) != 1:
            continue
        pred_pc = next(iter(entry_preds))
        pred_idx = by_addr[pred_pc]
        # Ensure no internal jumps to other body instructions (only exits or latch->header)
        internal_bad = False
        for i in body[:-1]:
            if not i.reloc_symbol and (i.mnemonic == 'b' or i.mnemonic.startswith('b.') or i.mnemonic in {'cbz', 'cbnz', 'tbz', 'tbnz'}):
                if isa.branch_target(i.operands[-1]) in nodes:
                    internal_bad = True
                    break
        if internal_bad:
            continue
        # Find dominating pre-step guard `cmp xK, #N; b.hi/b.hs/b.cs/b.eq <exit>`
        # where xK is written once inside body via `add xK, xK, #0x1` and initialized to 0 in entry block.
        counter = reg = bound = None
        for k in range(begin, end):
            c_i, b_i = insns[k], insns[k + 1]
            if not (c_i.mnemonic == 'cmp' and len(c_i.operands) == 2 and
                    c_i.operands[0].startswith('x') and c_i.operands[1].startswith('#') and
                    b_i.addr == c_i.addr + 4 and not b_i.reloc_symbol and
                    b_i.mnemonic in {'b.hi', 'b.hs', 'b.cs', 'b.eq'} and
                    isa.branch_target(b_i.operands[0]) not in nodes):
                continue
            cand = c_i.operands[0]
            cand_reg = isa.reg_const(cand)
            ctr_writes = [i for i in body if writes(i, cand_reg)]
            if len(ctr_writes) != 1:
                continue
            step = ctr_writes[0]
            step_pos = by_addr[step.addr]
            if (step_pos <= k + 1 or step.mnemonic != 'add' or len(step.operands) != 3 or
                    step.operands[:2] != (cand, cand)):
                continue
            try:
                if isa.parse_imm(step.operands[2]) != 1:
                    continue
            except Exception:
                continue
            # Walk backwards in entry block to verify counter is initialized to 0 before header.
            init_ok = False
            scan = pred_idx
            while scan >= 0:
                ins_s = insns[scan]
                if ins_s.mnemonic in {'b', 'bl', 'blr', 'ret', 'br'} or ins_s.mnemonic.startswith('b.') or ins_s.mnemonic in {'cbz', 'cbnz', 'tbz', 'tbnz'}:
                    break
                if writes(ins_s, cand_reg):
                    init_ok = (ins_s.mnemonic == 'mov' and len(ins_s.operands) == 2 and
                               ins_s.operands in {(cand, 'xzr'), ('w' + cand[1:], 'wzr')})
                    break
                if scan == 0 or reverse[ins_s.addr] != {insns[scan - 1].addr}:
                    break
                scan -= 1
            if not init_ok:
                continue
            limit = isa.parse_imm(c_i.operands[1])
            if 0 < limit < (1 << 20):
                counter, reg = cand, cand_reg
                bound = limit + (2 if b_i.mnemonic == 'b.hi' else 1)
                break
        if bound is None:
            continue
        if plan.count(begin) != 1 or plan.count(end) != 1:
            continue
        start, stop = plan.index(begin), plan.index(end) + 1
        if plan[start:stop] != list(range(begin, end + 1)):
            continue
        tag = f'{header_pc:x}'
        advance = f'__a64_gloop_next_{tag}'
        cond = 'ARM64_COND_' + latch.mnemonic[2:].upper()
        exits = sorted({t for pc in nodes for t in edges[pc] - nodes} | {insns[end + 1].addr})
        aliases = {pc: f'__a64_gloop_exit_{tag}_{pc:x}' for pc in exits}
        compare = insns[end - 1] if end - 1 > begin else None
        if compare is not None and compare.mnemonic in {'cmp', 'cmn', 'tst', 'subs', 'adds', 'ands'}:
            enc_cmp = isa.encode(compare, {}, {})
            middle = [
                *range(begin + 1, end - 1),
                ('branch', end - 1,
                 f'ARM64_SIM_RUN_KNOWN_OP3({enc_cmp.op}, {enc_cmp.dst}, {enc_cmp.src}, {enc_cmp.src2}, {enc_cmp.src3}, {enc_cmp.width}, {enc_cmp.aux}, {enc_cmp.imm});'),
            ]
        else:
            middle = list(range(begin + 1, end))
        rewritten = [
            ('header', begin, f'ARM64_SIM_L_WRITE_REG_WIDTH({reg}, (__u64)(__u32)__a64_gloop_iter_{tag}, ARM64_WIDTH_64);'),
            *middle,
            ('branch', end, f'if (ARM64_SIM_L_EVAL_COND({cond})) goto {advance};'),
        ]
        replacement = [
            '#if defined(__bpf__) || defined(__BPF__)',
            *(f'#pragma push_macro("{isa.label(pc)}")' for pc in exits),
            *(f'#define {isa.label(pc)} {name}' for pc, name in aliases.items()),
            f'{{ int __a64_gloop_iter_{tag};',
            f'bpf_for(__a64_gloop_iter_{tag}, 0, {bound}) {{',
            *rewritten,
            f'goto {aliases[insns[end + 1].addr]};',
            *(f'#undef {isa.label(pc)}' for pc in exits),
            *(f'#pragma pop_macro("{isa.label(pc)}")' for pc in exits),
            *(f'{name}: goto {isa.label(pc)};' for pc, name in aliases.items()),
            f'{advance}: ;',
            '}',
            f'goto {isa.label(insns[end + 1].addr)};',
            '}',
            '#else',
            *range(begin, end + 1),
            '#endif',
        ]
        plan[start:stop] = replacement
    return plan


def _arm64_rotated_u32_counted_loops(plan, insns, *, isa, incoming, predecessors):
    """Wrap a rotated u32-bounded search loop (xC=0..bound, ptr=base+xC, rem=bound-xC) in 2-level bpf_for(65536*65536)."""
    by_addr = {i.addr: n for n, i in enumerate(insns)}
    edges = {i.addr: set() for i in insns}
    for n, i in enumerate(insns):
        if i.mnemonic not in {'b', 'br', 'ret'} and n + 1 < len(insns):
            edges[i.addr].add(insns[n + 1].addr)
        if not i.reloc_symbol and (i.mnemonic == 'b' or i.mnemonic.startswith('b.') or
                i.mnemonic in {'cbz', 'cbnz', 'tbz', 'tbnz'}):
            edges[i.addr].add(isa.branch_target(i.operands[-1]))
    reverse = {pc: set() for pc in by_addr}
    for pc, targets in edges.items():
        for target in targets & by_addr.keys():
            reverse[target].add(pc)

    def writes(i, reg):
        if i.mnemonic in {'bl', 'blr'}:
            return True
        destinations = i.operands[:2 if i.mnemonic == 'ldp' else 1] if i.mnemonic in isa.GPR_WRITE_OPS else ()
        if any(isa.reg_const(r) == reg for r in destinations):
            return True
        return any('!' in op or (op.startswith('[') and not op.endswith(']')) for op in i.operands)

    # Match rotated preheader + latch pattern:
    #   mov xC, xzr ; mov xP, xBase ; mov xR, xBound ; b body_entry
    #   [optional nops]
    #   latch: add xC, xC, #1 ; sub xR, xR, #1 ; add xP, xP, #1 ; cmp xC, xBound ; b.eq exit_pc
    #   body_entry: ... b latch
    for n in range(len(insns) - 10):
        i0, i1, i2, i3 = insns[n:n + 4]
        if ([i.mnemonic for i in (i0, i1, i2, i3)] != ['mov', 'mov', 'mov', 'b'] or i3.reloc_symbol):
            continue
        if (i0.operands[1] != 'xzr' or not i0.operands[0].startswith('x') or
                not i1.operands[0].startswith('x') or not i1.operands[1].startswith('x') or
                not i2.operands[0].startswith('x') or not i2.operands[1].startswith('x')):
            continue
        ctr_op, ptr_op, base_op, rem_op, bnd_op = i0.operands[0], i1.operands[0], i1.operands[1], i2.operands[0], i2.operands[1]
        ctr_reg, ptr_reg, base_reg, rem_reg, bnd_reg = map(isa.reg_const, (ctr_op, ptr_op, base_op, rem_op, bnd_op))
        if len({ctr_reg, ptr_reg, base_reg, rem_reg, bnd_reg}) != 5:
            continue
        body_pc = isa.branch_target(i3.operands[0])
        if body_pc not in by_addr:
            continue
        # Skip optional nops between i3 and latch
        lidx = n + 4
        while lidx < len(insns) and insns[lidx].mnemonic == 'nop':
            lidx += 1
        if lidx + 5 >= len(insns):
            continue
        l0, l1, l2, l3, l4 = insns[lidx:lidx + 5]
        if ([i.mnemonic for i in (l0, l1, l2, l3, l4)] != ['add', 'sub', 'add', 'cmp', 'b.eq'] or l4.reloc_symbol):
            continue
        if (l0.operands != (ctr_op, ctr_op, '#0x1') or
                l1.operands != (rem_op, rem_op, '#0x1') or
                l2.operands != (ptr_op, ptr_op, '#0x1') or
                l3.operands != (ctr_op, bnd_op) or
                insns[lidx + 5].addr != body_pc):
            continue
        latch_pc = l0.addr
        exit_pc = isa.branch_target(l4.operands[0])
        # Find the loop's closing unconditional `b latch_pc`
        end_idx = None
        for k in range(lidx + 5, len(insns)):
            ik = insns[k]
            if ik.mnemonic == 'b' and not ik.reloc_symbol and isa.branch_target(ik.operands[0]) == latch_pc:
                end_idx = k
                break
        if end_idx is None or end_idx + 1 >= len(insns):
            continue
        region_insns = insns[n:end_idx + 1]
        region_pcs = {i.addr for i in region_insns}
        body_insns = insns[lidx + 5:end_idx + 1]
        if exit_pc in region_pcs:
            continue
        # Check no external entries into region except n, no calls, and body never writes ctr/ptr/rem/base/bnd
        if any(reverse[i.addr] - region_pcs for i in region_insns[1:]):
            continue
        if any(i.mnemonic in {'bl', 'blr', 'ret', 'br'} for i in body_insns):
            continue
        if any(writes(i, r) for i in body_insns for r in (ctr_reg, ptr_reg, rem_reg, base_reg, bnd_reg)):
            continue
        # Verify xBound was zero-extended from 32-bit (`mov wBound, wSrc`) and guarded nonzero (`cbz wSrc, ...`).
        # Callee-saved registers (x19..x28) are preserved across direct `bl` helper/subroutine calls.
        u32_nonzero = False
        w_bnd = 'w' + bnd_op[1:]
        bnd_num = int(bnd_op[1:])
        callee_saved = 19 <= bnd_num <= 28
        src_w = None
        for earlier in reversed(insns[:n]):
            if earlier.mnemonic == 'mov' and len(earlier.operands) == 2 and earlier.operands[0] == w_bnd and earlier.operands[1].startswith('w'):
                src_w = earlier.operands[1]
                break
            if earlier.mnemonic == 'bl' and callee_saved:
                continue
            if writes(earlier, bnd_reg):
                break
        if src_w is not None:
            for earlier in reversed(insns[:n]):
                if (earlier.mnemonic == 'cbz' and earlier.operands[0] == src_w and
                        not earlier.reloc_symbol and isa.branch_target(earlier.operands[1]) not in region_pcs):
                    u32_nonzero = True
                    break
        if not u32_nonzero:
            continue
        # Locate [n .. end_idx] inside plan (which may already contain the inner bpf_for!)
        def plan_index_of(target_idx):
            hits = [pi for pi, item in enumerate(plan)
                    if (isinstance(item, int) and item == target_idx) or
                       (isinstance(item, tuple) and item[1] == target_idx)]
            return hits[0] if len(hits) == 1 else None
        p_pre = plan_index_of(n)
        p_latch = plan_index_of(lidx)
        p_body = plan_index_of(lidx + 5)
        p_end = plan_index_of(end_idx)
        if None in (p_pre, p_latch, p_body, p_end) or not (p_pre < p_latch < p_body <= p_end):
            continue
        # Verify latch instructions are untouched ints in plan
        if plan[p_latch:p_latch + 5] != list(range(lidx, lidx + 5)):
            continue
        body_segment = list(plan[p_body:p_end + 1])
        tag = f'{body_pc:x}'
        exits = sorted({t for pc in region_pcs for t in edges[pc] - region_pcs} | {exit_pc, insns[end_idx + 1].addr})
        aliases = {pc: f'__a64_mid_exit_{tag}_{pc:x}' for pc in exits}
        enc_cmp = isa.encode(l3, {}, {})
        latch_segment = [
            lidx, lidx + 1, lidx + 2,
            ('branch', lidx + 3,
             f'ARM64_SIM_RUN_KNOWN_OP3({enc_cmp.op}, {enc_cmp.dst}, {enc_cmp.src}, {enc_cmp.src2}, {enc_cmp.src3}, {enc_cmp.width}, {enc_cmp.aux}, {enc_cmp.imm});'),
            ('branch', lidx + 4,
             f'if (ARM64_SIM_L_EVAL_COND(ARM64_COND_EQ)) goto {aliases[exit_pc]};'),
        ]
        replacement = [
            '#if defined(__bpf__) || defined(__BPF__)',
            *(f'#pragma push_macro("{isa.label(pc)}")' for pc in exits),
            *(f'#define {isa.label(pc)} {name}' for pc, name in aliases.items()),
            f'{{ void *__a64_mid_base_{tag}; __u8 __a64_mid_tag_{tag}; __u64 __a64_mid_bnd_{tag};',
            f'ARM64_SIM_L_READ_REG_PTR_INTO(__a64_mid_base_{tag}, {base_reg});',
            f'ARM64_SIM_L_REG_TAG_INTO(__a64_mid_tag_{tag}, {base_reg});',
            f'ARM64_SIM_L_READ_REG_INTO(__a64_mid_bnd_{tag}, {bnd_reg});',
            f'int __a64_mid_hi_{tag};',
            f'bpf_for(__a64_mid_hi_{tag}, 0, 65536) {{',
            f'int __a64_mid_lo_{tag};',
            f'bpf_for(__a64_mid_lo_{tag}, 0, 65536) {{',
            f'__u64 __a64_mid_idx_{tag} = ((__u64)(__u32)__a64_mid_hi_{tag} << 16) | (__u64)(__u32)__a64_mid_lo_{tag};',
            f'ARM64_SIM_L_WRITE_REG_WIDTH({ctr_reg}, __a64_mid_idx_{tag}, ARM64_WIDTH_64);',
            f'ARM64_SIM_L_WRITE_REG_WIDTH({rem_reg}, __a64_mid_bnd_{tag} - __a64_mid_idx_{tag}, ARM64_WIDTH_64);',
            f'ARM64_SIM_L_WRITE_REG_PTR_TAG({ptr_reg}, (void *)((__u8 *)__a64_mid_base_{tag} + __a64_mid_idx_{tag}), __a64_mid_tag_{tag});',
            *body_segment,
            *latch_segment,
            f'goto __a64_mid_next_{tag};',
            *(f'#undef {isa.label(pc)}' for pc in exits),
            *(f'#pragma pop_macro("{isa.label(pc)}")' for pc in exits),
            *(f'{name}: goto {isa.label(pc)};' for pc, name in aliases.items()),
            f'__a64_mid_next_{tag}: ;',
            '}',
            '}',
            f'goto {isa.label(exit_pc)};',
            '}',
            '#else',
            *range(n, end_idx + 1),
            '#endif',
        ]
        plan[p_pre:p_end + 1] = replacement
    return plan


def arm64_counted_region_plan(insns, *, isa, incoming, predecessors,
                              _skip_reverse=False, _skip_byte=False):
    plan = _arm64_counted_region_plan(
        insns, isa=isa, incoming=incoming, predecessors=predecessors,
        _skip_reverse=_skip_reverse, _skip_byte=_skip_byte)
    plan = _arm64_indexed_qword_loops(plan, insns, isa=isa, incoming=incoming,
                                    predecessors=predecessors)
    plan = _arm64_literal_countdowns(plan, insns, isa=isa, incoming=incoming,
                                    predecessors=predecessors)
    plan = _arm64_multi_latch_counted_loops(plan, insns, isa=isa, incoming=incoming,
                                           predecessors=predecessors)
    plan = _arm64_guarded_counted_loops(plan, insns, isa=isa, incoming=incoming,
                                        predecessors=predecessors)
    plan = _arm64_rotated_u32_counted_loops(plan, insns, isa=isa, incoming=incoming,
                                            predecessors=predecessors)
    entries = arm64_copy_tail_entries(insns, isa=isa, incoming=incoming,
                                     predecessors=predecessors)
    return [entries.get(item, item) if isinstance(item, int) else item for item in plan]

_ARM64_HELPER_ARITY = {
    'bpf_map_lookup_elem': 2, 'bpf_map_delete_elem': 2, 'bpf_map_update_elem': 4,
    'bpf_tail_call': 3, 'bpf_probe_read': 3, 'bpf_probe_read_user': 3,
    'bpf_probe_read_kernel': 3, 'bpf_probe_read_str': 3,
    'bpf_probe_read_user_str': 3, 'bpf_probe_read_kernel_str': 3,
    'memset': 3, 'memcpy': 3, 'memmove': 3,
    'bpf_get_current_pid_tgid': 0, 'bpf_get_current_uid_gid': 0,
    'bpf_get_smp_processor_id': 0, 'bpf_ktime_get_ns': 0,
    'bpf_ktime_get_boot_ns': 0, 'bpf_get_current_task': 0,
    'bpf_get_current_task_btf': 0, 'bpf_get_prandom_u32': 0,
    'bpf_get_current_comm': 2, 'bpf_ringbuf_output': 4, 'bpf_perf_event_output': 5,
}
_ARM64_FLAG_USE_OPS = {
    'csel', 'cset', 'csetm', 'csinc', 'csinv', 'csneg',
    'cinc', 'cinv', 'cneg', 'ccmp', 'ccmn',
    'adc', 'adcs', 'sbc', 'sbcs', 'ngc', 'ngcs',
}
_ARM64_FLAG_DEF_OPS = {
    'cmp', 'cmn', 'tst', 'adds', 'subs', 'ands', 'bics',
    'adcs', 'sbcs', 'ngcs', 'ccmp', 'ccmn',
}
_ARM64_REG_NUM_RE = re.compile(r'\b[xw](\d{1,2})\b')


def arm64_dead_state_at_joins(insns, *, isa, returns_by_addr=None, targets_by_addr=None, linked_exit=False):
    """Return {pc: (dead_gprs_tuple, clear_flags_bool)} at high-fan-in joins and loop headers.

    Uses conservative backward GPR and NZCV dataflow over the native AArch64 CFG so
    canonicalizing provably dead state is semantically equivalent to native execution
    while enabling BPF verifier state pruning across converging branches and loops.
    """
    if not insns:
        return {}
    all_regs = set(range(31))
    by_addr = {i.addr: idx for idx, i in enumerate(insns)}
    returns_by_addr = returns_by_addr or {}
    targets_by_addr = targets_by_addr or {}
    fallback_ret_targets = {
        insns[idx + 1].addr for idx, i in enumerate(insns)
        if i.mnemonic == 'bl' and not i.reloc_symbol and idx + 1 < len(insns)
    }

    def reg_nums(text):
        return {int(m) for m in _ARM64_REG_NUM_RE.findall(text) if int(m) <= 30}

    succs = {i.addr: set() for i in insns}
    preds = {i.addr: set() for i in insns}
    uses, defs = {}, {}
    f_use, f_def = {}, {}
    written_regs = set()

    for idx, i in enumerate(insns):
        m, ops = i.mnemonic, i.operands
        nxt = insns[idx + 1].addr if idx + 1 < len(insns) else None
        u, d = set(), set()
        fu, fd = False, False

        if m == 'bl' and i.reloc_symbol:
            arity = _ARM64_HELPER_ARITY.get(i.reloc_symbol, 8)
            u = set(range(arity))
            d = {0}
            fd = True
            if nxt is not None:
                succs[i.addr].add(nxt)
        elif m == 'bl':
            d = {30}
            t = isa.branch_target(ops[0])
            if t in by_addr:
                succs[i.addr].add(t)
            else:
                u, fu = all_regs, True
        elif m == 'blr':
            u, fu = all_regs, True
            for k, v in targets_by_addr.get(i.addr, ()):
                if k == 'code' and v in by_addr:
                    succs[i.addr].add(v)
            if nxt is not None:
                succs[i.addr].add(nxt)
        elif m == 'br':
            u, fu = all_regs, True
            for k, v in targets_by_addr.get(i.addr, ()):
                if k == 'code' and v in by_addr:
                    succs[i.addr].add(v)
        elif m == 'ret':
            u = {0, 30}
            rt = returns_by_addr.get(i.addr)
            if rt is None:
                succs[i.addr] |= fallback_ret_targets
            else:
                for t in rt:
                    if t in by_addr:
                        succs[i.addr].add(t)
        elif m == 'b' and not i.reloc_symbol:
            t = isa.branch_target(ops[0])
            if t in by_addr:
                succs[i.addr].add(t)
            else:
                u, fu = all_regs, True
        elif m.startswith('b.') and not i.reloc_symbol:
            fu = True
            t = isa.branch_target(ops[0])
            if t in by_addr:
                succs[i.addr].add(t)
            if nxt is not None:
                succs[i.addr].add(nxt)
        elif m in {'cbz', 'cbnz', 'tbz', 'tbnz'} and not i.reloc_symbol:
            u = reg_nums(ops[0])
            t = isa.branch_target(ops[-1])
            if t in by_addr:
                succs[i.addr].add(t)
            if nxt is not None:
                succs[i.addr].add(nxt)
        else:
            if nxt is not None:
                succs[i.addr].add(nxt)
            fu = m in _ARM64_FLAG_USE_OPS
            fd = m in _ARM64_FLAG_DEF_OPS
            if m in {'str', 'strb', 'strh', 'stur', 'sturb', 'sturh', 'stp', 'cmp', 'cmn', 'tst', 'ccmp', 'ccmn'}:
                for op in ops:
                    u |= reg_nums(op)
            elif m == 'ldp' and len(ops) >= 3:
                for op in ops[2:]:
                    u |= reg_nums(op)
                d = reg_nums(ops[0]) | reg_nums(ops[1])
            elif m in {'movk', 'bfi', 'bfxil'}:
                for op in ops:
                    u |= reg_nums(op)
            elif m in isa.GPR_WRITE_OPS and ops and not any('!' in op for op in ops):
                for op in ops[1:]:
                    u |= reg_nums(op)
                d = reg_nums(ops[0])
            else:
                for op in ops:
                    u |= reg_nums(op)

        uses[i.addr], defs[i.addr] = u, d
        f_use[i.addr], f_def[i.addr] = fu, fd
        written_regs |= d
        for s in succs[i.addr]:
            if s in preds:
                preds[s].add(i.addr)

    live_in = {i.addr: set() for i in insns}
    flag_live_in = {i.addr: False for i in insns}
    last_pc = insns[-1].addr
    exit_seed = {0, 7} if linked_exit else {0}

    changed = True
    while changed:
        changed = False
        for i in reversed(insns):
            pc = i.addr
            lo = set(exit_seed) if (pc == last_pc and not succs[pc]) else set()
            flo = False
            for s in succs[pc]:
                lo |= live_in[s]
                flo = flo or flag_live_in[s]
            li = uses[pc] | (lo - defs[pc])
            fli = f_use[pc] or (flo and not f_def[pc])
            if li != live_in[pc] or fli != flag_live_in[pc]:
                live_in[pc] = li
                flag_live_in[pc] = fli
                changed = True

    result = {}
    for i in insns:
        pc = i.addr
        ps = preds[pc]
        is_join = len(ps) >= 3 or (len(ps) >= 2 and any(p >= pc for p in ps))
        if not is_join:
            continue
        dead = tuple(sorted((written_regs - live_in[pc]) - defs[pc]))
        clear_flags = not flag_live_in[pc]
        if dead or clear_flags:
            result[pc] = (dead, clear_flags)
    return result
