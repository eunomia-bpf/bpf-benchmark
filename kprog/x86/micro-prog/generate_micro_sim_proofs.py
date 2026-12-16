#!/usr/bin/env python3
"""Generate hardcoded x86-simulator verifier artifacts from micro Native ASM blocks."""

from __future__ import annotations

import argparse
import json
from collections import deque
import re
import subprocess
import sys
from dataclasses import replace
from dataclasses import dataclass
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from helper_abi import KERNEL_DATA_SYMBOLS, KERNEL_FUNCTION_HELPERS, helper_idents, is_helper_symbol

from x86_abi import check_definedness, EntryPointer, ReturnAddress, TAG_SCALAR as SOURCE_TAG_SCALAR
import kfunc_codegen
from verifier_shaping import X86CallReturnShaping
from verifier_shaping import annotated_fixed_count_ops, x86_countdown_branches, x86_bounded_fill_calls, x86_scalar_copy_loops, x86_stack_string_zero_tails, append_x86_scalar_copy, x86_component_remainders, append_x86_component_sub, x86_unsigned_caps, append_x86_unsigned_cap, x86_dead_copy_flags
from verifier_shaping import (memory_map_bindings, memory_map_declarations,
                              readonly_load_declarations, fault_recovered_load,
                              x86_address_provenance_declarations, append_x86_fixed_stack_load,
                              x86_dead_reload_upper_bits, scalar_recovered_load)
from x86_relative_tables import (NativeEffects, ReadonlyBytes, instruction_effects,
                                 readonly_relocations, lower_relative_tables)
from x86_map_tables import lower_map_tables

from generated_x86_alu_decode import ALU_AUX
from generated_x86_full_condition import CC_AUX
from generated_x86_opcode import X86_OPCODE, X86_OPCODE_NAME
from generated_x86_reg_lane_aux import c_reg_lane_aux
from generated_x86_specialization import (X86_SPECIALIZATION_AUX_CALL,
                                         X86_SPECIALIZATION_DIRECT_CALL)


calls = X86CallReturnShaping(sys.modules[__name__])

REPO_ROOT = Path(__file__).resolve().parents[3]
MICRO_PROGRAMS = REPO_ROOT / "micro" / "programs"
STAGE2_PROGRAMS = REPO_ROOT / "kprog" / "test"
OUT_DIR = Path(__file__).resolve().parent
CONFIG = REPO_ROOT / "micro" / "config" / "micro_pure_jit.yaml"
PROOF_OBJECT_DIR = OUT_DIR / "build" / "native-link"

PTR_WIDTH = {
    "BYTE": 8,
    "WORD": 16,
    "DWORD": 32,
    "QWORD": 64,
}

REGS: dict[str, tuple[str, int, int]] = {}
for base, names in {
    "RAX": ("rax", "eax", "ax", "al", "ah"),
    "RBX": ("rbx", "ebx", "bx", "bl", "bh"),
    "RCX": ("rcx", "ecx", "cx", "cl", "ch"),
    "RDX": ("rdx", "edx", "dx", "dl", "dh"),
    "RSP": ("rsp", "esp", "sp", "spl"),
    "RBP": ("rbp", "ebp", "bp", "bpl"),
    "RSI": ("rsi", "esi", "si", "sil"),
    "RDI": ("rdi", "edi", "di", "dil"),
    "R8": ("r8", "r8d", "r8w", "r8b"),
    "R9": ("r9", "r9d", "r9w", "r9b"),
    "R10": ("r10", "r10d", "r10w", "r10b"),
    "R11": ("r11", "r11d", "r11w", "r11b"),
    "R12": ("r12", "r12d", "r12w", "r12b"),
    "R13": ("r13", "r13d", "r13w", "r13b"),
    "R14": ("r14", "r14d", "r14w", "r14b"),
    "R15": ("r15", "r15d", "r15w", "r15b"),
}.items():
    for name in names:
        width = 64
        if name.endswith("d") or name in {"eax", "ebx", "ecx", "edx", "esp", "ebp", "esi", "edi"}:
            width = 32
        if name.endswith("w") or name in {"ax", "bx", "cx", "dx", "sp", "bp", "si", "di"}:
            width = 16
        if name.endswith("b") or name in {"al", "ah", "bl", "bh", "cl", "ch", "dl", "dh", "spl", "bpl", "sil", "dil"}:
            width = 8
        shift = 8 if name in {"ah", "bh", "ch", "dh"} else 0
        REGS[name] = (f"X86_{base}", width, shift)

WIDTH_CONST = {
    8: "X86_WIDTH_8",
    16: "X86_WIDTH_16",
    32: "X86_WIDTH_32",
    64: "X86_WIDTH_64",
}

@dataclass(frozen=True)
class Bench:
    name: str
    kind: str


@dataclass(frozen=True)
class NativeInsn:
    addr: int
    raw: str
    mnemonic: str
    operands: tuple[str, ...]
    reloc_symbol: str | None = None
    reloc_target: int | None = None
    sim_imm: int | None = None
    end_addr: int | None = None
    stack_width: int | None = None
    reloc_type: str | None = None
    symbol_offset: int = 0
    source_pointer: tuple[bool, str] | None = None
    kernel_function: dict | None = None
    effects: NativeEffects | None = None
    code_table: tuple[tuple[int, int], ...] | None = None
    map_table: tuple[tuple[int, tuple[bool, str] | int], ...] | None = None
    locked: bool = False


@dataclass(frozen=True)
class EncodedInsn:
    op: str
    dst: str
    src: str
    flags: str
    aux: str
    imm: str


def split_operands(text: str) -> tuple[str, ...]:
    parts: list[str] = []
    start = 0
    depth = 0
    for index, char in enumerate(text):
        if char == "[":
            depth += 1
        elif char == "]":
            depth -= 1
        elif char == "," and depth == 0:
            parts.append(text[start:index].strip())
            start = index + 1
    tail = text[start:].strip()
    if tail:
        parts.append(tail)
    return tuple(parts)


def parse_asm_text(text: str) -> list[NativeInsn]:
    insns: list[NativeInsn] = []
    pending_prefix: tuple[int, list[int]] | None = None
    for line in text.splitlines():
        reloc = re.search(r"([0-9a-fA-F]+):\s+(R_X86_64_[A-Z0-9_]+)\s+(\S+)", line)
        if reloc is not None and insns:
            target = re.fullmatch(r"(.*?)([+-]0x[0-9a-fA-F]+)?", reloc.group(3))
            symbol, addend = target.groups()
            if insns[-1].end_addr is None:
                raise ValueError("relocation lacks its native instruction extent")
            offset = int(addend, 16) if addend else 0
            offset += insns[-1].end_addr-int(reloc.group(1),16)
            if insns[-1].mnemonic == "call":
                symbol = KERNEL_FUNCTION_HELPERS.get(symbol, symbol)
            insns[-1] = replace(insns[-1], reloc_symbol=symbol,
                                reloc_type=reloc.group(2), symbol_offset=offset)
            continue
        if ":" not in line:
            continue
        prefix, rest = line.split(":", 1)
        addr_text = prefix.strip()
        if not re.fullmatch(r"[0-9a-fA-F]+", addr_text):
            continue
        fields = rest.split("\t")
        if len(fields) < 3:
            continue
        asm = fields[-1].split("#", 1)[0].strip()
        if not asm or asm.startswith("<"):
            continue
        addr = int(addr_text, 16)
        octets = [int(byte, 16) for byte in fields[1].split()]
        end_addr = addr + len(octets)
        # Objdump prints an inactive REX before a legacy prefix separately,
        # although the CPU consumes both prefixes as one instruction.
        if pending_prefix is not None:
            start, previous = pending_prefix
            if start + len(previous) != addr:
                raise ValueError(f"discontinuous x86 prefix at 0x{start:x}")
            addr, octets = start, previous + octets
            pending_prefix = None
        if re.fullmatch(r"rex(?:\.[WRXB]+)?", asm):
            pending_prefix = (addr, octets)
            continue
        asm = re.sub(r"^(?:(?:data16|rex(?:\.[WRXB]+)?)\s+)+", "", asm)
        raw = asm
        locked = asm.startswith("lock ")
        if locked:
            asm = asm.removeprefix("lock ").strip()
        match = re.match(r"(?P<mnemonic>[a-z][a-z0-9]*)\s*(?P<operands>.*)$", asm)
        if match is None:
            # Every instruction of P is translated; a line this parser cannot read (objdump "(bad)" and the like)
            # ends this generation, so the program runs direct native and every B keeps all instructions of P.
            raise ValueError(f"x86 instruction the generator cannot translate at 0x{addr:x}: {asm}")
        mnemonic = match.group("mnemonic")
        stack_width = 16 if mnemonic in {"pushw", "popw"} else None
        if stack_width: mnemonic = mnemonic[:-1]
        if mnemonic in {"push", "pop"}:
            operand16, rex = False, 0
            for byte in octets:
                if byte in {0x66, 0x67, 0xf0, 0xf2, 0xf3, 0x2e, 0x36, 0x3e, 0x26, 0x64, 0x65}:
                    operand16 |= byte == 0x66
                    rex = 0
                elif 0x40 <= byte <= 0x4f:
                    rex = byte
                else:
                    break
            stack_width = 64 if rex & 8 or not operand16 else 16
        insns.append(NativeInsn(addr, raw, mnemonic,
                                split_operands(match.group("operands")),
                                end_addr=end_addr,
                                stack_width=stack_width, locked=locked))
    if pending_prefix is not None:
        raise ValueError(f"incomplete x86 prefix at 0x{pending_prefix[0]:x}")
    return insns


def section_size(obj: Path, section: str) -> int:
    result = subprocess.run(["objdump", "-h", str(obj)], cwd=REPO_ROOT,
                            check=True, text=True, stdout=subprocess.PIPE)
    for line in result.stdout.splitlines():
        fields = line.split()
        if len(fields) >= 3 and fields[1] == section:
            return int(fields[2], 16)
    raise RuntimeError(f"{obj}: missing section {section}")


def rodata_bytes(obj: Path) -> bytes:
    # Read binary bytes; objdump's ASCII column can itself look hexadecimal.
    from elftools.elf.elffile import ELFFile
    with obj.open("rb") as stream:
        section = ELFFile(stream).get_section_by_name(".native_link_rodata")
        return section.data() if section is not None else b""


def load_rodata_blobs(obj: Path) -> dict[str, bytes]:
    from elftools.elf.elffile import ELFFile
    data = rodata_bytes(obj)
    if not data:
        return {}
    with obj.open("rb") as stream:
        elf = ELFFile(stream)
        symbols = elf.get_section_by_name(".symtab")
        if symbols is None:
            raise ValueError("native readonly section lacks its symbol table")
        index = elf.get_section_index(".native_link_rodata")
        out: dict[str, bytes] = {}
        for symbol in symbols.iter_symbols():
            if symbol["st_shndx"] != index or symbol["st_info"]["type"] != "STT_OBJECT":
                continue
            offset, size, name = symbol["st_value"], symbol["st_size"], symbol.name
            if size <= 0 or offset + size > len(data):
                raise ValueError(f"native readonly extent exceeds its section: {name} offset={offset} size={size}")
            code, maps, absolute = readonly_relocations(elf, index, symbol)
            out[name] = ReadonlyBytes(data[offset:offset + size], code, maps, absolute)
        return out


def text_symbol_addrs(obj: Path) -> dict[str, int]:
    result = subprocess.run(["objdump", "-t", str(obj)], cwd=REPO_ROOT,
                            check=True, text=True, stdout=subprocess.PIPE)
    out: dict[str, int] = {}
    for line in result.stdout.splitlines():
        fields = line.split()
        if len(fields) >= 6 and ".text" in fields:
            out[fields[-1]] = int(fields[0], 16)
    return out


def parse_native_link_blob(
    name: str,
    proof_object_dir: Path,
) -> tuple[list[NativeInsn], int, dict[str, tuple[int, int]]]:
    proof_obj = proof_object_dir / f"{name}.proof.o"
    if not proof_obj.is_file():
        raise RuntimeError(f"missing proof object for {name}: {proof_obj}")
    rodata16 = load_rodata_blobs(proof_obj)
    disasm = subprocess.run(
        ["objdump", "-dr", "-z", "--insn-width=16", "-Mintel", str(proof_obj)], cwd=REPO_ROOT, check=True, text=True,
        stdout=subprocess.PIPE)
    symbols = text_symbol_addrs(proof_obj)
    insns = [
        replace(insn, reloc_target=symbols[insn.reloc_symbol]+insn.symbol_offset)
        if insn.reloc_symbol in symbols else insn
        for insn in parse_asm_text(disasm.stdout)
    ]
    from elftools.elf.elffile import ELFFile
    with proof_obj.open('rb') as stream:
        effects = instruction_effects(ELFFile(stream))
    if effects:
        annotated = []
        for insn in insns:
            if insn.addr not in effects or effects[insn.addr][0] != insn.end_addr-insn.addr:
                raise ValueError('native effect metadata does not cover decoded instruction')
            annotated.append(replace(insn, effects=effects[insn.addr][1]))
        insns = annotated
    return insns, section_size(proof_obj, ".text"), rodata16


def parse_proof_object_program(
    name: str,
    proof_object_dir: Path,
) -> tuple[list[NativeInsn], dict[str, list[NativeInsn]], int | None, dict[str, tuple[int, int]]]:
    return parse_native_linked_program(name, proof_object_dir)


def normalize_native_link_entry_returns(
    insns: list[NativeInsn], blob_len: int
) -> list[NativeInsn]:
    out: list[NativeInsn] = []
    for insn in insns:
        if (
            insn.mnemonic == "jmp"
            # An external relocation owns the target; its placeholder can
            # coincidentally disassemble to the local end-of-blob address.
            and insn.reloc_symbol is None
            and insn.operands
            and branch_target(insn.operands[0]) == blob_len
        ):
            out.append(
                replace(insn,
                    raw=f"{insn.raw} ; native-link entry RET",
                    mnemonic="ret",
                    operands=(),
                    reloc_symbol=None, reloc_target=None, reloc_type=None, symbol_offset=0,
                )
            )
        else:
            out.append(insn)
    return out


