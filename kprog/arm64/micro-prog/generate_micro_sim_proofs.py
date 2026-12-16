#!/usr/bin/env python3
"""Generate hardcoded arm64-simulator verifier artifacts from micro native code."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import OrderedDict, deque
from dataclasses import dataclass, replace
from pathlib import Path

import yaml

from generated_arm64_cc_decode import COND
from generated_arm64_decode import ALU, BITFIELD, MOD, SHIFT
from generated_arm64_helper_idents import HELPER_IDENTS


REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "kprog"))
from arm64_abi import collect_layout
from arm64_tag_layout import live_tag_word_definitions
from verifier_shaping import Arm64CallReturnShaping
from verifier_shaping import (readonly_copy_declarations, arm64_stack_aliases_excluded, Arm64RangeProvenance, append_bounded_copy, color_stack_words,
                              memory_map_bindings, memory_map_declarations, arm64_counted_region_plan, arm64_dead_state_at_joins)
calls = Arm64CallReturnShaping(sys.modules[__name__])
OUT_DIR = Path(__file__).resolve().parent
MICRO_PROGRAMS = REPO_ROOT / "micro" / "programs"
STAGE2_PROGRAMS = REPO_ROOT / "kprog" / "test"
CONFIG = REPO_ROOT / "micro" / "config" / "micro_pure_jit.yaml"
PROOF_OBJECT_DIR = OUT_DIR / "build" / "native-link"

WIDTH_CONST = {1: "ARM64_WIDTH_8", 2: "ARM64_WIDTH_16", 4: "ARM64_WIDTH_32", 8: "ARM64_WIDTH_64"}

# ALU/SHIFT/MOD/BITFIELD mnemonic-to-code tables come from the generated
# module (kprog/formal/arm64_decode_spec.json); the condition mnemonic-to-code
# table from kprog/formal/arm64_cc_decode_spec.json; the BPF helper-ident
# table from kprog/formal/arm64_helper_idents_spec.json. All imported at the
# top.
GPR_WRITE_OPS = {
    "add", "sub", "and", "bic", "eor", "orr", "orn",
    "adds", "subs", "ands", "bics", "adrp",
    "mov", "movk", "lsl", "lsr", "asr", "ror",
    "madd", "msub", "mul", "umull", "umulh", "umaddl", "smaddl", "udiv",
    "mvn", "neg", "cneg", "extr", "ubfx", "sbfx", "ubfiz", "bfxil", "bfi",
    "rev", "rev16", "sxtb", "sxth", "sxtw", "ldr", "ldur", "ldaxr", "ldxr", "ldrb", "ldurb", "ldrh", "ldurh",
    "ldrsb", "ldrsh", "ldrsw",
    "ldp", "stlxr", "stxr", 'ldclr', 'ldclra', 'ldclrab', 'ldclrah', 'ldclral', 'ldclralb', 'ldclralh', 'ldclrb', 'ldclrh', 'ldclrl', 'ldclrlb', 'ldclrlh', 'ldset', 'ldseta', 'ldsetab', 'ldsetah', 'ldsetal', 'ldsetalb', 'ldsetalh', 'ldsetb', 'ldseth', 'ldsetl', 'ldsetlb', 'ldsetlh', 'stclr', 'stclrb', 'stclrh', 'stclrl', 'stclrlb', 'stclrlh', 'stset', 'stsetb', 'stseth', 'stsetl', 'stsetlb', 'stsetlh', 'ldadd', 'ldadda', 'ldaddab', 'ldaddah', 'ldaddal', 'ldaddalb', 'ldaddalh', 'ldaddb', 'ldaddh', 'ldaddl', 'ldaddlb', 'ldaddlh', 'stadd', 'staddb', 'staddh', 'staddl', 'staddlb', 'staddlh', "csel", "cinc", "cinv", "csinc", "csinv", "csneg", "cset", "csetm",
}


@dataclass(frozen=True)
class Bench:
    name: str
    symbol: str
    kind: str


@dataclass(frozen=True)
class NativeInsn:
    addr: int
    mnemonic: str
    operands: tuple[str, ...]
    raw: str
    reloc_symbol: str | None = None
    reloc_addend: int = 0
    source_pointer: tuple[bool, str] | None = None


@dataclass(frozen=True)
class MemRef:
    base: str
    index: str
    mod: str
    shift: int
    offset: int
    flags: int


@dataclass(frozen=True)
class Encoded:
    op: str
    dst: str = "ARM64_REG_NONE"
    src: str = "ARM64_REG_NONE"
    src2: str = "ARM64_REG_NONE"
    src3: str = "ARM64_REG_NONE"
    width: str = "ARM64_WIDTH_64"
    aux: str = "0"
    imm: str = "0"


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
            out[name] = data[offset:offset + size]
        return out


def split_operands(text: str) -> tuple[str, ...]:
    parts: list[str] = []
    cur: list[str] = []
    depth = 0
    for ch in text:
        if ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append("".join(cur).strip())
            cur = []
            continue
        cur.append(ch)
    if cur:
        parts.append("".join(cur).strip())
    return tuple(parts)


def parse_flat_instructions(text: str) -> list[NativeInsn]:
    insns: list[NativeInsn] = []
    insn_re = re.compile(r"^\s*([0-9a-f]+):\s+[0-9a-f]{8}\s+\t([a-z0-9.]+)\s*(.*)$")
    for line in text.splitlines():
        reloc = re.search(r"\bR_AARCH64_[A-Z0-9_]+\s+(\S+)", line)
        if reloc is not None and insns:
            expression = reloc.group(1)
            suffix = re.search(r"([+-])0x([0-9a-fA-F]+)$", expression)
            symbol = expression[:suffix.start()] if suffix else expression
            addend = (int(suffix[2], 16) * (-1 if suffix[1] == '-' else 1)) if suffix else 0
            insns[-1] = NativeInsn(
                insns[-1].addr,
                insns[-1].mnemonic,
                insns[-1].operands,
                insns[-1].raw,
                symbol,
                addend,
            )
            continue
        m_insn = insn_re.match(line)
        if not m_insn:
            continue
        operands = m_insn.group(3).split("//", 1)[0].strip()
        asm = f"{m_insn.group(2)} {operands}".strip()
        addr = int(m_insn.group(1), 16)
        insns.append(NativeInsn(addr, m_insn.group(2), split_operands(operands), asm))
    return [normalize_alias(insn) for insn in insns]


def parse_native_linked_program(
    bench: Bench,
    proof_object_dir: Path,
) -> tuple[OrderedDict[str, list[NativeInsn]], dict[str, bytes | tuple[int, int]]]:
    symbol = bench.symbol
    proof_obj = proof_object_dir / f"{bench.name}.proof.o"
    if not proof_obj.is_file():
        raise RuntimeError(f"missing proof object for {bench.name}: {proof_obj}")
    rodata16 = load_rodata_blobs(proof_obj)
    disasm = subprocess.run(
        ["aarch64-linux-gnu-objdump", "-dr", str(proof_obj)],
        cwd=REPO_ROOT, check=True, text=True, stdout=subprocess.PIPE,
    )
    insns = parse_flat_instructions(disasm.stdout)
    if not insns:
        raise RuntimeError(f"{bench.name}: no arm64 native-link instructions parsed")
    return OrderedDict([(symbol, insns)]), rodata16


def branch_target(operand: str) -> int:
    return int(operand.split()[0], 16)


def program_kind(item: dict) -> str:
    tags = set(item.get("tags", []))
    if "cgroup-skb" in tags or "cgroup_skb" in tags:
        return "cgroup_skb"
    if "tc" in tags:
        return "tc"
    return "xdp"


def default_program_symbol(item: dict) -> str:
    name = item["name"]
    tags = set(item.get("tags", []))
    if "stage2" in tags:
        return name
    if "cgroup-skb" in tags or "cgroup_skb" in tags or "tc" in tags:
        return f"{name}_prog"
    return f"{name}_xdp"


def load_benches(config_path: Path) -> list[Bench]:
    data = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    return [
        Bench(item["name"], default_program_symbol(item), program_kind(item))
        for item in data["benchmarks"]
    ]


KFUNC_VOID_NAMES = frozenset({
    'bpf_preempt_disable',
    'bpf_preempt_enable',
    'bpf_rcu_read_lock',
    'bpf_rcu_read_unlock',
})


def is_kfunc_symbol(symbol: str | None) -> bool:
    return symbol in KFUNC_VOID_NAMES


def is_helper_symbol(symbol: str | None) -> bool:
    return bool(symbol and symbol in HELPER_IDENTS.values())


def c_comment(text: str) -> str:
    return text.replace("*/", "* /")


def source_prelude(source: Path) -> str:
    text = source.read_text(encoding="utf-8")
    match = re.search(r'\nSEC\("[^"]+"\)\s+int\s+', text)
    if match is None:
        return ""
    prelude = text[:match.start()].strip()
    return prelude.replace(
        '#include "include/native_helpers.h"',
        '#include "../../test/include/native_helpers.h"',
    )


def c_u64(value: int) -> str:
    return f"{value & 0xffffffffffffffff}ULL"


def c_ptr_u64(expr: str) -> str:
    return f"((__u64)(long){expr})"


def parse_imm(text: str) -> int:
    text = text.strip()
    if not text.startswith("#"):
        raise ValueError(f"expected immediate: {text}")
    return int(text[1:], 0)


def parse_shifted_imm(parts: tuple[str, ...], index: int) -> int:
    value = parse_imm(parts[index])
    if index + 1 >= len(parts):
        return value
    mod, shift = parse_modifier(parts, index + 1)
    if mod != "ARM64_MOD_LSL":
        raise ValueError(f"unsupported immediate modifier: {', '.join(parts[index + 1:])}")
    return value << shift


def reg_const(reg: str) -> str:
    reg = reg.strip().lower()
    if reg in {"xzr", "wzr"}:
        return "ARM64_XZR"
    if reg in {"sp", "wsp"}:
        return "ARM64_SP"
    m = re.fullmatch(r"[xw]([0-9]|[12][0-9]|30)", reg)
    if not m:
        raise ValueError(f"unsupported register: {reg}")
    return f"ARM64_X{m.group(1)}"


def reg_width(reg: str) -> int:
    return 4 if reg.strip().lower().startswith("w") else 8


def width_const(width: int) -> str:
    return WIDTH_CONST[width]


def parse_modifier(parts: tuple[str, ...], index: int) -> tuple[str, int]:
    if index >= len(parts):
        return "ARM64_MOD_NONE", 0
    text = ", ".join(parts[index:]).strip().lower()
    m_shift = re.fullmatch(r"(lsl|lsr|asr|ror)\s+#(0x[0-9a-f]+|[0-9]+)", text)
    if m_shift:
        return MOD[m_shift.group(1)], int(m_shift.group(2), 0)
    m_ext = re.fullmatch(r"(uxtw|sxtw|uxth|sxth|uxtb|sxtb|uxtx|sxtx)(?:\s+#(0x[0-9a-f]+|[0-9]+))?", text)
    if m_ext:
        extension, shift = m_ext.group(1), int(m_ext.group(2) or "0", 0)
        if shift > 4:
            raise ValueError(f"invalid AArch64 extend shift: {text}")
        # ExtendReg takes min(source-size, operand-size); full-size extensions
        # have the same active bits as LSL, including W-form truncation.
        return MOD["lsl" if extension in {"uxtx", "sxtx"} else extension], shift
    raise ValueError(f"unsupported operand modifier: {text}")


def parse_mem(parts: tuple[str, ...], index: int) -> MemRef:
    text = parts[index].strip().lower()
    post = 0
    flags = 0
    if index + 1 < len(parts) and parts[index + 1].strip().startswith("#"):
        post = parse_imm(parts[index + 1])
        flags |= 2
    pre = text.endswith("!")
    if pre:
        text = text[:-1]
        flags |= 1
    m = re.fullmatch(r"\[(.*)\]", text)
    if not m:
        raise ValueError(f"unsupported memory operand: {parts[index]}")
    inner = split_operands(m.group(1))
    base = reg_const(inner[0])
    offset = post if post else 0
    idx = "ARM64_REG_NONE"
    mod = "ARM64_MOD_NONE"
    shift = 0
    if len(inner) >= 2:
        if inner[1].startswith("#"):
            offset = parse_imm(inner[1])
        else:
            idx = reg_const(inner[1])
            mod, shift = parse_modifier(inner, 2)
    return MemRef(base, idx, mod, shift, offset, flags)


def mem_aux(mem: MemRef) -> str:
    flag_expr = "0"
    if mem.flags == 1:
        flag_expr = "ARM64_MEM_PRE"
    elif mem.flags == 2:
        flag_expr = "ARM64_MEM_POST"
    return f"ARM64_AUX_MEM({mem.index}, {mem.mod}, {mem.shift}, {flag_expr})"


def reg_or_imm(text: str) -> bool:
    return text.strip().startswith("#")


def rodata_ident_map(rodata16: dict[str, bytes | tuple[int, int]]) -> dict[str, str]:
    return {symbol: f"__arm64_rodata_{index}" for index, symbol in enumerate(rodata16)}


def c_ident(prefix: str, value: str, index: int) -> str:
    ident = re.sub(r"[^A-Za-z0-9_]", "_", value)
    ident = re.sub(r"_+", "_", ident).strip("_")
    if not ident or ident[0].isdigit():
        ident = f"{prefix}_{ident}"
    return f"{ident}_{index}"


def normalize_alias(insn: NativeInsn) -> NativeInsn:
    """Normalize aliases before both ABI/CFG analysis and operation encoding."""
    op, ops = insn.mnemonic, insn.operands
    if op in {"movz", "movn"}:
        if len(ops) not in {2, 3} or ops[0].lower() in {"sp", "wsp"}:
            raise ValueError(f"invalid move-wide operands: {insn.raw}")
        reg_const(ops[0])
        bits = 8 * reg_width(ops[0])
        immediate, shift = parse_imm(ops[1]), 0
        if len(ops) == 3:
            suffix = re.fullmatch(r"lsl\s+#(0x[0-9a-f]+|[0-9]+)", ops[2].lower())
            if not suffix:
                raise ValueError(f"invalid move-wide shift: {insn.raw}")
            shift = int(suffix[1], 0)
        if not 0 <= immediate <= 0xffff or shift % 16 or not 0 <= shift < bits:
            raise ValueError(f"invalid move-wide immediate or column: {insn.raw}")
        value = immediate << shift
        if op == "movn":
            value = ~value
        value &= (1 << bits) - 1
        return replace(insn, mnemonic="mov", operands=(ops[0], f"#{value:#x}"))
    if op == "negs":
        if len(ops) not in {2, 3} or any(reg.lower() in {"sp", "wsp"} for reg in ops[:2]):
            raise ValueError(f"invalid NEGS operands: {insn.raw}")
        if len(ops) == 3 and not re.fullmatch(r"(?:lsl|lsr|asr)\s+#(?:0x[0-9a-f]+|[0-9]+)", ops[2].lower()):
            raise ValueError(f"invalid NEGS modifier: {insn.raw}")
        mod, shift = parse_modifier(ops, 2)
        if (mod not in {"ARM64_MOD_NONE", "ARM64_MOD_LSL", "ARM64_MOD_LSR", "ARM64_MOD_ASR"}
                or reg_width(ops[0]) != reg_width(ops[1]) or shift >= 8 * reg_width(ops[0])):
            raise ValueError(f"invalid NEGS shift or register width: {insn.raw}")
        zero = "wzr" if reg_width(ops[0]) == 4 else "xzr"
        return replace(insn, mnemonic="subs", operands=(ops[0], zero, *ops[1:]))
    return insn


def encode(insn: NativeInsn, rodata_idents: dict[str, str], reloc_idents: dict[str, str]) -> Encoded:
    insn = normalize_alias(insn)
    op = insn.mnemonic
    ops = insn.operands
    if op in {"nop", "bti"}:
        return Encoded("ARM64_OP_NOP")
    if op == "adrp":
        if not insn.reloc_symbol:
            raise ValueError(f"unsupported adrp without relocation: {insn.raw}")
        if insn.source_pointer is not None:
            return Encoded("ARM64_OP_ADRP_GOT", reg_const(ops[0]), imm=c_ptr_u64(insn.source_pointer[1]))
        if insn.reloc_symbol in rodata_idents:
            return Encoded(
                "ARM64_OP_ADRP_RODATA",
                reg_const(ops[0]),
                imm=c_ptr_u64(f"((const __u8 *){rodata_idents[insn.reloc_symbol]} + {insn.reloc_addend})")
                    if insn.reloc_addend else c_ptr_u64(rodata_idents[insn.reloc_symbol]),
            )
        if is_helper_symbol(insn.reloc_symbol):
            raise ValueError(f"unsupported adrp helper relocation: {insn.raw}")
        reloc_ident = reloc_idents.get(insn.reloc_symbol, insn.reloc_symbol)
        return Encoded("ARM64_OP_ADRP_GOT", reg_const(ops[0]),
                       imm=c_ptr_u64(f"&{reloc_ident}"))
    if op == "mov":
        dst, src = ops[0], ops[1]
        if src.startswith("#"):
            return Encoded("ARM64_OP_MOV_IMM", reg_const(dst), width=width_const(reg_width(dst)), imm=c_u64(parse_shifted_imm(ops, 1)))
        return Encoded("ARM64_OP_MOV_REG", reg_const(dst), reg_const(src), width=width_const(reg_width(dst)))
    if op == "movk":
        shift = 0
        if len(ops) > 2:
            mod, shift = parse_modifier(ops, 2)
            if mod != "ARM64_MOD_LSL":
                raise ValueError(f"unsupported movk shift: {insn.raw}")
        return Encoded("ARM64_OP_MOVK", reg_const(ops[0]), width=width_const(reg_width(ops[0])),
                       aux=f"ARM64_AUX_MOVK({shift})", imm=c_u64(parse_imm(ops[1])))
    if op in ALU:
        width = width_const(reg_width(ops[0]))
        aux = f"ARM64_AUX_ALU({ALU[op]}, ARM64_MOD_NONE, 0)"
        if reg_or_imm(ops[2]):
            return Encoded("ARM64_OP_ALU_IMM", reg_const(ops[0]), reg_const(ops[1]), width=width,
                           aux=aux, imm=c_u64(parse_shifted_imm(ops, 2)))
        mod, shift = parse_modifier(ops, 3)
        aux = f"ARM64_AUX_ALU({ALU[op]}, {mod}, {shift})"
        return Encoded("ARM64_OP_ALU_REG", reg_const(ops[0]), reg_const(ops[1]), reg_const(ops[2]),
                       width=width, aux=aux)
    if op in SHIFT:
        width = width_const(reg_width(ops[0]))
        if ops[2].startswith("#"):
            return Encoded("ARM64_OP_SHIFT_IMM", reg_const(ops[0]), reg_const(ops[1]), width=width,
                           aux=f"ARM64_AUX_SHIFT({SHIFT[op]})", imm=c_u64(parse_imm(ops[2])))
        return Encoded("ARM64_OP_SHIFT_REG", reg_const(ops[0]), reg_const(ops[1]), reg_const(ops[2]),
                       width=width, aux=f"ARM64_AUX_SHIFT({SHIFT[op]})")
    if op in {"madd", "msub"}:
        return Encoded("ARM64_OP_MADD" if op == "madd" else "ARM64_OP_MSUB",
                       reg_const(ops[0]), reg_const(ops[1]), reg_const(ops[2]), reg_const(ops[3]),
                       width=width_const(reg_width(ops[0])))
    if op in {"mul", "umull", "umulh", "udiv"}:
        op_const = {"mul": "ARM64_OP_MUL", "umull": "ARM64_OP_UMULL", "umulh": "ARM64_OP_UMULH", "udiv": "ARM64_OP_UDIV"}[op]
        return Encoded(op_const, reg_const(ops[0]), reg_const(ops[1]), reg_const(ops[2]),
                       width=width_const(reg_width(ops[0])))
    if op == "umaddl":
        return Encoded("ARM64_OP_UMADDL", reg_const(ops[0]), reg_const(ops[1]), reg_const(ops[2]), reg_const(ops[3]),
                       width="ARM64_WIDTH_64")
    if op == "smaddl":
        return Encoded("ARM64_OP_SMADDL", reg_const(ops[0]), reg_const(ops[1]), reg_const(ops[2]), reg_const(ops[3]),
                       width="ARM64_WIDTH_64")
    if op in {"mvn", "neg"}:
        mod, shift = parse_modifier(ops, 2)
        return Encoded("ARM64_OP_MVN" if op == "mvn" else "ARM64_OP_NEG",
                       reg_const(ops[0]), reg_const(ops[1]), width=width_const(reg_width(ops[0])),
                       aux=f"ARM64_AUX_ALU(0, {mod}, {shift})")
    if op == "cneg":
        return Encoded("ARM64_OP_CNEG", reg_const(ops[0]), reg_const(ops[1]),
                       width=width_const(reg_width(ops[0])), aux=COND[ops[2]])
    if op == "orn":
        mod, shift = parse_modifier(ops, 3)
        return Encoded("ARM64_OP_ORN_REG", reg_const(ops[0]), reg_const(ops[1]), reg_const(ops[2]),
                       width=width_const(reg_width(ops[0])),
                       aux=f"ARM64_AUX_ALU(0, {mod}, {shift})")
    if op == "extr":
        return Encoded("ARM64_OP_EXTR", reg_const(ops[0]), reg_const(ops[1]), reg_const(ops[2]),
                       width=width_const(reg_width(ops[0])), imm=c_u64(parse_imm(ops[3])))
    if op in BITFIELD:
        return Encoded("ARM64_OP_BITFIELD", reg_const(ops[0]), reg_const(ops[1]),
                       width=width_const(reg_width(ops[0])),
                       aux=f"ARM64_AUX_BITFIELD({BITFIELD[op]}, {parse_imm(ops[2])}, {parse_imm(ops[3])})")
    if op in {"rev", "rev16", "sxtb", "sxth", "sxtw"}:
        op_const = {"rev": "ARM64_OP_REV", "rev16": "ARM64_OP_REV16", "sxtb": "ARM64_OP_SXTB", "sxth": "ARM64_OP_SXTH", "sxtw": "ARM64_OP_SXTW"}[op]
        return Encoded(op_const, reg_const(ops[0]), reg_const(ops[1]), width=width_const(reg_width(ops[0])))
    if op in {"ldr", "ldur", "ldaxr", "ldxr", "ldrb", "ldurb", "ldrh", "ldurh"}:
        width = 1 if op in {"ldrb", "ldurb"} else 2 if op in {"ldrh", "ldurh"} else reg_width(ops[0])
        mem = parse_mem(ops, 1)
        return Encoded("ARM64_OP_LOAD", reg_const(ops[0]), mem.base, mem.index,
                       width=width_const(width), aux=mem_aux(mem), imm=c_u64(mem.offset))
    if op == "ldrsb":
        mem = parse_mem(ops, 1)
        return Encoded("ARM64_OP_LDRSB", reg_const(ops[0]), mem.base, mem.index,
                       width=width_const(reg_width(ops[0])), aux=mem_aux(mem), imm=c_u64(mem.offset))
    if op == "ldrsh":
        mem = parse_mem(ops, 1)
        return Encoded("ARM64_OP_LDRSH", reg_const(ops[0]), mem.base, mem.index,
                       width=width_const(reg_width(ops[0])), aux=mem_aux(mem), imm=c_u64(mem.offset))
    if op == "ldrsw":
        mem = parse_mem(ops, 1)
        return Encoded("ARM64_OP_LDRSW", reg_const(ops[0]), mem.base, mem.index,
                       width=width_const(reg_width(ops[0])), aux=mem_aux(mem), imm=c_u64(mem.offset))
    if op == "ldp":
        mem = parse_mem(ops, 2)
        width = reg_width(ops[0])
        return Encoded("ARM64_OP_LDP", reg_const(ops[0]), reg_const(ops[1]), mem.base, mem.index,
                       width=width_const(width), aux=mem_aux(mem), imm=c_u64(mem.offset))
    if op in {"str", "stur", "strb", "sturb", "strh", "sturh"}:
        width = 1 if op in {"strb", "sturb"} else 2 if op in {"strh", "sturh"} else reg_width(ops[0])
        mem = parse_mem(ops, 1)
        return Encoded("ARM64_OP_STORE", mem.base, reg_const(ops[0]), mem.index,
                       width=width_const(width), aux=mem_aux(mem), imm=c_u64(mem.offset))
    if op == "stp":
        mem = parse_mem(ops, 2)
        width = reg_width(ops[0])
        return Encoded("ARM64_OP_STP", mem.base, reg_const(ops[0]), reg_const(ops[1]), mem.index,
                       width=width_const(width), aux=mem_aux(mem), imm=c_u64(mem.offset))
    if op in {'ldadd', 'ldadda', 'ldaddab', 'ldaddah', 'ldaddal', 'ldaddalb', 'ldaddalh', 'ldaddb', 'ldaddh', 'ldaddl', 'ldaddlb', 'ldaddlh', 'ldclr', 'ldclra', 'ldclrab', 'ldclrah', 'ldclral', 'ldclralb', 'ldclralh', 'ldclrb', 'ldclrh', 'ldclrl', 'ldclrlb', 'ldclrlh', 'ldset', 'ldseta', 'ldsetab', 'ldsetah', 'ldsetal', 'ldsetalb', 'ldsetalh', 'ldsetb', 'ldseth', 'ldsetl', 'ldsetlb', 'ldsetlh', 'stadd', 'staddb', 'staddh', 'staddl', 'staddlb', 'staddlh', 'stclr', 'stclrb', 'stclrh', 'stclrl', 'stclrlb', 'stclrlh', 'stset', 'stsetb', 'stseth', 'stsetl', 'stsetlb', 'stsetlh'}:
        store_only = op.startswith("st")
        mem = parse_mem(ops, 1 if store_only else 2)
        stem = op[:-1] if op.endswith(("b", "h")) else op
        width = 1 if op.endswith("b") else 2 if op.endswith("h") else reg_width(ops[0])
        order = (1 if stem[5:] in {"a", "al"} and not store_only else 0) | (2 if stem[5:] in {"l", "al"} else 0)
        family = "LDADD" if "add" in stem else "LDSET" if "set" in stem else "LDCLR"
        return Encoded("ARM64_OP_" + family, "ARM64_XZR" if store_only else reg_const(ops[1]),
                       reg_const(ops[0]), mem.base, width=width_const(width), aux=str(order))
    if op in {"stlxr", "stxr"}:
        mem = parse_mem(ops, 2)
        width = reg_width(ops[1])
        return Encoded("ARM64_OP_STLXR", reg_const(ops[0]), reg_const(ops[1]), mem.base,
                       width=width_const(width), aux=mem_aux(mem), imm=c_u64(insn.addr))
    if op in {"cmp", "tst"}:
        width = width_const(reg_width(ops[0]))
        imm = ops[1].startswith("#")
        mod, shift = ("ARM64_MOD_NONE", 0) if imm else parse_modifier(ops, 2)
        aux = f"ARM64_AUX_ALU(0, {mod}, {shift})"
        op_const = ("ARM64_OP_CMP_IMM" if imm else "ARM64_OP_CMP_REG") if op == "cmp" else \
                   ("ARM64_OP_TST_IMM" if imm else "ARM64_OP_TST_REG")
        return Encoded(op_const, reg_const(ops[0]), "ARM64_REG_NONE" if imm else reg_const(ops[1]),
                       width=width, aux=aux, imm=c_u64(parse_shifted_imm(ops, 1)) if imm else "0")
    if op == "cmn" and ops[1].startswith("#"):
        return Encoded("ARM64_OP_CMN_IMM", reg_const(ops[0]),
                       width=width_const(reg_width(ops[0])),
                       imm=c_u64(parse_shifted_imm(ops, 1)))
    if op == "cmn":
        mod, shift = parse_modifier(ops, 2)
        return Encoded("ARM64_OP_CMN_REG", reg_const(ops[0]), reg_const(ops[1]),
                       width=width_const(reg_width(ops[0])),
                       aux=f"ARM64_AUX_ALU(0, {mod}, {shift})")
    if op == "subs" and ops[2].startswith("#"):
        return Encoded("ARM64_OP_SUBS_IMM", reg_const(ops[0]), reg_const(ops[1]),
                       width=width_const(reg_width(ops[0])),
                       imm=c_u64(parse_shifted_imm(ops, 2)))
    if op == "subs":
        mod, shift = parse_modifier(ops, 3)
        return Encoded("ARM64_OP_SUBS_REG", reg_const(ops[0]), reg_const(ops[1]), reg_const(ops[2]),
                       width=width_const(reg_width(ops[0])),
                       aux=f"ARM64_AUX_ALU(0, {mod}, {shift})")
    if op == "adds" and ops[2].startswith("#"):
        return Encoded("ARM64_OP_ADDS_IMM", reg_const(ops[0]), reg_const(ops[1]),
                       width=width_const(reg_width(ops[0])),
                       imm=c_u64(parse_shifted_imm(ops, 2)))
    if op == "adds":
        mod, shift = parse_modifier(ops, 3)
        return Encoded("ARM64_OP_ADDS_REG", reg_const(ops[0]), reg_const(ops[1]), reg_const(ops[2]),
                       width=width_const(reg_width(ops[0])),
                       aux=f"ARM64_AUX_ALU(0, {mod}, {shift})")
    if op == "bics" and ops[0] in {"wzr", "xzr"}:
        mod, shift = parse_modifier(ops, 3)
        return Encoded("ARM64_OP_TST_BIC_REG", reg_const(ops[1]), reg_const(ops[2]),
                       width=width_const(reg_width(ops[1])),
                       aux=f"ARM64_AUX_ALU(0, {mod}, {shift})")
    if op == "bics":
        mod, shift = parse_modifier(ops, 3)
        return Encoded("ARM64_OP_BICS_REG", reg_const(ops[0]), reg_const(ops[1]), reg_const(ops[2]),
                       width=width_const(reg_width(ops[0])),
                       aux=f"ARM64_AUX_ALU(0, {mod}, {shift})")
    if op == "ands":
        if ops[2].startswith("#"):
            return Encoded("ARM64_OP_ANDS_IMM", reg_const(ops[0]), reg_const(ops[1]),
                           width=width_const(reg_width(ops[0])),
                           imm=c_u64(parse_shifted_imm(ops, 2)))
        mod, shift = parse_modifier(ops, 3)
        return Encoded("ARM64_OP_ANDS_REG", reg_const(ops[0]), reg_const(ops[1]), reg_const(ops[2]),
                       width=width_const(reg_width(ops[0])),
                       aux=f"ARM64_AUX_ALU(0, {mod}, {shift})")
    if op == "ccmp":
        imm = ops[1].startswith("#")
        op_const = "ARM64_OP_CCMP_IMM" if imm else "ARM64_OP_CCMP_REG"
        return Encoded(op_const, reg_const(ops[0]), "ARM64_REG_NONE" if imm else reg_const(ops[1]),
                       width=width_const(reg_width(ops[0])),
                       aux=f"ARM64_AUX_CCMP({COND[ops[3]]}, {parse_imm(ops[2])})",
                       imm=c_u64(parse_imm(ops[1])) if imm else "0")
    if op in {"csel", "cinc", "cset", "csetm"}:
        if op == "cset":
            return Encoded("ARM64_OP_CSET", reg_const(ops[0]), width=width_const(reg_width(ops[0])), aux=COND[ops[1]])
        if op == "csetm":
            return Encoded("ARM64_OP_CSETM", reg_const(ops[0]), width=width_const(reg_width(ops[0])), aux=COND[ops[1]])
        op_const = "ARM64_OP_CSEL" if op == "csel" else "ARM64_OP_CINC"
        src2 = reg_const(ops[2]) if op == "csel" else "ARM64_REG_NONE"
        return Encoded(op_const, reg_const(ops[0]), reg_const(ops[1]), src2,
                       width=width_const(reg_width(ops[0])), aux=COND[ops[-1]])
    if op == "cinv":
        return Encoded("ARM64_OP_CINV", reg_const(ops[0]), reg_const(ops[1]),
                       width=width_const(reg_width(ops[0])), aux=COND[ops[2]])
    if op == "csinv":
        return Encoded("ARM64_OP_CSINV", reg_const(ops[0]), reg_const(ops[1]), reg_const(ops[2]),
                       width=width_const(reg_width(ops[0])), aux=COND[ops[3]])
    if op == "csinc":
        return Encoded("ARM64_OP_CSINC", reg_const(ops[0]), reg_const(ops[1]), reg_const(ops[2]),
                       width=width_const(reg_width(ops[0])), aux=COND[ops[3]])
    if op == "csneg":
        return Encoded("ARM64_OP_CSNEG", reg_const(ops[0]), reg_const(ops[1]), reg_const(ops[2]),
                       width=width_const(reg_width(ops[0])), aux=COND[ops[3]])
    raise ValueError(f"unsupported arm64 instruction: {insn.raw}")


def label(addr: int) -> str:
    return f"arm64_l_{addr:x}"


def target_register(reg: str) -> int | None:
    match = re.fullmatch(r"[xw]([0-9]|[12][0-9]|30)", reg)
    return int(match.group(1)) if match else None


def render_program(name: str, symbol: str, functions: OrderedDict[str, list[NativeInsn]],
                   kind: str, prelude: str = "",
                   rodata16: dict[str, bytes | tuple[int, int]] | None = None,
                   linked_exit: bool = False, program_section: str | None = None,
                   original_source: Path | None = None,
                   original_symbols: set[str] | None = None,
                   source_map_bindings: list[dict] | None = None,
                   trusted_map_bindings: list[dict] | None = None) -> str:
    if (original_source is None) != (original_symbols is None):
        raise ValueError("original source and ELF-defined symbol set must be supplied together")
    rodata16 = {symbol: value for symbol, value in (rodata16 or {}).items()
                if original_symbols is None or symbol not in original_symbols}
    trusted_map_bindings = trusted_map_bindings or []
    trusted_names, trusted_idents, source_pointers = memory_map_bindings(
        trusted_map_bindings, arch='arm64')
    rodata16 = {symbol: value for symbol, value in rodata16.items() if symbol not in trusted_names}
    source_map_bindings = source_map_bindings or []
    proof_symbols = set()
    for binding in source_map_bindings:
        native, proof = binding["native_symbol"], binding["proof_symbol"]
        offset = binding["value_offset"]
        source_pointers[native] = (binding["kind"] == 2, f"({proof} + {offset}ULL)")
        proof_symbols.add(proof)
    functions = OrderedDict((fn, [replace(insn, source_pointer=source_pointers[insn.reloc_symbol])
        if insn.reloc_symbol in source_pointers else insn for insn in body]) for fn, body in functions.items())
    entry_insns = functions.get(symbol)
    all_insns = [insn for fn in functions.values() for insn in fn]
    referenced = {insn.reloc_symbol for insn in all_insns}
    all_addrs = {insn.addr for insn in all_insns}
    next_by_addr = {
        insns[index].addr: insns[index + 1].addr
        for insns in functions.values()
        for index in range(len(insns) - 1)
    }
    targets_by_addr = calls.indirect_targets(all_insns)
    stack_reads = set()
    stack_accesses = {}
    source_states = {}
    stack_min, stack_max, payload_offsets = collect_layout(all_insns, targets_by_addr, sys.modules[__name__], stack_reads=stack_reads, stack_accesses=stack_accesses, source_states=source_states)
    returns_by_addr = calls.return_targets(all_insns, targets_by_addr)
    return_addrs = sorted(next_by_addr[insn.addr] for insn in all_insns
                          if insn.mnemonic in {"bl", "blr"})
    return_addrs = sorted(set(return_addrs) |
                         {branch_target(i.operands[1]) for i in all_insns if i.mnemonic == "adr"} |
                         {v for values in targets_by_addr.values() for k, v in values if k == "code"})
    uses_stack = bool(return_addrs) or any("[sp" in insn.raw.lower() for insn in all_insns)
    if kind == "raw":
        if not program_section:
            raise ValueError("raw context requires its real BPF program section")
        section, ctx, entry = f'SEC({json.dumps(program_section)})', 'void *', 'ARM64_SIM_ENTRY_RAW(ctx);'
    else:
        section, ctx, entry = {
            "xdp": ('SEC("xdp")', "struct xdp_md *", "ARM64_SIM_ENTRY_XDP(ctx);"),
            "tc": ('SEC("tc")', "struct __sk_buff *", "ARM64_SIM_ENTRY_SKB(ctx);"),
            "cgroup_skb": ('SEC("cgroup_skb/egress")', "struct __sk_buff *", "ARM64_SIM_ENTRY_SKB(ctx);"),
        }[kind]
    lines: list[str] = []
    if arm64_stack_aliases_excluded(all_insns, targets_by_addr, isa=sys.modules[__name__]):
        lines.append("#define ARM64_SIM_STACK_NO_OPAQUE_ALIASES 1")
    for addr, targets in sorted(returns_by_addr.items()):
        cases = ' '.join(f'case 0x{target:x}ULL: goto {label(target)};' for target in sorted(targets))
        lines.append(f'#define ARM64_SIM_RET_CASES_{addr:x} {cases}')
    if uses_stack:
        stack_bias = ((-min(0, stack_min) + 7) // 8) * 8
        stack_bytes = max(8, ((stack_bias + max(0, stack_max) + 7) // 8) * 8)
        lines.extend(live_tag_word_definitions(stack_bytes, stack_bias, stack_reads, packed=True))
        read_offsets = {i * 8 - stack_bias for i in range((stack_bytes + 7) // 8)
                        if None in stack_reads or i * 8 - stack_bias in stack_reads}
        stack_live_after = {}
        cells = color_stack_words(stack_accesses, read_offsets, stack_live_after)
        wide_cells = {cells[off] for access in stack_accesses.values() if access.get('wide_read')
                      for off in (read_offsets if None in access['reads'] else access['reads']) if off in cells}
        scalar32_cells = set(cells.values()) - wide_cells
        if scalar32_cells:
            narrow = " || ".join(f"((I) == {cell})" for cell in sorted(scalar32_cells))
            lines.append("#define ARM64_SIM_STACK_POINTER_TYPE(I) " +
                         f"__typeof__(__builtin_choose_expr({narrow}, (__u32)0, (__u64)0))")
        probe_helpers = {
            "bpf_probe_read", "bpf_probe_read_user", "bpf_probe_read_kernel",
            "bpf_probe_read_str", "bpf_probe_read_user_str", "bpf_probe_read_kernel_str",
            "bpf_copy_from_user",
        }
        states_by_pc = {}
        for state_key, st in source_states.items():
            states_by_pc.setdefault(state_key[1], []).append(st)
        probe_target_words = set()
        for ins in all_insns:
            if ins.mnemonic == "bl" and ins.reloc_symbol in probe_helpers:
                for st in states_by_pc.get(ins.addr, ()):
                    dst = st.aliases[0]
                    sz = st.maxima[1]
                    offs = dst.offsets if hasattr(dst, "offsets") else ({dst} if type(dst) is int else set())
                    for o in offs:
                        if sz is not None:
                            for w in range((o // 8) * 8, ((o + sz + 7) // 8) * 8, 8):
                                if 0 <= w + stack_bias < stack_bytes:
                                    probe_target_words.add((w + stack_bias) // 8)
                        elif o % 8 == 0 and 0 <= o + stack_bias < stack_bytes:
                            probe_target_words.add((o + stack_bias) // 8)
        if probe_target_words:
            excluded = " || ".join(f"(__a64_ss_idx == {w}ULL)" for w in sorted(probe_target_words))
            lines.append(f"#define ARM64_SIM_STACK_SAVED_SCALAR_PRESENT(INDEX) ({{ __u64 __a64_ss_idx = (__u64)(INDEX); !({excluded}); }})")
        lines.extend(["#define ARM64_SIM_ENABLE_STACK 1",
                      f"#define ARM64_SIM_STACK_BIAS {stack_bias}LL",
                      f"#define ARM64_SIM_STACK_BYTES {stack_bytes}U",
                      "#define ARM64_SIM_STACK_POINTER_WORDS(M) " +
                      " ".join(f"M({i})" for i in sorted(set(cells.values()))),
                      "#define ARM64_SIM_STACK_POINTER_BINDINGS(M) " +
                      " ".join(f"M({(off + stack_bias) // 8},{cell})" for off, cell in cells.items())])
        if payload_offsets is not None:
            # Keep only private stack/outer-return identity payloads. Unknown
            # alias/copy extents use the complete layout from the C header.
            indexes = [(off + stack_bias) // 8 for off in payload_offsets
                       if None in stack_reads or off in stack_reads]
            present = " || ".join(f"((__u64)(INDEX) == {index}ULL)" for index in indexes) or "0"
            rank = " + ".join(f"((__u64)(INDEX) > {index}ULL)" for index in indexes) or "0ULL"
            lines.extend([
                f"#define ARM64_SIM_STACK_PAYLOAD_WORDS {max(1, len(indexes))}U",
                f"#define ARM64_SIM_L_STACK_PAYLOAD_LOAD(INDEX) (({present}) ? __a64_stack_payload[({rank})] : 0ULL)",
                f"#define ARM64_SIM_L_STACK_PAYLOAD_STORE(INDEX, VALUE) do {{ if ({present}) __a64_stack_payload[({rank})] = (VALUE); }} while (0)",
            ])
    if return_addrs:
        lines.append("#define ARM64_SIM_RETURN_CASES \\")
        for idx, addr in enumerate(return_addrs):
            tail = " \\" if idx + 1 < len(return_addrs) else ""
            lines.append(f"\tcase 0x{addr:x}ULL: goto {label(addr)};{tail}")
    if original_source is not None:
        lines.extend(['#define LICENSE __arm64_original_license',
                      f'#include {json.dumps(str(original_source.resolve()))}',
                      '#undef LICENSE'])
    lines.extend([
        '#include "../arm64_sim_local_bpf.h"',
        "",
    ])
    if prelude:
        lines.append(prelude.rstrip())
        lines.append("")
    for symbol in sorted({i.reloc_symbol for i in all_insns if is_kfunc_symbol(i.reloc_symbol)}):
        lines.append(f"extern void {symbol}(void) __ksym;")
    lines.extend(memory_map_declarations(trusted_names, trusted_idents, referenced,
                                         arch='arm64'))
    if source_map_bindings:
        for binding in source_map_bindings:
            lines.append(f'extern __u8 {binding["proof_symbol"]}[] __ksym;')
        objects = [{key: binding[key] for key in ("native_symbol", "source_insn", "proof_symbol")}
                   for binding in source_map_bindings]
        metadata = json.dumps(dict(version=1, objects=objects), separators=(",", ":"))
        lines.append('static const char __arm64_source_map_metadata[] SEC(".native_lab.source_maps") = ' + json.dumps(metadata) + ';')
    rodata_idents = rodata_ident_map(rodata16)
    rodata_objects = []
    readonly_bytes = []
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
        readonly_bytes.append((ident, value))
        rodata_objects.append(dict(proof_section=section_name, proof_symbol=ident,
                                   native_symbol=symbol, size=len(value)))
    lines.extend(readonly_copy_declarations(readonly_bytes))
    if rodata_idents:
        metadata = json.dumps(dict(version=1, objects=rodata_objects), separators=(",", ":"))
        lines.append('static const char __arm64_rodata_metadata[] SEC(".native_lab.rodata") = '
                     + json.dumps(metadata) + ';')
        lines.append("")
    map_symbols = sorted({
        insn.reloc_symbol
        for insn in all_insns
        if insn.reloc_symbol
        and insn.reloc_symbol not in rodata_idents
        and not is_helper_symbol(insn.reloc_symbol)
        and not is_kfunc_symbol(insn.reloc_symbol)
        and insn.reloc_symbol not in {"memcpy", "memset"}
        and insn.reloc_symbol not in source_pointers
    })
    source_maps = set(original_symbols or ()) | set(re.findall(r'\b([A-Za-z_]\w*)\s+SEC\(\s*"\.maps"\s*\)', prelude))
    if set(map_symbols) - source_maps:
        raise ValueError(f"native relocation lacks an original map declaration: {sorted(set(map_symbols) - source_maps)}")
    reloc_idents = {symbol: symbol for symbol in map_symbols}
    lines.extend([
        section,
        f"int {name}_arm64_sim_xdp({ctx}ctx)",
        "{",
        f"\t{entry}",
    ])
    incoming = set(return_addrs)
    headlen_incoming = {addr: {None} for addr in return_addrs}
    for insn in all_insns:
        if insn.mnemonic in {'b', 'bl', 'cbz', 'cbnz', 'tbz', 'tbnz'} or insn.mnemonic.startswith('b.'):
            if not insn.reloc_symbol:
                target = branch_target(insn.operands[-1])
                incoming.add(target)
                headlen_incoming.setdefault(target, set()).add(insn.addr)
    for fn_symbol, insns in functions.items():
        if fn_symbol != symbol:
            lines.append(f"\t/* native subroutine {c_comment(fn_symbol)} */")
        ranges = Arm64RangeProvenance(
            sys.modules[__name__], insns, incoming, headlen_incoming, targets_by_addr,
            all_addrs, next_by_addr, rodata_idents, reloc_idents,
            packet=kind in {"tc", "cgroup_skb"} and insns is entry_insns,
            bindings=trusted_map_bindings, source_states=source_states, rodata_blobs=rodata16)
        for addr in sorted(ranges.loads):
            lines.append(f"\t__u64 __a64_guard_data_{addr:x};")
        dead_joins = arm64_dead_state_at_joins(
            insns, isa=sys.modules[__name__], returns_by_addr=returns_by_addr,
            targets_by_addr=targets_by_addr, linked_exit=linked_exit)
        fused = set()
        counted_bpf_depth = 0
        for item in arm64_counted_region_plan(insns, isa=sys.modules[__name__],
                                               incoming=incoming, predecessors=headlen_incoming):
            if isinstance(item, str):
                if item == '#if defined(__bpf__) || defined(__BPF__)':
                    counted_bpf_depth += 1
                elif item == '#endif':
                    if counted_bpf_depth > 0:
                        counted_bpf_depth -= 1
                elif item == '#else':
                    fused.clear()
                lines.append(item)
                continue
            replacement = item[2] if isinstance(item, tuple) and item[0] == 'branch' else None
            header_line = item[2] if isinstance(item, tuple) and item[0] == 'header' else None
            index = item[1] if isinstance(item, tuple) else item
            insn = insns[index]
            if insn.addr in fused:
                continue
            start, already_fused = len(lines), set(fused)
            lines.append(f"{label(insn.addr)}:")
            if counted_bpf_depth == 0 and insn.addr in dead_joins:
                dead_regs, clear_flags = dead_joins[insn.addr]
                lines.append("#if defined(__bpf__) || defined(__BPF__)")
                for rnum in dead_regs:
                    lines.append(f"\tARM64_SIM_L_CLEAR_DEAD_REG(ARM64_X{rnum});")
                if clear_flags:
                    lines.append("\tARM64_SIM_L_CLEAR_DEAD_FLAGS();")
                lines.append("#endif")
            if header_line:
                lines.append(header_line)
            if replacement:
                lines.append(replacement)
            elif not (ranges.append_access_range(lines, index, fused) or
                    append_bounded_copy(lines, index, fused, isa=sys.modules[__name__],
                                        insns=insns, incoming=incoming,
                                        headlen_incoming=headlen_incoming, all_addrs=all_addrs,
                                        source_states=source_states) or
                    ranges.append_compare_range(lines, index, fused)):
                calls.append_insn(lines, insn, all_addrs, next_by_addr.get(insn.addr),
                                  targets_by_addr.get(insn.addr),
                                  rodata_idents, reloc_idents)
            if uses_stack:
                # Keep auxiliary stores only for values used by this operation or its successors.
                covered = {insn.addr} | (fused - already_fused)
                if isinstance(item, tuple) and len(item) > 3:
                    covered |= item[3]
                reads = set().union(*(stack_accesses.get(pc, dict(reads={None}))['reads']
                                      for pc in covered))
                live_reads = read_offsets if None in reads else reads
                writes = set().union(*((stack_live_after.get(pc, read_offsets) | live_reads) &
                    (read_offsets if None in (at := stack_accesses.get(pc, dict(writes={None}))['writes']) else at)
                    for pc in covered))
                scalar32_writes = " || ".join(
                    f"((__u64)(INDEX) == {(off + stack_bias) // 8}ULL)"
                    for off in cells if off in writes) or "0"
                bindings = ["#undef ARM64_SIM_STACK_SCALAR32_READ_ACTIVE",
                            f"#define ARM64_SIM_STACK_SCALAR32_READ_ACTIVE {int(bool(reads))}",
                            "#undef ARM64_SIM_STACK_SCALAR32_WRITE_PRESENT",
                            f"#define ARM64_SIM_STACK_SCALAR32_WRITE_PRESENT(INDEX) ({scalar32_writes})"]
                for operation, offsets in [('READ', reads), ('WRITE', writes)]:
                    binding = f"ARM64_SIM_STACK_POINTER_{operation}_BINDINGS"
                    selected = " ".join(f"M({(off + stack_bias) // 8},{cell})"
                                        for off, cell in cells.items() if None in offsets or off in offsets)
                    bindings.extend([f"#undef {binding}", f"#define {binding}(M) " + selected])
                lines[start:start] = bindings
    if linked_exit:
        lines.extend([
            "\tARM64_SIM_L_WRITE_REG_WIDTH(ARM64_X0, ARM64_SIM_L_READ_REG(ARM64_X7), ARM64_WIDTH_64);",
            "\tARM64_SIM_RET();",
        ])
    else:
        lines.append("\treturn 0;")
    lines.extend(["}", "", "ARM64_SIM_LICENSE();", ""])
    return "\n".join(lines)


def generate_one(bench: Bench, source_dir: Path, output_dir: Path,
                 proof_object_dir: Path) -> Path:
    selected, rodata16 = parse_native_linked_program(bench, proof_object_dir)
    output = output_dir / f"{bench.name}.bpf.c"
    source = source_dir / f"{bench.name}.bpf.c"
    prelude = source_prelude(source) if source_dir == STAGE2_PROGRAMS else ""
    output.write_text(
        render_program(bench.name, bench.symbol, selected, bench.kind,
          prelude=prelude, rodata16=rodata16, linked_exit=True),
        encoding="utf-8",
    )
    return output


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--micro-programs", type=Path, default=MICRO_PROGRAMS)
    parser.add_argument("--output-dir", type=Path, default=OUT_DIR)
    parser.add_argument("--proof-object-dir", type=Path, default=PROOF_OBJECT_DIR)
    parser.add_argument("--config", type=Path, default=CONFIG)
    parser.add_argument("--only", nargs="*", help="optional micro benchmark stem list")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    source_dir = args.micro_programs
    if source_dir == MICRO_PROGRAMS and "stage2" in args.config.stem:
        source_dir = STAGE2_PROGRAMS
    only = set(args.only or [])
    written = [
        generate_one(bench, source_dir, args.output_dir, args.proof_object_dir)
        for bench in load_benches(args.config)
        if not only or bench.name in only
    ]
    for path in written:
        print(path)
    print(f"generated {len(written)} proof sources")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