def parse_native_linked_program(
    name: str,
    proof_object_dir: Path,
) -> tuple[list[NativeInsn], dict[str, list[NativeInsn]], int, dict[str, tuple[int, int]]]:
    insns, blob_len, rodata16 = parse_native_link_blob(name, proof_object_dir)
    insns = normalize_native_link_entry_returns(insns, blob_len)
    if not insns:
        return [], {}, blob_len, rodata16

    entry_addr = insns[0].addr
    insn_addrs = {insn.addr for insn in insns}
    exit_addr = max(
        [blob_len, *[
            branch_target(insn.operands[0])
            for insn in insns
            if insn.mnemonic in CC_AUX or insn.mnemonic == "jmp"
            if insn.operands
            if branch_target(insn.operands[0]) not in insn_addrs
        ]]
    )
    sub_starts = sorted({
        insn.reloc_target if insn.reloc_target is not None else branch_target(insn.operands[0])
        for insn in insns
        if insn.mnemonic == "call"
        and not is_helper_symbol(insn.reloc_symbol)
        and insn.operands
        and (insn.reloc_target is not None or has_direct_branch_target(insn.operands[0]))
        and (insn.reloc_symbol is None or insn.reloc_target is not None)
        and (insn.reloc_target if insn.reloc_target is not None else branch_target(insn.operands[0])) in insn_addrs
        and (insn.reloc_target if insn.reloc_target is not None else branch_target(insn.operands[0])) != entry_addr
    })
    # Address-taken functions may be reached only through an indirect CALL.
    sub_starts = sorted(set(sub_starts) | {
        addr for addr in text_symbol_addrs(proof_object_dir / f"{name}.proof.o").values()
        if addr in insn_addrs and addr != entry_addr
    })
    if not sub_starts:
        return insns, {}, exit_addr, rodata16

    entry_end = sub_starts[0]
    entry = [insn for insn in insns if insn.addr < entry_end]
    subfunctions: dict[str, list[NativeInsn]] = {}
    for index, start in enumerate(sub_starts):
        end = sub_starts[index + 1] if index + 1 < len(sub_starts) else exit_addr
        fn_insns = [insn for insn in insns if start <= insn.addr < end]
        if fn_insns:
            subfunctions[f"native_link_sub_{start:x}"] = fn_insns
    return entry, subfunctions, exit_addr, rodata16


def parse_int(text: str) -> int:
    text = text.strip()
    if text.startswith("-"):
        return -parse_int(text[1:])
    return int(text, 16) if text.lower().startswith("0x") else int(text, 10)


def is_int(text: str) -> bool:
    return re.fullmatch(r"-?(0x[0-9a-fA-F]+|\d+)", text.strip()) is not None


def c_u64(value: int) -> str:
    return f"{value & 0xffffffffffffffff}ULL"


def c_ptr_u64(expr: str) -> str:
    return f"((__u64)(long){expr})"


def reg_info(operand: str) -> tuple[str, int, int] | None:
    return REGS.get(operand.strip().lower())


def is_mem(operand: str) -> bool:
    return "[" in operand and "]" in operand


def operand_width(operand: str, default: int = 64) -> int:
    stripped = operand.strip()
    for name, width in PTR_WIDTH.items():
        if stripped.startswith(f"{name} PTR"):
            return width
    parsed = reg_info(stripped)
    if parsed is not None:
        return parsed[1]
    return default


def mem_base_reg(operand: str) -> str:
    return parse_mem_terms(operand)[0]


def parse_mem_terms(operand: str) -> tuple[str, str, int, int]:
    inner_match = re.search(r"\[(.*?)\]", operand)
    if inner_match is None:
        # GNU objdump spells SIB no-base absolute operands as ds:0x...,
        # including LEA, even when the source assembly used [disp32].
        absolute = operand.rsplit(":", 1)[-1].strip()
        if is_int(absolute):
            return "X86_REG_NONE", "X86_REG_NONE", 0, parse_int(absolute)
        return "X86_REG_NONE", "X86_REG_NONE", 0, 0
    inner = inner_match.group(1).replace(" ", "").replace("-", "+-")
    base = "X86_REG_NONE"
    index = "X86_REG_NONE"
    scale_log2 = 0
    disp = 0
    for part in filter(None, inner.split("+")):
        if "*" in part:
            reg_text, scale_text = part.split("*", 1)
            parsed = reg_info(reg_text)
            if parsed is not None:
                index = parsed[0]
            scale = parse_int(scale_text)
            scale_log2 = {1: 0, 2: 1, 4: 2, 8: 3}.get(scale, 0)
            continue
        parsed = reg_info(part)
        if parsed is not None:
            if base == "X86_REG_NONE":
                base = parsed[0]
            else:
                index = parsed[0]
            continue
        if is_int(part):
            disp += parse_int(part)
    return base, index, scale_log2, disp


def mem_aux(operand: str, mem_width: int | None = None,
            src_shift: int = 0) -> str:
    _base, index, scale_log2, _disp = parse_mem_terms(operand)
    if mem_width is not None:
        base = f"X86_MEM_AUX_FULL({index}, {scale_log2}, {WIDTH_CONST[mem_width]})"
    else:
        base = f"X86_MEM_AUX({index}, {scale_log2})"
    if src_shift:
        return f"({base} | X86_REG_AUX_SRC_SHIFT({src_shift}))"
    return base


def mem_disp(operand: str) -> int:
    return parse_mem_terms(operand)[3]


def branch_target(operand: str) -> int:
    match = re.match(r"(0x[0-9a-fA-F]+|[0-9a-fA-F]+)", operand.strip())
    return int(match.group(1), 16) if match is not None else 0


def has_direct_branch_target(operand: str) -> bool:
    return re.match(r"(0x[0-9a-fA-F]+|[0-9a-fA-F]+)\b", operand.strip()) is not None


def enc(op: str, dst: str = "X86_REG_NONE", src: str = "X86_REG_NONE",
        flags: str = "X86_WIDTH_64", aux: str = "0", imm: str = "0") -> EncodedInsn:
    # Every opcode an artifact step carries is resolved through the generated
    # x86 opcode contract, so a token the simulator does not define, or a
    # canonical name the contract does not know, fails generation here instead
    # of emitting a step the simulator cannot dispatch.
    name = X86_OPCODE_NAME.get(op, op)
    define = X86_OPCODE.get(name)
    if define is None:
        raise SystemExit(f"unknown x86 opcode: {op}")
    return EncodedInsn(define, dst, src, flags, aux, imm)


def is_indirect_branch(insn: NativeInsn) -> bool:
    return (insn.mnemonic in {"jmp", "call"} and bool(insn.operands) and
            not has_direct_branch_target(insn.operands[0]) and
            not is_helper_symbol(insn.reloc_symbol) and
            insn.reloc_symbol not in {"memcpy", "memset"})


def rodata_ident_map(rodata16: dict[str, tuple[int, int]]) -> dict[str, str]:
    return {symbol: f"__x86_rodata_{index}" for index, symbol in enumerate(rodata16)}


def relocated_data_address(insn: NativeInsn, rodata_idents: dict[str,str]) -> str:
    if not insn.reloc_symbol:
        raise ValueError(f"missing native data relocation: {insn.raw}")
    base = rodata_idents.get(insn.reloc_symbol, f"&{insn.reloc_symbol}")
    return c_ptr_u64(f"((__u8 *)({base}) + ({insn.symbol_offset}))")


def encode(insn: NativeInsn, rodata_idents: dict[str, str]) -> EncodedInsn:
    op = insn.mnemonic
    ops = insn.operands
    if insn.kernel_function is not None and op != "call":
        dst = reg_info(ops[0]) if ops else None
        if op != "mov" or not insn.reloc_type or "GOTPCREL" not in insn.reloc_type or not dst or dst[1] != 64 or insn.symbol_offset:
            raise ValueError(f"kernel function address needs a zero-offset GOT load: {insn.raw}")
        return enc("X86_OP_MOV_LOAD_MAP_PTR", dst=dst[0], imm=c_ptr_u64(f"&{insn.reloc_symbol}"))
    if insn.source_pointer is not None:
        is_value, expression = insn.source_pointer
        dst = reg_info(ops[0]) if ops else None
        address_form = (op == "lea" and insn.reloc_type == "R_X86_64_PC32") or (
            op == "mov" and insn.reloc_type and "GOTPCREL" in insn.reloc_type)
        if not address_form or dst is None or dst[1] != 64 or insn.symbol_offset:
            raise ValueError(f"source-map address needs a zero-offset 64-bit LEA/GOT load: {insn.raw}")
        return enc("X86_OP_MOV_LOAD_MAP_PTR", dst=dst[0],
                   aux="X86_MAP_PTR_AUX_VALUE" if is_value else "0",
                   imm=c_ptr_u64(expression))
    if insn.reloc_type=="R_X86_64_PC32" and op not in {
        "mov","movabs","movzx","movsx","movsxd","lea","popcnt","div","idiv"
    }:
        raise ValueError(f"unresolved PC-relative data instruction: {insn.raw}")
    if insn.reloc_type and "GOTPCREL" in insn.reloc_type and insn.symbol_offset:
        raise ValueError(f"nonzero native GOT slot displacement: {insn.raw}")

    high_regs = [reg_info(operand) for operand in ops]
    high_positions = [index for index, reg in enumerate(high_regs)
                      if reg is not None and reg[2] != 0]
    high_supported = (
        (op in {"mov", "movabs"} and len(ops) == 2 and (
            (reg_info(ops[0]) is not None and
             (is_int(ops[1]) or reg_info(ops[1]) is not None or is_mem(ops[1]))) or
            (is_mem(ops[0]) and reg_info(ops[1]) is not None))) or
        (op in {"add", "adc", "sub", "sbb"} and len(ops) == 2 and
         reg_info(ops[0]) is not None and
         (is_int(ops[1]) or reg_info(ops[1]) is not None)) or
        (op in {"cmp", "test"} and len(ops) == 2 and
         reg_info(ops[0]) is not None and
         (is_int(ops[1]) or reg_info(ops[1]) is not None)) or
        (op in {"rol", "ror"} and len(ops) == 2 and reg_info(ops[0]) is not None) or
        (op in {"div", "idiv"} and len(ops) == 1 and reg_info(ops[0]) is not None) or
        (op in {"movzx", "movsx"} and len(ops) == 2 and
         reg_info(ops[0]) is not None and reg_info(ops[1]) is not None) or
        (op in {"dec", "inc", "neg", "not"} and len(ops) == 1 and
         reg_info(ops[0]) is not None) or
        (op.startswith("set") and op in CC_AUX and len(ops) == 1 and
         reg_info(ops[0]) is not None)
    )
    if high_positions and not high_supported:
        raise ValueError(
            f"unsupported high-byte register operand(s) {high_positions}: {insn.raw}"
        )

    if op in {"nop", "data16", "cs", "endbr64"}:
        return enc("X86_OP_NOP")
    if op == "ret":
        return enc("X86_OP_RET")
    if op == "jmp":
        if len(ops) != 1 or not has_direct_branch_target(ops[0]):
            raise ValueError(f"unsupported indirect jump target in {insn.raw}")
        return enc("X86_OP_JMP", imm=c_u64(branch_target(ops[0])))
    if op in CC_AUX and op.startswith("j"):
        return enc("X86_OP_JCC", aux=CC_AUX[op],
                   imm=c_u64(branch_target(ops[0]) if ops else 0))
    if op == "call":
        if is_helper_symbol(insn.reloc_symbol):
            return enc("X86_OP_CALL_HELPER", imm=f"X86_SIM_HELPER_{insn.reloc_symbol}")
        if insn.reloc_symbol == "memcpy":
            if insn.sim_imm is None:
                return enc("X86_OP_CALL_MEMCPY_REG", imm=c_u64(0))
            return enc("X86_OP_CALL_MEMCPY", imm=c_u64(insn.sim_imm))
        if insn.reloc_symbol == "memset":
            if insn.sim_imm is None:
                return enc("X86_OP_CALL_MEMSET_REG", imm=c_u64(0))
            return enc("X86_OP_CALL_MEMSET", imm=c_u64(insn.sim_imm))
        if ops:
            call_reg = reg_info(ops[0])
            if call_reg is not None:
                return enc("X86_OP_CALL_REG", src=call_reg[0])
        return enc("X86_OP_CALL", imm=c_u64(branch_target(ops[0]) if ops else 0))
    if op == "push":
        if len(ops) != 1:
            raise ValueError(f"cannot encode {insn.raw}")
        src = reg_info(ops[0])
        width = insn.stack_width or (src[1] if src else operand_width(ops[0]))
        if width not in {16,64}:
            raise ValueError(f"invalid long-mode PUSH width in {insn.raw}")
        if src:
            return enc("X86_OP_PUSH",src=src[0],flags=WIDTH_CONST[width])
        if is_int(ops[0]) and insn.reloc_symbol is None:
            return enc("X86_OP_PUSH",flags=WIDTH_CONST[width],aux="X86_PUSHPOP_AUX_IMM",
                       imm=c_u64(parse_int(ops[0])))
        if is_mem(ops[0]):
            return enc("X86_OP_PUSH",src=mem_base_reg(ops[0]),flags=WIDTH_CONST[width],
                       aux=f"({mem_aux(ops[0],width)} | X86_PUSHPOP_AUX_MEM)",
                       imm=c_u64(mem_disp(ops[0])))
        raise ValueError(f"cannot encode PUSH source in {insn.raw}")
    if op == "pop":
        if len(ops) != 1:
            raise ValueError(f"cannot encode {insn.raw}")
        dst = reg_info(ops[0])
        width = insn.stack_width or (dst[1] if dst else operand_width(ops[0]))
        if width not in {16,64}:
            raise ValueError(f"invalid long-mode POP width in {insn.raw}")
        if dst:
            return enc("X86_OP_POP",dst=dst[0],flags=WIDTH_CONST[width])
        if is_mem(ops[0]):
            return enc("X86_OP_POP",dst=mem_base_reg(ops[0]),flags=WIDTH_CONST[width],
                       aux=f"({mem_aux(ops[0],width)} | X86_PUSHPOP_AUX_MEM)",
                       imm=c_u64(mem_disp(ops[0])))
        raise ValueError(f"cannot encode POP destination in {insn.raw}")
    if op.startswith("set") and op in CC_AUX:
        dst = reg_info(ops[0]) if ops else None
        if dst is None:
            if ops and is_mem(ops[0]):
                return enc("X86_OP_SETCC_MEM", dst=mem_base_reg(ops[0]),
                           aux=f"({mem_aux(ops[0], 8)} | X86_REG_AUX_SRC_SHIFT({CC_AUX[op]}))",
                           imm=c_u64(mem_disp(ops[0])))
            raise ValueError(f"cannot encode {insn.raw}")
        return enc("X86_OP_SETCC", dst=dst[0], flags="X86_WIDTH_8",
                   aux=c_reg_lane_aux(CC_AUX[op], dst_shift=dst[2]))
    if op.startswith("cmov") and op in CC_AUX:
        dst = reg_info(ops[0]) if len(ops) > 0 else None
        src = reg_info(ops[1]) if len(ops) > 1 else None
        if dst is not None and len(ops) > 1 and is_mem(ops[1]):
            width = operand_width(ops[1], dst[1])
            return enc("X86_OP_CMOV_MEM", dst=dst[0],
                       src=mem_base_reg(ops[1]),
                       flags=WIDTH_CONST[dst[1]],
                       aux=f"({mem_aux(ops[1], width)} | X86_REG_AUX_SRC_SHIFT({CC_AUX[op]}))",
                       imm=c_u64((mem_disp(ops[1]) & 0xffffffff) << 32))
        if dst is None or src is None:
            raise ValueError(f"cannot encode {insn.raw}")
        return enc("X86_OP_CMOV", dst=dst[0], src=src[0],
                   flags=WIDTH_CONST[dst[1]], aux=CC_AUX[op])

    if op in {"mov", "movabs"}:
        if len(ops) != 2:
            raise ValueError(f"cannot encode {insn.raw}")
        dst, src = ops
        dst_reg = reg_info(dst)
        src_reg = reg_info(src)
        if dst_reg and is_int(src):
            return enc("X86_OP_MOV_IMM", dst=dst_reg[0],
                       flags=WIDTH_CONST[dst_reg[1]],
                       aux=c_reg_lane_aux("0", dst_shift=dst_reg[2]),
                       imm=c_u64(parse_int(src)))
        if dst_reg and src_reg:
            return enc("X86_OP_MOV_REG", dst=dst_reg[0], src=src_reg[0],
                       flags=WIDTH_CONST[dst_reg[1]],
                       aux=c_reg_lane_aux("0", dst_shift=dst_reg[2],
                                          src_shift=src_reg[2]))
        if dst_reg and is_mem(src):
            if dst_reg[2]:
                if operand_width(src, dst_reg[1]) != 8:
                    raise ValueError(f"high-byte load requires a byte memory operand: {insn.raw}")
                if insn.reloc_symbol and (is_helper_symbol(insn.reloc_symbol) or
                        insn.reloc_type not in {"R_X86_64_PC32", "R_X86_64_32", "R_X86_64_32S"}):
                    raise ValueError(f"unresolved high-byte data relocation: {insn.raw}")
                address = relocated_data_address(insn,rodata_idents) if insn.reloc_symbol else c_u64(mem_disp(src))
                value = f"X86_SIM_L_READ_MEM_VALUE({mem_base_reg(src)}, {mem_aux(src)}, {address}, X86_WIDTH_8, 0)"
                return enc("X86_OP_MOV_IMM", dst=dst_reg[0], flags="X86_WIDTH_8",
                           aux=c_reg_lane_aux("0", dst_shift=dst_reg[2]), imm=value)
            if insn.reloc_type=="R_X86_64_PC32":
                return enc("X86_OP_MOV_LOAD",dst=dst_reg[0],src="X86_REG_NONE",
                           flags=WIDTH_CONST[dst_reg[1]],
                           aux=mem_aux(src,operand_width(src,dst_reg[1])),
                           imm=relocated_data_address(insn,rodata_idents))
            if is_helper_symbol(insn.reloc_symbol):
                return enc("X86_OP_MOV_LOAD_HELPER_ID", dst=dst_reg[0],
                           imm=f"X86_SIM_HELPER_{insn.reloc_symbol}")
            if insn.reloc_symbol in KERNEL_DATA_SYMBOLS:
                return enc("X86_OP_MOV_IMM", dst=dst_reg[0],
                           imm=c_ptr_u64(f"&{insn.reloc_symbol}"))
            if insn.reloc_symbol:
                if insn.reloc_symbol in rodata_idents:
                    raise ValueError(f"unsupported scalar rodata load: {insn.raw}")
                return enc("X86_OP_MOV_LOAD_MAP_PTR", dst=dst_reg[0],
                           imm=c_ptr_u64(f"&{insn.reloc_symbol}"))
            return enc("X86_OP_MOV_LOAD", dst=dst_reg[0], src=mem_base_reg(src),
                       flags=WIDTH_CONST[operand_width(src, dst_reg[1])],
                       aux=mem_aux(src),
                       imm=c_u64(mem_disp(src)))
        if is_mem(dst) and insn.reloc_type == "R_X86_64_PC32":
            # The store forms carry a 32-bit displacement, not a relocated address.
            raise ValueError(f"unresolved PC-relative data store: {insn.raw}")
        if is_mem(dst) and is_int(src):
            imm32 = parse_int(src) & 0xffffffff
            disp32 = mem_disp(dst) & 0xffffffff
            return enc("X86_OP_MOV_STORE_IMM", dst=mem_base_reg(dst),
                       flags=WIDTH_CONST[operand_width(dst)],
                       aux=mem_aux(dst),
                       imm=c_u64(imm32 | (disp32 << 32)))
        if is_mem(dst) and src_reg:
            return enc("X86_OP_MOV_STORE_REG", dst=mem_base_reg(dst),
                       src=src_reg[0], flags=WIDTH_CONST[operand_width(dst)],
                       aux=mem_aux(dst, src_shift=src_reg[2]),
                       imm=c_u64(mem_disp(dst)))
        raise ValueError(f"cannot encode {insn.raw}")

    if op in {"movzx", "movsx", "movsxd"}:
        if len(ops) != 2:
            raise ValueError(f"cannot encode {insn.raw}")
        dst_reg, src_reg = reg_info(ops[0]), reg_info(ops[1])
        if dst_reg is None or dst_reg[1] not in (16, 32, 64):
            raise ValueError(f"cannot encode {insn.raw}")
        source_width = src_reg[1] if src_reg else operand_width(ops[1], 0)
        legal = (source_width, dst_reg[1]) in {(16,16),(32,32),(32,64)} if op == "movsxd" else \
            source_width in (8,16) and source_width <= dst_reg[1]
        if not legal:
            raise ValueError(f"invalid widening-move widths: {insn.raw}")
        if src_reg:
            if src_reg[2] and (dst_reg[1] == 64 or dst_reg[0] not in {
                    "X86_RAX", "X86_RCX", "X86_RDX", "X86_RBX", "X86_RSP", "X86_RBP", "X86_RSI", "X86_RDI"}):
                raise ValueError(f"high-byte source cannot use a REX prefix: {insn.raw}")
            src = f"KPROG_X86_MOVX_HIGH_SOURCE({src_reg[0]})" if src_reg[2] else src_reg[0]
            return enc("X86_OP_MOVSX_REG" if op in {"movsx", "movsxd"} else "X86_OP_MOVZX_REG",
                       dst=dst_reg[0], src=src, flags=WIDTH_CONST[dst_reg[1]], aux=WIDTH_CONST[source_width])
        if is_mem(ops[1]):
            return enc("X86_OP_MOVSX_LOAD" if op in {"movsx", "movsxd"} else "X86_OP_MOV_LOAD",
                       dst=dst_reg[0], src=mem_base_reg(ops[1]),
                       flags=WIDTH_CONST[dst_reg[1]], aux=mem_aux(ops[1], source_width),
                       imm=relocated_data_address(insn,rodata_idents)
                           if insn.reloc_type=="R_X86_64_PC32" else c_u64(mem_disp(ops[1])))
        raise ValueError(f"cannot encode {insn.raw}")

    if op in {"cwd", "cdq", "cqo"}:
        if ops:
            raise ValueError(f"cannot encode {insn.raw}")
        width = {"cwd": 16, "cdq": 32, "cqo": 64}[op]
        value = f"(0ULL - ((X86_SIM_L_READ_REG(X86_RAX) >> {width - 1}) & 1ULL))"
        return enc("X86_OP_MOV_IMM", dst="X86_RDX", flags=WIDTH_CONST[width], imm=value)

    if op in {"cbw", "cwde", "cdqe"}:
        if ops:
            raise ValueError(f"cannot encode {insn.raw}")
        target, source = {"cbw": (16,8), "cwde": (32,16), "cdqe": (64,32)}[op]
        return enc("X86_OP_MOVSX_REG", dst="X86_RAX", src="X86_RAX",
                   flags=WIDTH_CONST[target], aux=WIDTH_CONST[source])

    if op == "lea":
        if len(ops) != 2:
            raise ValueError(f"cannot encode {insn.raw}")
        dst_reg = reg_info(ops[0])
        if dst_reg is None:
            raise ValueError(f"cannot encode {insn.raw}")
        if "[rip" in ops[1].lower():
            return enc("X86_OP_LEA", dst=dst_reg[0], src="X86_REG_NONE",
                       flags=WIDTH_CONST[dst_reg[1]],
                       aux="X86_LEA_AUX_RODATA" if insn.reloc_symbol else "0",
                       imm=relocated_data_address(insn,rodata_idents)
                           if insn.reloc_symbol else c_u64(mem_disp(ops[1])))
        # A 32-bit address is zero-extended even when LEA writes a 64-bit
        # register. The existing 32-bit writeback performs exactly that
        # truncation; 16-bit destinations retain their partial-register write.
        address32 = any(reg_info(name) is not None and reg_info(name)[1] == 32
                        for name in re.findall(r"[A-Za-z][A-Za-z0-9]*", ops[1]))
        width = min(dst_reg[1], 32) if address32 else dst_reg[1]
        base, index, scale_log2, displacement = parse_mem_terms(ops[1])
        # Unit-scale RCX uses the equivalent base form, keeping the
        # ordinary address encoding distinct from the RODATA AUX marker.
        if (width == 64 and base == "X86_REG_NONE" and
                index == "X86_RCX" and scale_log2 == 0):
            return enc("X86_OP_LEA", dst=dst_reg[0], src="X86_RCX",
                       flags=WIDTH_CONST[width],
                       aux="X86_MEM_AUX(X86_REG_NONE, 0)",
                       imm=c_u64(displacement))
        return enc("X86_OP_LEA", dst=dst_reg[0], src=mem_base_reg(ops[1]),
                   flags=WIDTH_CONST[width], aux=mem_aux(ops[1]),
                   imm=c_u64(mem_disp(ops[1])))

    if op in {"cmp", "test"}:
        if len(ops) != 2:
            raise ValueError(f"cannot encode {insn.raw}")
        dst_reg = reg_info(ops[0])
        src_reg = reg_info(ops[1])
        width = operand_width(ops[0], src_reg[1] if src_reg else 64)
        if dst_reg and is_int(ops[1]):
            return enc("X86_OP_CMP_IMM" if op == "cmp" else "X86_OP_TEST_IMM",
                       dst=dst_reg[0], flags=WIDTH_CONST[dst_reg[1]],
                       aux=c_reg_lane_aux("0", dst_reg[2]),
                       imm=c_u64(parse_int(ops[1])))
        if dst_reg and src_reg:
            if op in {"cmp", "test"} and dst_reg[1] != src_reg[1]:
                raise ValueError(
                    f"mismatched register operand widths: {insn.raw}"
                )
            return enc("X86_OP_CMP_REG" if op == "cmp" else "X86_OP_TEST_REG",
                       dst=dst_reg[0], src=src_reg[0], flags=WIDTH_CONST[dst_reg[1]],
                       aux=c_reg_lane_aux("0", dst_reg[2], src_reg[2]))
        if op == "cmp" and dst_reg and is_mem(ops[1]):
            return enc("X86_OP_CMP_REG_MEM",
                       dst=dst_reg[0], src=mem_base_reg(ops[1]),
                       flags=WIDTH_CONST[dst_reg[1]],
                       aux=mem_aux(ops[1], operand_width(ops[1], dst_reg[1])),
                       imm=c_u64(mem_disp(ops[1])))
        if op == "cmp" and is_mem(ops[0]) and src_reg:
            return enc("X86_OP_CMP_MEM_REG",
                       dst=mem_base_reg(ops[0]), src=src_reg[0],
                       flags=WIDTH_CONST[operand_width(ops[0], src_reg[1])],
                       aux=mem_aux(ops[0]),
                       imm=c_u64(mem_disp(ops[0])))
        if op == "test" and is_mem(ops[0]) and src_reg:
            return enc("X86_OP_TEST_MEM_REG",
                       dst=mem_base_reg(ops[0]), src=src_reg[0],
                       flags=WIDTH_CONST[operand_width(ops[0], src_reg[1])],
                       aux=mem_aux(ops[0]),
                       imm=c_u64((mem_disp(ops[0]) & 0xffffffff) << 32))
        if is_mem(ops[0]) and is_int(ops[1]):
            return enc("X86_OP_CMP_MEM_IMM" if op == "cmp" else "X86_OP_TEST_MEM_IMM",
                       dst=mem_base_reg(ops[0]),
                       flags=WIDTH_CONST[operand_width(ops[0], width)],
                       aux=mem_aux(ops[0]),
                       imm=c_u64((parse_int(ops[1]) & 0xffffffff) | ((mem_disp(ops[0]) & 0xffffffff) << 32)))
        if is_mem(ops[0]) or is_mem(ops[1]):
            raise ValueError(f"unsupported memory compare/test form: {insn.raw}")
        raise ValueError(f"cannot encode {insn.raw}")

    if op in ALU_AUX:
        if op in {"inc", "dec", "not", "neg"}:
            if len(ops) != 1:
                raise ValueError(f"cannot encode {insn.raw}")
            dst_reg = reg_info(ops[0])
            if dst_reg is None and is_mem(ops[0]):
                width = operand_width(ops[0], 64)
                return enc("X86_OP_ALU_MEM_UNARY",
                           dst=mem_base_reg(ops[0]),
                           flags=f"({WIDTH_CONST[width]} | X86_MEM_LOCK)" if insn.locked else WIDTH_CONST[width],
                           aux=f"({mem_aux(ops[0], width)} | X86_MEM_AUX_ALU_OP({ALU_AUX[op]}))",
                           imm=c_u64(mem_disp(ops[0])))
            if dst_reg is None:
                raise ValueError(f"cannot encode {insn.raw}")
            imm = "1" if op in {"inc", "dec"} else "0"
            return enc("X86_OP_ALU_IMM", dst=dst_reg[0],
                       flags=WIDTH_CONST[dst_reg[1]],
                       aux=c_reg_lane_aux(ALU_AUX[op], dst_reg[2]),
                       imm=imm)
        if op == "imul" and len(ops) == 3:
            dst = reg_info(ops[0])
            src = reg_info(ops[1])
            if dst is not None and is_mem(ops[1]) and is_int(ops[2]):
                width = operand_width(ops[1], dst[1])
                return enc("X86_OP_IMUL_MEM_IMM", dst=dst[0],
                           src=mem_base_reg(ops[1]),
                           flags=WIDTH_CONST[dst[1]],
                           aux=mem_aux(ops[1], width),
                           imm=c_u64((parse_int(ops[2]) & 0xffffffff) | ((mem_disp(ops[1]) & 0xffffffff) << 32)))
            if dst is None or src is None or not is_int(ops[2]):
                raise ValueError(f"cannot encode {insn.raw}")
            return enc("X86_OP_IMUL_IMM", dst=dst[0], src=src[0],
                       flags=WIDTH_CONST[dst[1]], imm=c_u64(parse_int(ops[2])))
        if len(ops) != 2:
            raise ValueError(f"cannot encode {insn.raw}")
        dst_reg = reg_info(ops[0])
        src_reg = reg_info(ops[1])
        if dst_reg and is_int(ops[1]):
            return enc("X86_OP_ALU_IMM", dst=dst_reg[0],
                       flags=WIDTH_CONST[dst_reg[1]],
                       aux=c_reg_lane_aux(ALU_AUX[op], dst_reg[2]),
                       imm=c_u64(parse_int(ops[1])))
        if dst_reg and src_reg:
            if op in {"add", "adc", "sub", "sbb"} and dst_reg[1] != src_reg[1]:
                raise ValueError(
                    f"mismatched register operand widths: {insn.raw}"
                )
            return enc("X86_OP_ALU_REG", dst=dst_reg[0], src=src_reg[0],
                       flags=WIDTH_CONST[dst_reg[1]],
                       aux=c_reg_lane_aux(ALU_AUX[op], dst_reg[2], src_reg[2]))
        if dst_reg and is_mem(ops[1]):
            return enc("X86_OP_ALU_MEM", dst=dst_reg[0],
                       src=mem_base_reg(ops[1]),
                       flags=WIDTH_CONST[dst_reg[1]],
                       aux=f"({mem_aux(ops[1], operand_width(ops[1], dst_reg[1]))} | X86_MEM_AUX_ALU_OP({ALU_AUX[op]}))",
                       imm=c_u64(mem_disp(ops[1])))
        if is_mem(ops[0]) and src_reg:
            width = operand_width(ops[0], src_reg[1])
            return enc("X86_OP_ALU_MEM_REG",
                       dst=mem_base_reg(ops[0]), src=src_reg[0],
                       flags=f"({WIDTH_CONST[width]} | X86_MEM_LOCK)" if insn.locked else WIDTH_CONST[width],
                       aux=f"({mem_aux(ops[0], width)} | X86_MEM_AUX_ALU_OP({ALU_AUX[op]}))",
                       imm=c_u64(mem_disp(ops[0])))
        if is_mem(ops[0]) and is_int(ops[1]):
            return enc("X86_OP_ALU_MEM_IMM",
                       dst=mem_base_reg(ops[0]),
                       flags=f"({WIDTH_CONST[operand_width(ops[0], 64)]} | X86_MEM_LOCK)" if insn.locked else WIDTH_CONST[operand_width(ops[0], 64)],
                       aux=f"({mem_aux(ops[0])} | X86_MEM_AUX_ALU_OP({ALU_AUX[op]}))",
                       imm=c_u64((parse_int(ops[1]) & 0xffffffff) | ((mem_disp(ops[0]) & 0xffffffff) << 32)))
        if is_mem(ops[0]) or is_mem(ops[1]):
            raise ValueError(f"unsupported memory ALU form: {insn.raw}")
        raise ValueError(f"cannot encode {insn.raw}")

    if op == "bt":
        if len(ops) != 2:
            raise ValueError(f"cannot encode {insn.raw}")
        dst = reg_info(ops[0])
        src = reg_info(ops[1])
        if dst is not None and is_int(ops[1]):
            return enc("X86_OP_BT_IMM", dst=dst[0],
                       flags=WIDTH_CONST[dst[1]],
                       imm=c_u64(parse_int(ops[1])))
        if is_mem(ops[0]) and is_int(ops[1]):
            width = operand_width(ops[0], 64)
            return enc("X86_OP_BT_MEM_IMM", dst=mem_base_reg(ops[0]),
                       flags=WIDTH_CONST[width],
                       aux=mem_aux(ops[0], width),
                       imm=c_u64((parse_int(ops[1]) & 0xffffffff) | ((mem_disp(ops[0]) & 0xffffffff) << 32)))
        if dst is None or src is None:
            raise ValueError(f"cannot encode {insn.raw}")
        return enc("X86_OP_BT", dst=dst[0], src=src[0],
                   flags=WIDTH_CONST[dst[1]])

    if op == "mulx":
        if len(ops) != 3:
            raise ValueError(f"cannot encode {insn.raw}")
        hi = reg_info(ops[0])
        lo = reg_info(ops[1])
        src = reg_info(ops[2])
        if lo is None or hi is None or src is None:
            raise ValueError(f"cannot encode {insn.raw}")
        return enc("X86_OP_MULX", dst=lo[0], src=src[0],
                   flags=WIDTH_CONST[lo[1]], aux=hi[0])

    if op == "andn":
        if len(ops) != 3:
            raise ValueError(f"cannot encode {insn.raw}")
        dst = reg_info(ops[0])
        src1 = reg_info(ops[1])
        src2 = reg_info(ops[2])
        if dst is not None and src1 is not None and is_mem(ops[2]):
            width = operand_width(ops[2], dst[1])
            return enc("X86_OP_ANDN_MEM", dst=dst[0], src=src1[0],
                       flags=WIDTH_CONST[dst[1]],
                       aux=f"({mem_aux(ops[2], width)} | X86_REG_AUX_SRC_SHIFT({mem_base_reg(ops[2])}))",
                       imm=c_u64((mem_disp(ops[2]) & 0xffffffff) << 32))
        if dst is None or src1 is None or src2 is None:
            raise ValueError(f"cannot encode {insn.raw}")
        return enc("X86_OP_ANDN", dst=dst[0], src=src1[0],
                   flags=WIDTH_CONST[dst[1]], aux=src2[0])

    if op == "rep":
        if len(ops) != 2 or not ops[0].startswith("movs ") or not is_mem(ops[0]) or not is_mem(ops[1]):
            raise ValueError(f"cannot encode {insn.raw}")
        return enc("X86_OP_REP_MOVS", flags=WIDTH_CONST[operand_width(ops[0][len("movs "):])],
                   imm="0ULL")

    if op == "bzhi":
        if len(ops) != 3:
            raise ValueError(f"cannot encode {insn.raw}")
        dst = reg_info(ops[0])
        src = reg_info(ops[1])
        count = reg_info(ops[2])
        if dst is None or count is None:
            raise ValueError(f"cannot encode {insn.raw}")
        if src is not None:
            return enc("X86_OP_BZHI", dst=dst[0], src=src[0],
                       flags=WIDTH_CONST[dst[1]], aux=count[0])
        if is_mem(ops[1]):
            width = operand_width(ops[0], operand_width(ops[1], dst[1]))
            return enc("X86_OP_BZHI_MEM", dst=dst[0], src=mem_base_reg(ops[1]),
                       flags=WIDTH_CONST[width],
                       aux=f"({mem_aux(ops[1], width)} | X86_REG_AUX_SRC_SHIFT({count[0]}))",
                       imm=c_u64(mem_disp(ops[1])))
        raise ValueError(f"cannot encode {insn.raw}")

    if op == "bswap":
        dst = reg_info(ops[0]) if ops else None
        if dst is None:
            raise ValueError(f"cannot encode {insn.raw}")
        return enc("X86_OP_BSWAP", dst=dst[0], flags=WIDTH_CONST[dst[1]])
    if op == "popcnt":
        dst = reg_info(ops[0]) if len(ops) > 0 else None
        src = reg_info(ops[1]) if len(ops) > 1 else None
        if dst is None or dst[1] not in (16, 32, 64) or len(ops) != 2:
            raise ValueError(f"cannot encode {insn.raw}")
        if src is not None and src[1] == dst[1]:
            return enc("X86_OP_POPCNT", dst=dst[0], src=src[0], flags=WIDTH_CONST[dst[1]])
        if is_mem(ops[1]) and operand_width(ops[1], dst[1]) == dst[1]:
            return enc("X86_OP_POPCNT_MEM", dst=dst[0], src=mem_base_reg(ops[1]),
                       flags=WIDTH_CONST[dst[1]], aux=mem_aux(ops[1]),
                       imm=relocated_data_address(insn, rodata_idents)
                           if insn.reloc_type == "R_X86_64_PC32" else c_u64(mem_disp(ops[1])))
        raise ValueError(f"cannot encode {insn.raw}")
    if op == "xchg":
        dst = reg_info(ops[0]) if len(ops) > 0 else None
        src = reg_info(ops[1]) if len(ops) > 1 else None
        if dst is None or src is None:
            raise ValueError(f"cannot encode {insn.raw}")
        return enc("X86_OP_XCHG", dst=dst[0], src=src[0], flags=WIDTH_CONST[dst[1]])
    if op == "movbe":
        if len(ops) != 2:
            raise ValueError(f"cannot encode {insn.raw}")
        dst_reg = reg_info(ops[0])
        src_reg = reg_info(ops[1])
        if dst_reg is not None and is_mem(ops[1]):
            width = operand_width(ops[0], operand_width(ops[1], dst_reg[1]))
            return enc("X86_OP_MOVBE_LOAD", dst=dst_reg[0],
                       src=mem_base_reg(ops[1]), flags=WIDTH_CONST[width],
                       aux=mem_aux(ops[1], width), imm=c_u64(mem_disp(ops[1])))
        if is_mem(ops[0]) and src_reg is not None:
            width = operand_width(ops[0], src_reg[1])
            return enc("X86_OP_MOVBE_STORE", dst=mem_base_reg(ops[0]),
                       src=src_reg[0], flags=WIDTH_CONST[width],
                       aux=mem_aux(ops[0], width), imm=c_u64(mem_disp(ops[0])))
        raise ValueError(f"cannot encode {insn.raw}")
    if op in {"shlx", "shrx", "sarx"}:
        if len(ops) != 3:
            raise ValueError(f"cannot encode {insn.raw}")
        dst = reg_info(ops[0])
        src = reg_info(ops[1])
        count = reg_info(ops[2])
        if dst is None or count is None:
            raise ValueError(f"cannot encode {insn.raw}")
        alu = {"shlx": "X86_ALU_SHL", "shrx": "X86_ALU_SHR", "sarx": "X86_ALU_SAR"}[op]
        if src is not None:
            return enc("X86_OP_SHIFTX", dst=dst[0], src=src[0],
                       flags=WIDTH_CONST[dst[1]], aux=count[0], imm=alu)
        if is_mem(ops[1]):
            packed = f"(({mem_disp(ops[1]) & 0xffffffff}ULL << 32) | {alu})"
            return enc("X86_OP_SHIFTX_MEM", dst=dst[0],
                       src=mem_base_reg(ops[1]), flags=WIDTH_CONST[dst[1]],
                       aux=f"({mem_aux(ops[1], dst[1])} | X86_REG_AUX_SRC_SHIFT({count[0]}))",
                       imm=packed)
        raise ValueError(f"cannot encode {insn.raw}")
    if op == "ror":
        if len(ops) != 2 or not (is_int(ops[1]) or ops[1] == "cl"):
            raise ValueError(f"cannot encode {insn.raw}")
        count = (c_u64(parse_int(ops[1]) & 255) if is_int(ops[1]) else
                 "X86_SIM_L_READ_REG_WIDTH_SHIFT(X86_RCX, X86_WIDTH_8, 0)")
        dst = reg_info(ops[0])
        if dst is not None:
            return enc("X86_OP_ROR", dst=dst[0], flags=WIDTH_CONST[dst[1]],
                       aux=c_reg_lane_aux("0", dst[2]), imm=count)
        if is_mem(ops[0]):
            width = operand_width(ops[0], 0)
            if width not in WIDTH_CONST:
                raise ValueError(f"ROR memory operand requires its native width: {insn.raw}")
            address = (relocated_data_address(insn, rodata_idents) if insn.reloc_symbol
                       else c_u64(mem_disp(ops[0])))
            return enc("X86_OP_ROR_MEM", dst=mem_base_reg(ops[0]), flags=WIDTH_CONST[width],
                       aux=f"({mem_aux(ops[0], width)} | X86_REG_AUX_SRC_SHIFT({count}))",
                       imm=address)
        raise ValueError(f"cannot encode {insn.raw}")
    if op == "rorx":
        if len(ops) != 3:
            raise ValueError(f"cannot encode {insn.raw}")
        dst = reg_info(ops[0])
        src = reg_info(ops[1])
        if dst is None or not is_int(ops[2]):
            raise ValueError(f"cannot encode {insn.raw}")
        if src is not None:
            return enc("X86_OP_RORX", dst=dst[0], src=src[0],
                       flags=WIDTH_CONST[dst[1]], imm=c_u64(parse_int(ops[2])))
        if is_mem(ops[1]):
            packed = ((mem_disp(ops[1]) & 0xffffffff) << 32) | (parse_int(ops[2]) & 0xff)
            return enc("X86_OP_RORX_MEM", dst=dst[0],
                       src=mem_base_reg(ops[1]), flags=WIDTH_CONST[dst[1]],
                       aux=mem_aux(ops[1], dst[1]), imm=c_u64(packed))
        raise ValueError(f"cannot encode {insn.raw}")
    if op in {"div", "idiv"}:
        mode = "X86_DIV_AUX_SIGNED" if op == "idiv" else "0"
        if len(ops) != 1:
            raise ValueError(f"cannot encode {insn.raw}")
        src = reg_info(ops[0])
        if src is not None:
            if src[2]:
                return enc("X86_OP_DIV", src="X86_REG_NONE", flags=WIDTH_CONST[src[1]], aux=mode,
                    imm=f"X86_SIM_L_READ_REG_WIDTH_SHIFT({src[0]}, X86_WIDTH_8, 8)")
            return enc("X86_OP_DIV", src=src[0], flags=WIDTH_CONST[src[1]], aux=mode)
        if is_mem(ops[0]):
            width = operand_width(ops[0], 0)
            if width not in WIDTH_CONST:
                raise ValueError(f"DIV memory operand requires its native width: {insn.raw}")
            if insn.reloc_symbol and (is_helper_symbol(insn.reloc_symbol) or
                    insn.reloc_type not in {"R_X86_64_PC32", "R_X86_64_32", "R_X86_64_32S"}):
                raise ValueError(f"unresolved DIV data relocation: {insn.raw}")
            address = relocated_data_address(insn,rodata_idents) if insn.reloc_symbol else c_u64(mem_disp(ops[0]))
            value = f"X86_SIM_L_READ_MEM_VALUE({mem_base_reg(ops[0])}, {mem_aux(ops[0])}, {address}, {WIDTH_CONST[width]}, 0)"
            return enc("X86_OP_DIV", src="X86_REG_NONE", flags=WIDTH_CONST[width], aux=mode, imm=value)
        raise ValueError(f"cannot encode {insn.raw}")
    if op == "shld":
        if len(ops) != 3:
            raise ValueError(f"cannot encode {insn.raw}")
        dst = reg_info(ops[0])
        src = reg_info(ops[1])
        if dst is None or src is None or not (is_int(ops[2]) or ops[2] == "cl"):
            raise ValueError(f"cannot encode {insn.raw}")
        return enc("X86_OP_SHLD_IMM", dst=dst[0], src=src[0],
                   flags=WIDTH_CONST[dst[1]], imm=c_u64(parse_int(ops[2])) if is_int(ops[2]) else
                   "X86_SIM_L_READ_REG_WIDTH_SHIFT(X86_RCX, X86_WIDTH_8, 0)")
    if op == "shrd":
        if len(ops) != 3:
            raise ValueError(f"cannot encode {insn.raw}")
        dst = reg_info(ops[0])
        src = reg_info(ops[1])
        if dst is None or src is None or not (is_int(ops[2]) or ops[2] == "cl"):
            raise ValueError(f"cannot encode {insn.raw}")
        return enc("X86_OP_SHRD_IMM", dst=dst[0], src=src[0],
                   flags=WIDTH_CONST[dst[1]], imm=c_u64(parse_int(ops[2])) if is_int(ops[2]) else
                   "X86_SIM_L_READ_REG_WIDTH_SHIFT(X86_RCX, X86_WIDTH_8, 0)")

    raise ValueError(f"unsupported mnemonic: {insn.raw}")


def c_comment(text: str) -> str:
    return text.replace("*/", "* /")


# The specialized step for each token the encoder can lower directly, and the
# aux-gated override for the six lane-shift-sensitive tokens. Both come from the
# machine-checked specialization contract in
# `kprog/formal/contracts/x86_specialization_spec.json` (the `directMacro` and
# aux-gated rows): `X86_SPECIALIZATION_DIRECT_CALL` is the call the encoder
# emits at aux 0, `X86_SPECIALIZATION_AUX_CALL` the one it emits for nonzero
# aux. `kprog/formal/KProgFormal/X86Specialization.lean` proves each of these
# calls names the same body the simulator's own `X86_SIM_L_EXEC` chain runs, so
# lowering a token here cannot insert a step the chain does not perform (O2).
DIRECT_STEP_MACROS = dict(X86_SPECIALIZATION_DIRECT_CALL)
AUX_STEP_MACROS = dict(X86_SPECIALIZATION_AUX_CALL)

# Every macro-table key must be an opcode the generated contract defines: a
# typo'd key would otherwise silently miss the table lookup and fall back to the
# generic `X86_SIM_RUN_OP` step. The table is deliberately a superset of the
# opcodes the encoder emits: `MOV_LOAD_SCALAR`, `ADD_IMM`, `ADD_REG`, and
# `XOR_REG` are reachable only through the alias spellings, which the encoder
# never produces (`alu`/`xor reg, reg` lower through `ALU_IMM`/`ALU_REG`).
for _macro_key in DIRECT_STEP_MACROS:
    if _macro_key not in X86_OPCODE_NAME:
        raise SystemExit(f"unknown x86 opcode in DIRECT_STEP_MACROS: {_macro_key}")
del _macro_key
for _aux_key in AUX_STEP_MACROS:
    if _aux_key not in X86_OPCODE_NAME:
        raise SystemExit(f"unknown x86 opcode in AUX_STEP_MACROS: {_aux_key}")
del _aux_key


# Pick only an existing constant helper case before macro expansion. Expanding
# the full dispatcher first duplicates every helper body at each static call.
# Derive the spelling from that dispatcher, so unsupported/dynamic IDs retain
# its original path and no second helper semantics table is introduced.
_helper_dispatch = (Path(__file__).resolve().parents[1] / "x86_sim_local_bpf.h").read_text()
_helper_dispatch = _helper_dispatch.split("#define X86_SIM_BPF_CALL_ID(ID)", 1)[1].split("#define ", 1)[0]
_helper_dispatch = _helper_dispatch.replace(chr(92) + chr(10), "")
STATIC_HELPER_CALLS = dict(re.findall(
    r"case KPROG_X86_HELPER_SLOT\(X86_SIM_HELPER_(\w+)\):\s*"
    r"(X86_SIM_BPF_CALL_\w+\(\));\s*break;", _helper_dispatch))
del _helper_dispatch


def direct_step_statement(encoded: EncodedInsn) -> str | None:
    if encoded.op == "X86_OP_CALL_HELPER" and encoded.imm.startswith("X86_SIM_HELPER_"):
        call = STATIC_HELPER_CALLS.get(encoded.imm.removeprefix("X86_SIM_HELPER_"))
        if call is not None:
            return call
    if encoded.aux != "0":
        template = AUX_STEP_MACROS.get(encoded.op)
        if template is not None:
            return template.format(
                op=encoded.op,
                dst=encoded.dst,
                src=encoded.src,
                flags=encoded.flags,
                aux=encoded.aux,
                imm=encoded.imm,
            )
    template = DIRECT_STEP_MACROS.get(encoded.op)
    if template is None:
        return None
    return template.format(
        op=encoded.op,
        dst=encoded.dst,
        src=encoded.src,
        flags=encoded.flags,
        aux=encoded.aux,
        imm=encoded.imm,
    )


def canonical_reg(reg: str) -> str | None:
    info = reg_info(reg)
    return info[0] if info is not None else None


def code_address(insn: NativeInsn) -> int | None:
    if insn.mnemonic != "lea" or "[rip" not in insn.raw.lower():
        return None
    if insn.reloc_target is not None:
        return insn.reloc_target
    if insn.reloc_symbol is None and insn.end_addr is not None:
        return (insn.end_addr + mem_disp(insn.operands[1])) & 0xffffffffffffffff
    return None


def append_step(lines: list[str], insn: NativeInsn, indent: str = "\t",
                step_macro: str = "X86_SIM_RUN_OP",
                rodata_idents: dict[str, str] | None = None) -> None:
    if (insn.mnemonic == "rep" and len(insn.operands) == 2 and
            insn.operands[0].startswith("stos ")):
        width_bits = operand_width(insn.operands[0][len("stos "):])
        if ("[rdi]" not in insn.operands[0] or
                reg_info(insn.operands[1]) != ("X86_RAX", width_bits, 0)):
            raise ValueError(f"unsupported REP STOS operand form: {insn.raw}")
        width = WIDTH_CONST[width_bits]
        lines.append(f"{indent}/* 0x{insn.addr:x}: {c_comment(insn.raw)} */")
        lines.append(f"{indent}x86_sim_inline_stos(&__x86_inline_bindings, {width});")
        return
    encoded = encode(insn, rodata_idents or {})
    lines.append(f"{indent}/* 0x{insn.addr:x}: {c_comment(insn.raw)} */")
    recovery = fault_recovered_load(insn, indent, isa=sys.modules[__name__])
    if recovery is not None:
        lines.append(recovery)
        append_encoded_step(lines, encoded, indent + "\t", step_macro)
        lines.append(f"{indent}}}")
        return
    # These encodings embed the memory expression in IMM, so recovery
    # surrounds expression evaluation as well as the operation body.
    dst = reg_info(insn.operands[0]) if insn.operands else None
    memory = None
    recovery_dst = "X86_REG_NONE"
    if (insn.mnemonic in {"mov", "movabs"} and len(insn.operands) == 2 and
            dst is not None and dst[2] and is_mem(insn.operands[1])):
        memory, recovery_dst = insn.operands[1], dst[0]
    elif insn.mnemonic in {"div", "idiv"} and is_mem(insn.operands[0]):
        memory, recovery_dst = insn.operands[0], "X86_RAX"
    if memory is not None:
        lines.append(f"{indent}if (!X86_SIM_L_READ_RECOVERY_MEM({mem_base_reg(memory)}, {recovery_dst}, {mem_aux(memory)}, x86_simm({c_u64(mem_disp(memory))}))) {{")
        append_encoded_step(lines, encoded, indent + "\t", step_macro)
        lines.append(f"{indent}}}")
        return
    append_encoded_step(lines, encoded, indent, step_macro)


def append_encoded_step(lines: list[str], encoded: EncodedInsn,
                        indent: str, step_macro: str) -> None:
    lines.append(
        f"{indent}{step_macro}("
        f"{encoded.op}, {encoded.dst}, {encoded.src}, "
        f"{encoded.flags}, {encoded.aux}, {encoded.imm});"
    )


def program_kind(item: dict) -> str:
    tags = set(item.get("tags", []))
    if "cgroup-skb" in tags or "cgroup_skb" in tags:
        return "cgroup_skb"
    if "tc" in tags:
        return "tc"
    return "xdp"


def load_benches(config_path: Path) -> list[Bench]:
    data = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    return [Bench(item["name"], program_kind(item)) for item in data["benchmarks"]]


def source_prelude(source: Path) -> str:
    text = source.read_text(encoding="utf-8")
    match = re.search(r'\nSEC\("[^"]+"\)\s+int\s+', text)
    if match is None:
        return ""
    prelude = text[:match.start()].strip()
    prelude = prelude.replace(
        '#include "include/native_helpers.h"',
        '#include "../../test/include/native_helpers.h"',
    )
    return prelude


def proof_kind_for_source(bench: Bench, source: Path) -> str:
    _ = source
    return bench.kind


def pop_release_groups(insns, incoming=()):
    """Fuse byte retirement only across uninterrupted register POPs before RET.

    Each POP reads the next allocated word, above every previously retired
    byte. No memory destination, SP destination or interior entry is allowed.
    """
    incoming = set(incoming)
    for insn in insns:
        if (insn.mnemonic in CC_AUX or insn.mnemonic in {'jmp', 'call'}) and insn.operands:
            if has_direct_branch_target(insn.operands[0]):
                incoming.add(branch_target(insn.operands[0]))
    groups = {}
    run = []
    for insn in insns:
        reg = reg_info(insn.operands[0]) if len(insn.operands) == 1 else None
        pop = (insn.mnemonic == 'pop' and reg is not None and
               reg[1:] == (64, 0) and reg[0] != 'X86_RSP' and not insn.reloc_symbol)
        if pop:
            if insn.addr in incoming:
                run = []
            run.append(insn)
        else:
            if insn.mnemonic == 'ret' and len(run) >= 2:
                groups[run[0].addr] = tuple(run)
            run = []
    return groups


def append_pop_release_group(lines, group):
    lines.extend(['\t{',
        '\t/* Consecutive native POPs read disjoint allocated words. */',
        '\t__s64 __x86_pop_release_from = X86_SIM_L_STACK_SP();'])
    for insn in group:
        lines.extend([f'\t/* 0x{insn.addr:x}: {c_comment(insn.raw)} */',
            f'\tX86_SIM_L_EXEC_POP_DEFER_BYTES({reg_info(insn.operands[0])[0]});'])
    lines.extend(['\tX86_SIM_L_RELEASE_STACK_BYTES_CALL(__x86_pop_release_from, X86_SIM_L_STACK_SP());',
                  '\t}'])


def frame_release_groups(insns, incoming, states, stack_storage, dispatches):
    """Collect monotone, unentered native epilogues with proved arena origins."""
    incoming = set(incoming)
    for insn in insns:
        if (insn.mnemonic in CC_AUX or insn.mnemonic in {'jmp', 'call'}) and insn.operands:
            if has_direct_branch_target(insn.operands[0]):
                incoming.add(branch_target(insn.operands[0]))
    regs = (*dict.fromkeys(r[0] for r in REGS.values()), 'X86_XMM0')
    rsp = regs.index('X86_RSP')
    groups, run, total = {}, [], 0
    for insn in insns:
        if insn.addr in incoming:
            run, total = [], 0
        reg = reg_info(insn.operands[0]) if len(insn.operands) == 1 else None
        pop = (insn.mnemonic == 'pop' and reg is not None and
               reg[1:] == (64, 0) and reg[0] != 'X86_RSP' and not insn.reloc_symbol)
        amount = None
        if (insn.mnemonic == 'add' and len(insn.operands) == 2 and
                insn.operands[0] == 'rsp' and not insn.reloc_symbol):
            try:
                value = parse_int(insn.operands[1])
                if 0 < value < (1 << 31):
                    amount = value
            except ValueError:
                pass
        if pop or amount is not None:
            run.append(insn)
            total += 8 if pop else amount
            continue
        if insn.mnemonic == 'ret' and run and insn.addr in dispatches:
            origins = [state.aliases[rsp] for state in states.get(run[0].addr, [])]
            if origins and all(type(origin) is int and
                               -stack_storage <= origin and origin + total + 8 <= 0
                               for origin in origins):
                groups[run[0].addr] = tuple([*run, insn])
        run, total = [], 0
    return groups


def append_frame_release_group(lines, group, states, stack_storage, dispatch):
    # Specialize the entire transfer/retirement region together. Each arm is
    # one of the statically proved incoming native stack origins; its address
    # assignment is an identity, not a new runtime condition or refusal.
    regs = (*dict.fromkeys(r[0] for r in REGS.values()), 'X86_XMM0')
    origins = sorted({state.aliases[regs.index('X86_RSP')]
                      for state in states.get(group[0].addr, [])})
    amount = sum(8 if insn.mnemonic in {'pop', 'ret'} else parse_int(insn.operands[1])
                 for insn in group)
    aligned = (origins and stack_storage % 8 == 0 and
               all(type(origin) is int and origin % 8 == 0 for origin in origins) and
               all(insn.mnemonic != 'add' or parse_int(insn.operands[1]) % 8 == 0
                   for insn in group))
    if not aligned:
        append_frame_release_body(lines, group, states, stack_storage, dispatch)
        return
    for i, origin in enumerate(origins):
        if len(origins) == 1:
            lines.append('\t{')
        elif i == len(origins) - 1:
            lines.append('\telse {')
        else:
            prefix = 'if' if i == 0 else 'else if'
            lines.append(f'\t{prefix} (X86_SIM_L_STACK_SP() == {origin}LL) {{')
        lines.append(f'\t__x86_rsp.ptr = (void *)(long){origin}LL; /* proved native SP */')
        flush = [f'\t__x86_stack_mem.q[{(off + stack_storage) // 8}U] = X86_SIM_L_UNSPECIFIED();'
                 for off in range(origin, origin + amount, 8)]
        append_frame_release_body(lines, group, states, stack_storage, dispatch, flush, defer_tags=True)
        lines.append('\t}')


def append_frame_release_body(lines, group, states, stack_storage, dispatch, fixed_flush=None, defer_tags=False):
    release = 'X86_SIM_L_STACK_RELEASE_DEFERRED' if defer_tags else 'X86_SIM_L_STACK_RELEASE_VALUES'
    pop = 'X86_SIM_L_EXEC_POP_DEFER_STACK' if defer_tags else 'X86_SIM_L_EXEC_POP_DEFER_BYTES'
    lines.extend(['\t{', '\t/* Monotone native epilogue; retire storage after its last read. */',
                  '\t__s64 __x86_frame_release_from = X86_SIM_L_STACK_SP();',
                  '#undef X86_SIM_L_STACK_RELEASE',
                  f'#define X86_SIM_L_STACK_RELEASE(OLD) {release}(OLD)'])
    for insn in group[:-1]:
        lines.append(f'\t/* 0x{insn.addr:x}: {c_comment(insn.raw)} */')
        if insn.mnemonic == 'pop':
            lines.append(f'\t{pop}({reg_info(insn.operands[0])[0]});')
        else:
            lines.append(f'\tX86_SIM_L_EXEC_ALU_IMM(X86_RSP, X86_WIDTH_64, X86_ALU_ADD, {c_u64(parse_int(insn.operands[1]))});')
    flush = fixed_flush if fixed_flush is not None else ['\tX86_SIM_L_RELEASE_STACK_BYTES_CALL(__x86_frame_release_from, X86_SIM_L_STACK_SP());']
    if defer_tags:
        flush = ['\tX86_SIM_L_STACK_VALUES_CALL_FRAME();', *flush]
    ret = fixed_stack_return(group[-1], states.get(group[-1].addr, []), stack_storage, dispatch)
    if ret is None:
        lines.extend(['\tX86_SIM_L_RET_POP();', *flush, f'\tgoto {dispatch};'])
    else:
        for line in ret:
            if line.strip().startswith('goto '):
                lines.extend(flush)
            lines.append(line)
    lines.extend(['#undef X86_SIM_L_STACK_RELEASE',
                  '#define X86_SIM_L_STACK_RELEASE(OLD) X86_SIM_L_STACK_RELEASE_FULL(OLD)', '\t}'])


def fixed_helper_stack_release(insn, states, stack_storage):
    """Specialize the existing helper's below-SP byte retirement at proved origins."""
    if (insn.mnemonic != 'call' or insn.reloc_symbol != 'bpf_map_lookup_elem' or
            not states or
            stack_storage <= 0 or stack_storage % 8):
        return None
    encoded = encode(insn, {})
    call = direct_step_statement(encoded)
    if encoded.op != 'X86_OP_CALL_HELPER' or call is None:
        return None
    regs = (*dict.fromkeys(r[0] for r in REGS.values()), 'X86_XMM0')
    origins = [state.aliases[regs.index('X86_RSP')] for state in states]
    if not all(type(origin) is int and -stack_storage <= origin <= 0 and
               origin % 8 == 0 for origin in origins):
        return None
    lines = [f'\t/* 0x{insn.addr:x}: {c_comment(insn.raw)} */']
    origins = sorted(set(origins))
    for i, origin in enumerate(origins):
        if len(origins) == 1:
            lines.append('\t{')
        elif i == len(origins) - 1:
            lines.append('\telse {')
        else:
            prefix = 'if' if i == 0 else 'else if'
            lines.append(f'\t{prefix} (X86_SIM_L_STACK_SP() == {origin}LL) {{')
        lines.append(f'\t__x86_rsp.ptr = (void *)(long){origin}LL; /* proved native SP */')
        stores = ' '.join(f'__x86_stack_mem.q[{word}U] = X86_SIM_L_UNSPECIFIED();'
                          for word in range((stack_storage + origin) // 8))
        # The selected readonly map helper already retires saved-cell facts
        # before register clobbers invoke STACK_RELEASE. RSP is unchanged and
        # these raw-byte writes cannot modify that separate saved-cell state.
        # Keep the byte retirement here; a second tag-prefix clear is redundant.
        lines.extend(['#undef X86_SIM_L_STACK_RELEASE',
            '#define X86_SIM_L_STACK_RELEASE(OLD) do { ' + stores +
            ' } while (0)',
            '\t' + call + ';',
            '#undef X86_SIM_L_STACK_RELEASE',
            '#define X86_SIM_L_STACK_RELEASE(OLD) X86_SIM_L_STACK_RELEASE_FULL(OLD)',
            '\t}'])
    return lines


def render_x86_subroutine(symbol: str, insns: list[NativeInsn],
                          call_functions: dict[int, str],
                          return_dispatches: dict[int, str],
                          rodata_idents: dict[str, str] | None = None,
                          targets: dict[int, frozenset[tuple[str, int]]] | None = None,
                          all_addrs: set[int] | None = None,
                          source_states=None, stack_storage=0, release_incoming=(),
                          countdown_branches=None) -> str:
    insns = annotated_fixed_count_ops(insns, isa=sys.modules[__name__])
    addrs = all_addrs or {insn.addr for insn in insns}
    next_addrs = {
        insn.addr: insns[index + 1].addr
        for index, insn in enumerate(insns[:-1])
    }
    incoming = set(call_functions) | set(release_incoming)
    incoming.update(addr for values in (targets or {}).values()
                    for kind, addr in values if kind == 'code')
    frames = frame_release_groups(insns, incoming, source_states or {}, stack_storage,
                                  return_dispatches)
    covered = {item.addr for group in frames.values() for item in group}
    groups = {addr: group for addr, group in pop_release_groups(insns, incoming).items()
              if not any(item.addr in covered for item in group)}
    groups.update(frames)
    skipped = {item.addr for group in groups.values() for item in group[1:]}
    lines = [f"\t/* native subroutine {c_comment(symbol)} */"]
    for insn in insns:
        if insn.addr in skipped:
            continue
        lines.append(f"x86_l_{insn.addr:x}:")
        if insn.addr in groups:
            if insn.addr in frames:
                group = frames[insn.addr]
                append_frame_release_group(lines, group, source_states or {}, stack_storage,
                                           return_dispatches[group[-1].addr])
            else:
                append_pop_release_group(lines, groups[insn.addr])
            continue
        fixed_helper = fixed_helper_stack_release(insn, (source_states or {}).get(insn.addr, []), stack_storage)
        if fixed_helper is not None:
            lines.extend(fixed_helper)
            continue
        fixed_store = fixed_partial_stack_store(insn, (source_states or {}).get(insn.addr, []), stack_storage)
        if fixed_store is not None:
            lines.extend(fixed_store)
            continue
        fixed_return = fixed_stack_return(insn, (source_states or {}).get(insn.addr, []),
                                          stack_storage, return_dispatches.get(insn.addr))
        if fixed_return is not None:
            lines.extend(fixed_return)
            continue
        if countdown_branches and insn.addr in countdown_branches:
            lines.append(countdown_branches[insn.addr])
            continue
        calls.append_branch_or_ret(lines, insn, addrs, subroutine=True,
                             next_addr=next_addrs.get(insn.addr),
                             call_functions=call_functions,
                             step_macro="X86_SIM_RUN_OP",
                             ret_statement=(f"X86_SIM_X86_SUB_RET({return_dispatches[insn.addr]});"
                                            if insn.addr in return_dispatches else ""),
                             rodata_idents=rodata_idents, targets=targets)
    lines.append("")
    return "\n".join(lines)


def fixed_stack_return(insn, states, stack_storage, dispatch):
    """Partially evaluate RET's existing reads at every proved SP origin."""
    if insn.mnemonic != 'ret' or not states or not dispatch:
        return None
    regs = (*dict.fromkeys(r[0] for r in REGS.values()), 'X86_XMM0')
    origins = [state.aliases[regs.index('X86_RSP')] for state in states]
    if not all(type(origin) is int for origin in origins):
        return None
    # Reconstruct a saved native target only when every incoming context at
    # this origin carries the same ReturnAddress fact. Different origins may
    # have different targets; an ambiguous or absent fact keeps the reads.
    targets = {}
    for origin, state in zip(origins, states):
        saved = getattr(state, 'pointers', {}).get(origin)
        target = None
        if (isinstance(saved, frozenset) and saved and
                all(isinstance(item, ReturnAddress) and type(item.target) is int
                    for item in saved)):
            values = {item.target for item in saved}
            if len(values) == 1:
                target = next(iter(values))
        targets.setdefault(origin, set()).add(target)
    origins = sorted(set(origins))
    if any(origin < -stack_storage or origin + 8 > 0 for origin in origins):
        return None
    lines = [f'\t/* 0x{insn.addr:x}: {c_comment(insn.raw)}; fixed native return slots */']
    for i, origin in enumerate(origins):
        if len(origins) == 1:
            lines.append('\t{')
        elif i == len(origins) - 1:
            # Every source call context has a listed origin.
            lines.append('\telse {')
        else:
            prefix = 'if' if i == 0 else 'else if'
            lines.append(f'\t{prefix} (X86_SIM_L_STACK_SP() == {origin}LL) {{')
        proved = targets[origin]
        if len(proved) == 1 and None not in proved:
            target = next(iter(proved))
            lines.append(f'\t\t__x86_sim_ret_addr = 0x{target:x}ULL; /* native saved return */')
        else:
            lines.extend([
                f'\t\t__x86_sim_ret_addr = X86_SIM_L_STACK_READ({origin}LL, X86_WIDTH_64);',
                f'\t\tstruct x86_sim_stack_value __x86_ret_value = X86_SIM_L_STACK_VALUES_READ({origin + stack_storage}ULL, X86_WIDTH_64);',
                '\t\tif (__x86_ret_value.tag == X86_SIM_TAG_CODE)',
                '\t\t\t__x86_sim_ret_addr = X86_SIM_L_CODE_RET_VALUE(__x86_ret_value.pointer);',
            ])
        lines.extend([
            f'\t\t__x86_rsp.ptr = KPROG_PTR_ADD64_BITS((void *)(long){origin}LL, +8);',
            f'\t\tX86_SIM_L_STACK_RELEASE({origin}LL);',
            f'\t\tgoto {dispatch};',
            '\t}',
        ])
    return lines


def fixed_partial_stack_store(insn, states, stack_storage):
    """Use byte addresses proved in every native call context.

    Partial stores invalidate overlapping pointer representatives and update
    only their byte lanes. Allocated bytes need no below-SP observations.
    """
    if (insn.mnemonic != 'mov' or len(insn.operands) != 2 or
            insn.reloc_symbol or not is_mem(insn.operands[0]) or not states):
        return None
    dst, src = insn.operands
    source = reg_info(src)
    width = operand_width(dst)
    if source is None or width not in (8, 16, 32) or source[1] != width:
        return None
    base, index, _, displacement = parse_mem_terms(dst)
    if base != 'X86_RSP' or index != 'X86_REG_NONE':
        return None
    regs = (*dict.fromkeys(r[0] for r in REGS.values()), 'X86_XMM0')
    origins = [state.aliases[regs.index('X86_RSP')] for state in states]
    if not all(type(origin) is int for origin in origins):
        return None
    origins = sorted(set(origins))
    offsets = [origin + displacement for origin in origins]
    if displacement < 0 or any(offset < -stack_storage or offset + width // 8 > 0
                               for offset in offsets):
        return None
    value = f'X86_SIM_L_READ_REG({source[0]})'
    if source[2]:
        value = f'({value} >> {source[2]})'
    lines = [f'\t/* 0x{insn.addr:x}: {c_comment(insn.raw)}; fixed allocated stack bytes */']
    for i, (origin, offset) in enumerate(zip(origins, offsets)):
        # The source analysis covers every call context. The last address is
        # therefore the remaining case, with no additional runtime rejection.
        if len(origins) > 1:
            if i == len(origins) - 1:
                lines.append('\telse {')
            else:
                prefix = 'if' if i == 0 else 'else if'
                lines.append(f'\t{prefix} (X86_SIM_L_STACK_SP() == {origin}LL) {{')
        indent = '\t\t' if len(origins) > 1 else '\t'
        lines.extend([
            f'{indent}X86_SIM_L_STACK_VALUES_ERASE({offset + stack_storage}ULL, {WIDTH_CONST[width]});',
            f'{indent}X86_SIM_L_STACK_WRITE_OWNED({offset}LL, {WIDTH_CONST[width]}, {value});'])
        if width == 32 and not source[2] and (offset + stack_storage) % 8 == 0:
            lines.append(
                f'{indent}X86_SIM_L_STACK_VALUES_SAVE({offset + stack_storage}ULL, X86_WIDTH_32, '
                f'X86_SIM_L_REG_VALUE({source[0]}), X86_SIM_L_REG_TAG({source[0]}));')
        if len(origins) > 1:
            lines.append('\t}')
    return lines


def singleton_register_tags(states, regs):
    """Return tags proved equal on every incoming native context."""
    if not states:
        return []
    result = []
    for n, reg in enumerate(regs):
        if reg == 'X86_XMM0':
            continue
        tags = states[0].tags[n]
        if tags and tags & (tags - 1) == 0 and all(s.tags[n] == tags for s in states):
            result.append((reg, tags.bit_length() - 1))
    return result


def render_program(name: str, insns: list[NativeInsn],
                   subfunctions: dict[str, list[NativeInsn]] | None = None,
                   kind: str = "xdp",
                   exit_addr: int | None = None,
                   source_prelude: str = "",
                   rodata16: dict[str, tuple[int, int] | bytes] | None = None,
                   program_section: str | None = None,
                   original_source: Path | None = None,
                   original_symbols: set[str] | None = None,
                   source_map_bindings: list[dict] | None = None,
                   trusted_map_bindings: list[dict] | None = None,
                   kernel_functions: dict | None = None) -> str:
    if (original_source is None)!=(original_symbols is None):
        raise ValueError("original source and ELF symbols must be supplied together")
    rodata16 = {symbol:value for symbol,value in (rodata16 or {}).items()
                if original_symbols is None or symbol not in original_symbols}
    trusted_map_bindings = trusted_map_bindings or []
    kernel_functions = kernel_functions or {}
    trusted_names, trusted_idents, source_pointers = memory_map_bindings(
        trusted_map_bindings, arch='x86')
    rodata16 = {symbol:value for symbol,value in rodata16.items() if symbol not in trusted_names}
    ret_statement = "X86_SIM_X86_RET();"
    insns = annotated_fixed_count_ops(insns, isa=sys.modules[__name__])
    subfunctions = {
        symbol: annotated_fixed_count_ops(fn_insns, isa=sys.modules[__name__])
        for symbol, fn_insns in (subfunctions or {}).items()
    }
    all_insns = [*insns, *(i for fn in subfunctions.values() for i in fn)]
    source_map_bindings = source_map_bindings or []
    for binding in source_map_bindings:
        symbol, proof_symbol = binding["native_symbol"], binding["proof_symbol"]
        if any(re.fullmatch(r"[A-Za-z_]\w*", item) is None for item in (symbol, proof_symbol)):
            raise ValueError("source-map symbols must be C identifiers")
        if symbol in source_pointers or binding["kind"] not in {1, 2}:
            raise ValueError("duplicate source-map identity or invalid source kind")
        if type(binding["source_insn"]) is not int or binding["source_insn"] < 0:
            raise ValueError("source-map instruction index must be nonnegative")
        offset = binding["value_offset"]
        if type(offset) is not int or offset < 0 or offset > 0xffffffff or (binding["kind"] == 1 and offset):
            raise ValueError("source-map value offset is invalid")
        source_pointers[symbol] = (binding["kind"] == 2, f"({proof_symbol} + {offset}ULL)")
    # A capsule can list maps unused by this particular entry. Annotate only
    # actual native relocations; never manufacture an unused program load.
    referenced = {i.reloc_symbol for i in all_insns}
    referenced.update(symbol for data in rodata16.values() for _, symbol in getattr(data, 'map_relocations', ()))
    source_pointers = {name:value for name,value in source_pointers.items()
                       if name not in trusted_names or name in referenced}
    used = referenced & source_pointers.keys()
    def source_annotations(body):
        return [replace(i, kernel_function=kernel_functions[i.reloc_symbol])
                if i.reloc_symbol in kernel_functions else
                replace(i, source_pointer=source_pointers[i.reloc_symbol])
                if i.reloc_symbol in source_pointers else i for i in body]
    insns = source_annotations(insns)
    subfunctions = {symbol: source_annotations(body) for symbol, body in subfunctions.items()}
    all_insns = [*insns, *(i for fn in subfunctions.values() for i in fn)]
    function_starts = {insns[0].addr, *(fn[0].addr for fn in subfunctions.values() if fn)}
    lowered_insns = lower_relative_tables(all_insns, rodata16, sys.modules[__name__], exit_addr, function_starts)
    lowered = {i.addr: i for i in lower_map_tables(lowered_insns, rodata16,
        sys.modules[__name__], exit_addr, function_starts, source_pointers)}
    insns = [lowered[i.addr] for i in insns if i.addr in lowered]
    subfunctions = {name: [lowered[i.addr] for i in body if i.addr in lowered]
                    for name, body in subfunctions.items()}
    all_insns = [*insns, *(i for fn in subfunctions.values() for i in fn)]
    referenced_after_lowering = {i.reloc_symbol for i in all_insns}
    if any((getattr(data, 'code_relocations', ()) or getattr(data, 'map_relocations', ()) or
            getattr(data, 'absolute_code_relocations', ())) and name in referenced_after_lowering
           for name, data in rodata16.items()):
        raise ValueError('readonly pointer relocation is referenced outside a lowered table')
    rodata16 = {name: data for name, data in rodata16.items()
                if not (getattr(data, 'code_relocations', ()) or getattr(data, 'map_relocations', ()) or
                        getattr(data, 'absolute_code_relocations', ())) or name in referenced_after_lowering}
    has_indirect = any(is_indirect_branch(i) for i in all_insns)
    targets = calls.indirect_targets(all_insns, exit_addr, {
        insns[0].addr, *(fn[0].addr for fn in subfunctions.values() if fn)
    }) if has_indirect else {}
    native_return_sites = set()
    return_sites_by_pc = {}
    stack_value_offsets = set()
    stack_value_reads = set()
    pure_scalar_probe_offsets = set()
    scalar_cell_offsets = set()
    probe_scalar_exclude_offsets = set()
    source_states = {}
    stack_bytes = check_definedness(all_insns, targets, exit_addr,
        sys.modules[__name__], return_sites=native_return_sites,
        stack_value_offsets=stack_value_offsets, return_sites_by_pc=return_sites_by_pc,
        packet_abi=kind != "raw", stack_value_reads=stack_value_reads, incoming_states=source_states,
        pure_scalar_probe_offsets=pure_scalar_probe_offsets, scalar_cell_offsets=scalar_cell_offsets,
        probe_scalar_exclude_offsets=probe_scalar_exclude_offsets)
    if kind == "raw":
        if not program_section:
            raise ValueError("raw context requires its real BPF program section")
        section = f'SEC({json.dumps(program_section)})'
        ctx_type = "void *"
        declare = "X86_SIM_ENTRY_RAW(ctx);"
    elif kind == "tc":
        section = 'SEC("tc")'
        ctx_type = "struct __sk_buff *"
        declare = "X86_SIM_ENTRY_SKB(ctx);"
    elif kind == "cgroup_skb":
        section = 'SEC("cgroup_skb/egress")'
        ctx_type = "struct __sk_buff *"
        declare = "X86_SIM_ENTRY_SKB(ctx);"
    elif kind == "xdp":
        section = 'SEC("xdp")'
        ctx_type = "struct xdp_md *"
        declare = "X86_SIM_ENTRY_XDP(ctx);"
    else:
        raise ValueError(f"unknown native entry ABI: {kind}")
    if program_section:
        section = f'SEC({json.dumps(program_section)})'
    addrs = {insn.addr for insn in all_insns}
    return_targets = {exit_addr} if exit_addr is not None else set()
    if exit_addr is not None:
        addrs.add(exit_addr)
    subroutine_label_by_addr = {
        fn_insns[0].addr: f"x86_l_{fn_insns[0].addr:x}"
        for symbol, fn_insns in subfunctions.items()
        if fn_insns
    }
    # The existing ABI analysis follows actual saved ReturnAddress values.
    # Helper fallthroughs are not produced by the modeled native CALL/RET.
    return_dispatches, dispatch_cases = {}, {}
    for body in subfunctions.values():
        for insn in body:
            if insn.mnemonic == 'ret' or (insn.mnemonic == 'jmp' and is_helper_symbol(insn.reloc_symbol)):
                # Unknown saved values retain the complete finite dispatch.
                cases = tuple(sorted(return_sites_by_pc.get(insn.addr) or native_return_sites))
                label = dispatch_cases.setdefault(cases, f'x86_sim_ret_dispatch_{insn.addr:x}')
                return_dispatches[insn.addr] = label
    has_stack = any(
        insn.mnemonic in {"push", "pop"} or
        "[rsp" in insn.raw.lower() or
        "[rbp" in insn.raw.lower()
        for fn_insns in [insns, *subfunctions.values()]
        for insn in fn_insns
    ) or bool(stack_bytes or subfunctions)
    next_addrs = {
        insn.addr: insns[index + 1].addr
        for index, insn in enumerate(insns[:-1])
    }
    rodata16 = rodata16 or {}
    rodata_idents = rodata_ident_map(rodata16)
    sim_header = "../x86_sim_local_bpf.h"
    lines: list[str] = []
    if has_stack:
        lines.append('#define X86_SIM_ENABLE_STACK 1')
        lines.append(f'#define X86_SIM_STACK_BYTES {max(1,(stack_bytes+7)//8*8)}U')
    stack_storage = max(1, (stack_bytes + 7) // 8 * 8) if has_stack else 1
    # Unwritten cells start scalar and can only be erased, never acquire a
    # cache fact. An unknown destination retains the complete enumeration.
    stack_value_words = range((stack_storage + 7) // 8) if None in stack_value_offsets else sorted(
        (offset + stack_storage) // 8 for offset in stack_value_offsets
        if -stack_storage <= offset <= -8 and offset % 8 == 0)
    # Auxiliary cells represent values read by the native instruction stream.
    # An unknown read keeps the complete set of possible written cells.
    if None not in stack_value_reads:
        stack_value_words = [i for i in stack_value_words if i * 8 - stack_storage in stack_value_reads]
    if pure_scalar_probe_offsets:
        stack_value_words = [i for i in stack_value_words if i * 8 - stack_storage not in pure_scalar_probe_offsets]
    # Alternative storage layout for B whose frame exceeds the BPF stack:
    # cells holding only scalars live in private stack storage.
    scalar_value_words = [i for i in stack_value_words if i * 8 - stack_storage not in scalar_cell_offsets]
    if scalar_value_words != list(stack_value_words):
        lines.append('#ifdef KPROG_X86_SCALAR_CELL_STORAGE')
        lines.append('#define X86_SIM_STACK_VALUE_WORDS(M) ' +
                     ' '.join(f'M({i})' for i in scalar_value_words))
        lines.append('#else')
    lines.append('#define X86_SIM_STACK_VALUE_WORDS(M) ' +
                 ' '.join(f'M({i})' for i in stack_value_words))
    if scalar_value_words != list(stack_value_words):
        lines.append('#endif')
    probe_excluded_words = sorted({
        (off + stack_storage) // 8 for off in probe_scalar_exclude_offsets
        if -stack_storage <= off <= -8 and off % 8 == 0
    } & set(stack_value_words))
    if probe_excluded_words:
        cond = ' && '.join(f'((I) != {i})' for i in probe_excluded_words)
        lines.append(f'#define X86_SIM_STACK_SAVED_SCALAR_PRESENT(I) ({cond})')
    if original_source is not None:
        lines.extend(['#define LICENSE __x86_original_license',
                      f'#include {json.dumps(str(original_source.resolve()))}',
                      '#undef LICENSE'])
    lines.extend([
        f'#include "{sim_header}"',
        "",
    ])
    if has_indirect or subfunctions or kernel_functions:
        lines.extend([
            '#if defined(__bpf__) || defined(__BPF__)',
            'static __attribute__((always_inline)) inline void',
            '__x86_sim_unresolved_indirect_target(void) {',
            '\tasm volatile("call -1" ::: "r0", "r1", "r2", "r3", "r4", "r5", "memory");',
            '}',
            '#else',
            'extern void __x86_sim_unresolved_indirect_target(void)',
            '\t__attribute__((error("indirect target was not eliminated by specialization")));',
            '#endif',
            '',
        ])
    if source_prelude:
        lines.append(source_prelude.rstrip())
        lines.append("")
    lines.extend(kfunc_codegen.declarations(kernel_functions))
    for symbol in sorted(KERNEL_DATA_SYMBOLS & referenced):
        lines.append(f'extern const void {symbol} __ksym;')
    lines.extend(memory_map_declarations(trusted_names, trusted_idents, referenced,
                                         arch='x86'))
    if source_map_bindings:
        for binding in source_map_bindings:
            lines.append(f'extern __u8 {binding["proof_symbol"]}[] __ksym;')
        objects = [{key: binding[key] for key in ("native_symbol", "source_insn", "proof_symbol")}
                   for binding in source_map_bindings]
        metadata = json.dumps(dict(version=1, objects=objects), separators=(",", ":"))
        lines.append('static const char __x86_source_map_metadata[] SEC(".native_lab.source_maps") = '
                     + json.dumps(metadata) + ';')
        lines.append("")
    rodata_objects = []
    readonly_values = []
    for index, (symbol, ident) in enumerate(rodata_idents.items()):
        value = rodata16[symbol]
        if not isinstance(value, bytes):
            lo, hi = value
            value = lo.to_bytes(8, "little") + hi.to_bytes(8, "little")
        if not value:
            raise ValueError(f"empty native readonly extent: {symbol}")
        section_name = f".rodata.native.{index}"
        values = ", ".join(f"0x{byte:02x}" for byte in value)
        lines.append(f'static const __u8 {ident}[{len(value)}] SEC("{section_name}") __attribute__((aligned(16))) = {{{values}}};')
        readonly_values.append((ident, value))
        rodata_objects.append(dict(proof_section=section_name, proof_symbol=ident,
                                   native_symbol=symbol, size=len(value)))
    if rodata_idents:
        metadata = json.dumps(dict(version=1, objects=rodata_objects), separators=(",", ":"))
        lines.append('static const char __x86_rodata_metadata[] SEC(".native_lab.rodata") = '
                     + json.dumps(metadata) + ';')
        lines.append("")
    lines.extend(readonly_load_declarations(readonly_values))
    lines.extend(x86_address_provenance_declarations())
    if subfunctions and not has_indirect:
        _ctx_by_pc = {}
        for (_, _pc), _st in source_states.items():
            _ctx_by_pc.setdefault(_pc, []).append(_st)
        _need_ret_ptr = {
            addr for cases in dispatch_cases if len(cases) > 1 for addr in cases
        }
        for body in subfunctions.values():
            for insn in body:
                if insn.addr in return_dispatches:
                    if fixed_stack_return(insn, _ctx_by_pc.get(insn.addr, []), stack_storage, return_dispatches[insn.addr]) is None:
                        _need_ret_ptr.update(return_sites_by_pc.get(insn.addr) or native_return_sites)
        ret_site_addrs = sorted(_need_ret_ptr)
    else:
        ret_site_addrs = []
    if ret_site_addrs:
        # Keep pushed native return addresses as read-only .rodata pointers so
        # Linux's widen_imprecise_scalars() at shared bpf_iter_num_next
        # checkpoints cannot widen a saved return address across call sites.
        init_vals = ", ".join(f"0x{addr:x}ULL" for addr in ret_site_addrs)
        cases_c = "\n".join(
            f"\tcase 0x{addr:x}ULL: return &__x86_sim_ret_sites[{idx}];"
            for idx, addr in enumerate(ret_site_addrs)
        )
        lines.extend([
            '#if defined(__bpf__) || defined(__BPF__)',
            f'const __u64 __x86_sim_ret_sites[{len(ret_site_addrs)}] SEC(".rodata.kprog_ret") __attribute__((used, aligned(8))) = {{{init_vals}}};',
            'static __always_inline const __u64 *__x86_sim_ret_site_ptr(__u64 addr)',
            '{',
            '\tswitch (addr) {',
            cases_c,
            '\tdefault: return (const __u64 *)0;',
            '\t}',
            '}',
            '#define X86_SIM_L_CODE_RET_VALUE(PTR) (*(const __u64 *)(PTR))',
            '#undef X86_SIM_L_CALL_PUSH',
            '#define X86_SIM_L_CALL_PUSH(RETURN_ADDR) \\',
            '\tdo { \\',
            '\t\t__u64 __x86_call_return = (__u64)(RETURN_ADDR); \\',
            '\t\tconst __u64 *__x86_ret_slot = __x86_sim_ret_site_ptr(__x86_call_return); \\',
            '\t\t__x86_rsp.ptr = KPROG_PTR_ADD64_BITS(__x86_rsp.ptr, -8); \\',
            '\t\tX86_SIM_L_STACK_WRITE((__s64)(long)__x86_rsp.ptr, X86_WIDTH_64, __x86_call_return); \\',
            '\t\tif (__x86_ret_slot) \\',
            '\t\t\tX86_SIM_L_STACK_VALUES_SAVE( \\',
            '\t\t\t\tX86_SIM_L_STACK_INDEX((__s64)(long)__x86_rsp.ptr), \\',
            '\t\t\t\tX86_WIDTH_64, (void *)__x86_ret_slot, X86_SIM_TAG_CODE); \\',
            '\t} while (0)',
            '#undef X86_SIM_L_RET_POP',
            '#define X86_SIM_L_RET_POP() \\',
            '\tdo { \\',
            '\t\t__x86_sim_ret_addr = X86_SIM_L_STACK_READ( \\',
            '\t\t\t(__s64)(long)__x86_rsp.ptr, X86_WIDTH_64); \\',
            '\t\tstruct x86_sim_stack_value __x86_ret_value = \\',
            '\t\t\tX86_SIM_L_STACK_VALUES_READ( \\',
            '\t\t\t\tX86_SIM_L_STACK_INDEX((__s64)(long)__x86_rsp.ptr), \\',
            '\t\t\t\tX86_WIDTH_64); \\',
            '\t\tif (__x86_ret_value.tag == X86_SIM_TAG_CODE) \\',
            '\t\t\t__x86_sim_ret_addr = X86_SIM_L_CODE_RET_VALUE(__x86_ret_value.pointer); \\',
            '\t\t__x86_rsp.ptr = KPROG_PTR_ADD64_BITS(__x86_rsp.ptr, +8); \\',
            '\t\tX86_SIM_L_STACK_RELEASE((__s64)(long)__x86_rsp.ptr - 8); \\',
            '\t} while (0)',
            '#else',
            '#define X86_SIM_L_CODE_RET_VALUE(PTR) ((__u64)(long)(PTR))',
            '#endif',
            '',
        ])
    else:
        lines.append('#define X86_SIM_L_CODE_RET_VALUE(PTR) ((__u64)(long)(PTR))')
    lines.extend(['#include ' + json.dumps(str(REPO_ROOT / "kprog/x86/x86_sim_inline.h")), ''])
    instruction_declarations = len(lines)
    lines.extend([
        section,
        f"int {name}_x86_sim_xdp({ctx_type}ctx)",
        "{",
        f"\t{declare}",
        "\tX86_SIM_BIND_INLINE();",
    ])
    loop_incoming = function_starts | native_return_sites | {
        addr for values in targets.values() for kind, addr in values if kind == "code"}
    pop_incoming = set(loop_incoming)
    for item in all_insns:
        if (item.mnemonic in CC_AUX or item.mnemonic in {'jmp', 'call'}) and item.operands:
            if has_direct_branch_target(item.operands[0]):
                pop_incoming.add(branch_target(item.operands[0]))
    countdown_branches = x86_countdown_branches(all_insns, isa=sys.modules[__name__],
        incoming=loop_incoming)
    fill_calls = x86_bounded_fill_calls(
        all_insns, isa=sys.modules[__name__], incoming=loop_incoming,
        use_probe=('X86_SIM_L_DECLARE_SKB(' not in declare and 'X86_SIM_L_DECLARE_XDP(' not in declare))
    countdown_branches.update(fill_calls)
    if any('__x86_sim_zero_4096' in v for v in fill_calls.values()):
        lines[instruction_declarations:instruction_declarations] = [
            '#if defined(__bpf__) || defined(__BPF__)',
            'const __u8 __x86_sim_zero_4096[4097] SEC(".rodata.kprog_zero") __attribute__((used, aligned(8))) = { [4096] = 1 };',
            '#endif',
            '',
        ]
    copies = x86_scalar_copy_loops(insns, isa=sys.modules[__name__])
    zero_tails = x86_stack_string_zero_tails(insns, copies, source_states, isa=sys.modules[__name__])
    dead_copy_flags = x86_dead_copy_flags(insns, copies, isa=sys.modules[__name__])
    components = x86_component_remainders(insns, copies, isa=sys.modules[__name__])
    captures = {fact.get('capture', fact['copy']): fact for fact in components.values()}
    caps = x86_unsigned_caps(insns, isa=sys.modules[__name__]) if not subfunctions else {}
    cap_skips = {addr for cap in caps.values() for addr in cap[:2]}
    cap_skips.update(i.addr for cap in caps.values() if len(cap) > 4 for i in cap[4:6])
    for fact in captures.values():
        pc = fact['copy']
        lines.append(f"	__u32 __x86_component_{pc:x}_space = 0, __x86_component_{pc:x}_request = 0;")
    # A fixed context read uses the immutable entry base when every native
    # call context proves the same effective byte address, including spills.
    context_states = {}
    for (_, pc), state in source_states.items():
        context_states.setdefault(pc, []).append(state)
    regs = (*dict.fromkeys(r[0] for r in REGS.values()), 'X86_XMM0')
    scalar_low_word = x86_dead_reload_upper_bits(insns, isa=sys.modules[__name__])
    for insn in insns:
        if kind == 'raw' and insn.mnemonic == 'mov' and len(insn.operands) == 2 and not insn.reloc_symbol:
            dst = reg_info(insn.operands[0])
            if dst and dst[1:] in {(32, 0), (64, 0)} and is_mem(insn.operands[1]) and operand_width(insn.operands[1]) == dst[1]:
                base, index, _, offset = parse_mem_terms(insn.operands[1])
                states = context_states.get(insn.addr, [])
                if base in regs and index == 'X86_REG_NONE' and states:
                    origins = [s.aliases[regs.index(base)] for s in states]
                    if all(isinstance(v, EntryPointer) and v == origins[0] for v in origins):
                        offset = (origins[0].offset + offset + (1 << 63)) % (1 << 64) - (1 << 63)
                        if -32768 <= offset <= 32767:
                            lines.extend([f'x86_l_{insn.addr:x}:',
                                f'	/* 0x{insn.addr:x}: {c_comment(insn.raw)} */',
                                f'	X86_SIM_L_WRITE_REG_WIDTH({dst[0]}, X86_SIM_L_CTX_FIXED_LOAD(ctx, {offset}, {WIDTH_CONST[dst[1]]}), {WIDTH_CONST[dst[1]]});'])
                            continue
        if insn.addr in captures:
            fact = captures[insn.addr]
            name = f"__x86_component_{fact['copy']:x}"
            if 'capture' in fact:
                lines.append(f"x86_l_{insn.addr:x}:")
            lines.extend([
                (f"	{name}_request = (__u32)X86_SIM_L_READ_REG({fact['capture_request']});" if 'capture' in fact else
                 f"	{name}_request = (__u32)X86_SIM_L_READ_REG({fact['bound']}) + 1U;"),
                (f"	{name}_space = {fact['initial']}U - {name}_request;" if 'initial' in fact else
                 f"	{name}_space = (__u32)X86_SIM_L_READ_REG({fact.get('capture_capacity', fact['remaining'])}) - {name}_request;"),
                f'	asm volatile("" : "+r"({name}_space));',
            ])
        if insn.addr in copies:
            append_x86_scalar_copy(lines, copies[insn.addr], isa=sys.modules[__name__], dead_flags=dead_copy_flags[insn.addr])
        if insn.addr in cap_skips:
            continue
        label = f"x86_l_{insn.addr:x}"
        if insn.addr not in captures or 'capture' not in captures[insn.addr]:
            lines.append(f"{label}:")
        # These stores are identities on every incoming path. Keep each
        # constant at the instruction entry so all handler tag reads can use
        # it, including address reads, without altering later tag writes.
        for reg, tag in singleton_register_tags(context_states.get(insn.addr, []), regs):
            lines.append(f"\tX86_SIM_L_REG_TAG_SET(KPROG_X86_GPR_CELL({reg}), {tag}U);")
        if insn.addr in caps:
            append_x86_unsigned_cap(lines, insn, caps[insn.addr], isa=sys.modules[__name__],
                                    rodata_idents=rodata_idents)
            continue
        if insn.addr in components:
            append_x86_component_sub(lines, components[insn.addr])
            continue
        if insn.addr in countdown_branches:
            lines.append(countdown_branches[insn.addr])
            continue
        fixed_helper = fixed_helper_stack_release(insn, context_states.get(insn.addr, []), stack_storage)
        if fixed_helper is not None:
            lines.extend(fixed_helper)
            continue
        fixed_store = fixed_partial_stack_store(insn, context_states.get(insn.addr, []), stack_storage)
        if fixed_store is not None:
            lines.extend(fixed_store)
            continue
        scalar_load = scalar_recovered_load(insn, context_states.get(insn.addr, []),
                isa=sys.modules[__name__], scalar_tag=SOURCE_TAG_SCALAR)
        fixed_stack = []
        if scalar_load is not None:
            lines.extend([f'\t/* 0x{insn.addr:x}: {c_comment(insn.raw)} */', scalar_load])
        elif append_x86_fixed_stack_load(fixed_stack, insn, context_states.get(insn.addr, []),
                isa=sys.modules[__name__], stack_bytes=stack_bytes,
                scalar_low_word=insn.addr in scalar_low_word,
                stack_value_words=stack_value_words,
                scalar_value_words=scalar_value_words):
            # The native label and any existing capture precede this operation.
            lines.extend(fixed_stack[1:])
        else:
            calls.append_branch_or_ret(lines, insn, addrs,
                                 next_addr=next_addrs.get(insn.addr),
                                 call_functions=subroutine_label_by_addr,
                                 ret_statement=ret_statement,
                                 return_targets=return_targets,
                                 rodata_idents=rodata_idents, targets=targets)
        if insn.addr in zero_tails:
            counter, byte, last, *guard = zero_tails[insn.addr]
            condition = f"X86_SIM_L_READ_REG({counter}) == {last}ULL"
            if guard:
                source, origin = guard[0]
                condition += (f" && X86_SIM_L_REG_TAG({source}) == X86_SIM_TAG_STACK"
                              f" && (__s64)(long)X86_SIM_L_REG_VALUE({source}) == {origin}LL")
            lines.extend([
                f"	if ({condition})",
                f"		X86_SIM_RUN_OP(X86_OP_MOV_IMM, {byte}, X86_REG_NONE, X86_WIDTH_32, 0, 0ULL);",
            ])
    if exit_addr is not None:
        lines.append(f"x86_l_{exit_addr:x}:")
        lines.append("\t/* native-link entry fallthrough exit */")
        lines.append(f"\t{ret_statement}")
    if subfunctions:
        for symbol, fn_insns in subfunctions.items():
            lines.append(render_x86_subroutine(
                symbol, fn_insns, subroutine_label_by_addr, return_dispatches,
                rodata_idents, targets, addrs, context_states, stack_storage, pop_incoming,
                countdown_branches=countdown_branches))
        for cases, label in dispatch_cases.items():
            lines.extend([f"{label}:", "\tswitch (__x86_sim_ret_addr) {"])
            for addr in cases:
                lines.append(f"\tcase 0x{addr:x}ULL: goto x86_l_{addr:x};")
            lines.extend(["\tdefault: __x86_sim_unresolved_indirect_target();", "\t}", ""])
    lines.extend(["}", "", "X86_SIM_LICENSE();", ""])
    if scalar_value_words != list(stack_value_words):
        # Words named outside #ifndef KPROG_X86_SCALAR_CELL_STORAGE stay declared.
        active_lines, skip_scalar = [], False
        for _ln in lines:
            if _ln == '#ifndef KPROG_X86_SCALAR_CELL_STORAGE':
                skip_scalar = True
            elif skip_scalar and _ln in ('#else', '#endif'):
                skip_scalar = False
            elif not skip_scalar:
                active_lines.append(_ln)
        named = {int(i) for i in re.findall(r"\bX86_SIM_L_SV_(?:TAG_GET|TAG|PTR)\((\d+)\)", "\n".join(active_lines))}
        kept = sorted(set(scalar_value_words) | (named & set(stack_value_words)))
        at = lines.index('#ifdef KPROG_X86_SCALAR_CELL_STORAGE') + 1
        dense_defs = [
            '#define X86_SIM_STACK_VALUE_WORDS(M) ' + ' '.join(f'M({i})' for i in kept),
            '#define X86_SIM_L_SV_DENSE_SLOTS 1',
            f'#define X86_SIM_L_SV_TAGWORDS {max(1, (len(kept) + 15) // 16)}U',
            *(f'#define X86_SIM_L_SV_SLOT_{w} {idx}U' for idx, w in enumerate(kept)),
        ]
        lines[at:at + 1] = dense_defs
        if at < instruction_declarations:
            instruction_declarations += len(dense_defs) - 1
    opcodes = sorted(set(re.findall(r"\bX86_SIM_RUN_OP(?:_SUB)?\(\s*(X86_OP_\w+)", "\n".join(lines))))
    lines[instruction_declarations:instruction_declarations] = [
        f"X86_SIM_DECLARE_INSTRUCTION(__x86_instruction_{op}, {op})" for op in opcodes
    ] + [""]
    return "\n".join(lines)


def write_one(bench: Bench, source_dir: Path, out_dir: Path, proof_object_dir: Path) -> Path:
    name = bench.name
    insns, subfunctions, exit_addr, rodata16 = parse_proof_object_program(name, proof_object_dir)
    if not insns:
        raise ValueError(f"{name}: no native instructions parsed")
    output = out_dir / f"{name}.bpf.c"
    source = source_dir / f"{name}.bpf.c"
    prelude = source_prelude(source) if source_dir == STAGE2_PROGRAMS else ""
    kind = proof_kind_for_source(bench, source) if source_dir == STAGE2_PROGRAMS else bench.kind
    output.write_text(render_program(name, insns, subfunctions,
                                     kind=kind,
                                     exit_addr=exit_addr,
                                     source_prelude=prelude,
                                     rodata16=rodata16))
    return output


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--micro-programs", type=Path)
    parser.add_argument("--output-dir", type=Path, default=OUT_DIR)
    parser.add_argument("--proof-object-dir", type=Path, default=PROOF_OBJECT_DIR)
    parser.add_argument("--config", type=Path, default=CONFIG)
    parser.add_argument("--only", nargs="*", help="optional micro benchmark stem list")
    args = parser.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    source_dir = args.micro_programs or (STAGE2_PROGRAMS if "stage2" in args.config.stem else MICRO_PROGRAMS)
    only = set(args.only or [])
    written: list[Path] = []
    for bench in load_benches(args.config):
        if only and bench.name not in only:
            continue
        written.append(write_one(bench, source_dir, args.output_dir, args.proof_object_dir))

    for path in written:
        print(path)
    print(f"generated {len(written)} proof sources")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
