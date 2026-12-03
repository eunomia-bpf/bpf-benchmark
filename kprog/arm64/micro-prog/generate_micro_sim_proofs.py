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
from arm64_abi import color_stack_words, collect_layout
from verifier_shaping import memory_map_bindings, memory_map_declarations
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


def indirect_targets(insns: list[NativeInsn]) -> dict[int, frozenset[tuple[str, int]]]:
    """Finite reaching constants, joined over the native CFG, never last-seen guesses.

    This is specialization analysis, not an executable ISA reference. Unknown
    values stay unknown; every emitted dispatch also checks the actual value.
    Code pointers are offsets in the same local code space as call/ret labels.
    """
    by_addr = {i.addr: i for i in insns}
    next_addr = {a.addr: b.addr for a, b in zip(insns, insns[1:])}
    # An adjacent CMP fact is usable only if every edge executes that CMP.
    entries = {branch_target(i.operands[-1]) for i in insns
               if i.mnemonic in {"b", "cbz", "cbnz", "tbz", "tbnz"}
               or i.mnemonic.startswith("b.")}
    entries |= {branch_target(i.operands[1]) for i in insns if i.mnemonic == "adr"}
    entries |= {branch_target(i.operands[0]) for i in insns
                if i.mnemonic == "bl" and not i.reloc_symbol}
    entries |= {next_addr[i.addr] for i in insns if i.mnemonic in {"bl", "blr"}}
    states = {insns[0].addr: (None,) * 31}
    queue = deque([insns[0].addr])
    # Scalars come only from literal definitions; arithmetic is not guessed.
    def read(state, reg):
        index = target_register(reg)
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
        if op in GPR_WRITE_OPS or op == "adr":
            written = [args[0]]
            if op == "ldp":
                written.append(args[1])
            for reg in written:
                index = target_register(reg)
                if index is not None:
                    outgoing[index] = None
        if op == "mov":
            index = target_register(args[0])
            if index is not None:
                if args[1].startswith("#"):
                    value = parse_shifted_imm(args, 1) & ((1 << (reg_width(args[0]) * 8)) - 1)
                    outgoing[index] = frozenset({("scalar", value)})
                else:
                    values = read(incoming, args[1])
                    if reg_width(args[0]) == 8:
                        outgoing[index] = values
                    elif values is not None and all(k == "scalar" for k, v in values):
                        outgoing[index] = frozenset((k, v & 0xffffffff) for k, v in values)
        elif op == "adr":
            index = target_register(args[0])
            if index is not None:
                outgoing[index] = frozenset({("code", branch_target(args[1]))})
        elif op == "csel" and reg_width(args[0]) == 8:
            index = target_register(args[0])
            if index is not None:
                outgoing[index] = joined(read(incoming, args[1]), read(incoming, args[2]))
        # Pre/post-index loads and stores also write their address register.
        for position, arg in enumerate(args):
            if arg.startswith("[") and (arg.endswith("!") or position + 1 < len(args)):
                base = split_operands(arg.removeprefix("[").split("]", 1)[0])[0]
                index = target_register(base)
                if index is not None:
                    outgoing[index] = None
        if op in {"bl", "blr"}:
            # AAPCS caller-saved registers cannot retain an old helper ID.
            outgoing[:19] = [None] * 19
            outgoing[30] = None
            if op == "bl" and not insn.reloc_symbol:
                callee = list(incoming)
                callee[30] = frozenset({("code", next_addr[addr])})
                push(branch_target(args[0]), tuple(callee))
        if op == "b" and is_kfunc_symbol(insn.reloc_symbol):
            continue
        if op == "b":
            push(branch_target(args[0]), tuple(outgoing))
        elif op.startswith("b.") or op in {"cbz", "cbnz", "tbz", "tbnz"}:
            taken, fallthrough = tuple(outgoing), tuple(outgoing)
            previous = by_addr.get(addr - 4)
            # This fact comes from the actual hardware CMP/branch pair. In
            # particular, Cilium reuses a map value proven ==1 as helper ID1.
            if (op in {'b.eq', 'b.ne'} and addr not in entries and previous is not None
                    and previous.mnemonic == 'cmp' and reg_width(previous.operands[0]) == 8
                    and previous.operands[1].startswith('#')):
                index = target_register(previous.operands[0])
                if index is not None:
                    equal = list(outgoing)
                    equal[index] = frozenset({('scalar', parse_shifted_imm(previous.operands, 1))})
                    if op == 'b.eq':
                        taken = tuple(equal)
                    else:
                        fallthrough = tuple(equal)
            push(branch_target(args[-1]), taken)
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
            if kind == "scalar" and target in HELPER_IDENTS:
                continue
            raise ValueError(f"invalid indirect target {kind}:0x{target:x} at 0x{insn.addr:x}")
        targets[insn.addr] = values
    return targets


def return_targets(insns, indirect):
    """Call-site continuations reaching each return, excluding callee CFGs.

    Each emitted return still tests actual LR. This removes impossible
    cross-subroutine edges from the global return ladder, not value checks.
    """
    by_addr = {i.addr: i for i in insns}
    following = {a.addr: b.addr for a, b in zip(insns, insns[1:])}
    callers = {insns[0].addr: set()}
    for i in insns:
        targets = ({branch_target(i.operands[0])} if i.mnemonic == 'bl' and not i.reloc_symbol
                   else {v for k, v in indirect.get(i.addr, ()) if k == 'code'}
                   if i.mnemonic == 'blr' else set())
        for target in targets:
            callers.setdefault(target, set()).add(following[i.addr])
    returns = {i.addr: set() for i in insns if i.mnemonic in {'ret', 'br'}
               or (i.mnemonic == 'b' and is_kfunc_symbol(i.reloc_symbol))}
    for entry, continuations in callers.items():
        pending, seen = [entry], set()
        while pending:
            addr = pending.pop()
            if addr in seen:
                continue
            seen.add(addr)
            i = by_addr[addr]
            op = i.mnemonic
            external_tail = op == 'b' and is_kfunc_symbol(i.reloc_symbol)
            if op in {'ret', 'br'} or external_tail:
                returns.setdefault(addr, set()).update(continuations)
            if op == 'ret' or external_tail:
                continue
            if op == 'br':
                pending.extend(v for k, v in indirect.get(addr, ()) if k == 'code')
                continue
            if op == 'b' or op.startswith('b.') or op in {'cbz', 'cbnz', 'tbz', 'tbnz'}:
                pending.append(branch_target(i.operands[-1]))
            if op != 'b' and addr in following:
                pending.append(following[addr])
    return returns


def append_indirect(lines, insn, targets, next_addr):
    register = reg_const(insn.operands[0])
    lines.extend(["\t{", f"\t\t__u64 __a64_target = ARM64_SIM_L_READ_REG({register});",
                  f"\t\tif (ARM64_SIM_L_REG_TAG({register}) == ARM64_SIM_TAG_CODE) {{",
                  "\t\t\tswitch (__a64_target) {"])
    for kind, target in sorted(targets):
        if kind == "code":
            action = (f"ARM64_SIM_A64_CALL({label(target)}, 0x{next_addr:x}ULL);"
                      if insn.mnemonic == "blr" else f"goto {label(target)};")
            lines.append(f"\t\t\tcase 0x{target:x}ULL: {action} break;")
    lines.extend(["\t\t\tdefault: ARM64_SIM_L_REJECT_PC(); break;", "\t\t\t}",
                  "\t\t} else {", "\t\t\tswitch (__a64_target) {"])
    for kind, target in sorted(targets):
        if kind == "scalar":
            link = f"ARM64_SIM_A64_LINK(0x{next_addr:x}ULL); " if insn.mnemonic == "blr" else ""
            tail = " ARM64_SIM_A64_RET();" if insn.mnemonic == "br" else ""
            lines.append(f"\t\t\tcase {target}ULL: {link}ARM64_SIM_BPF_CALL_{HELPER_IDENTS[target]}();{tail} break;")
    lines.extend(["\t\t\tdefault: ARM64_SIM_L_REJECT_PC(); break;", "\t\t\t}", "\t\t}", "\t}"])


def append_insn(lines: list[str], insn: NativeInsn, all_addrs: set[int],
                next_addr: int | None,
                targets: frozenset[tuple[str, int]] | None,
                rodata_idents: dict[str, str],
                reloc_idents: dict[str, str]) -> None:
    lines.append(f"\t/* 0x{insn.addr:x}: {c_comment(insn.raw)} */")
    op = insn.mnemonic
    if insn.source_pointer is not None and op == "ldr":
        mem = parse_mem(insn.operands, 1)
        if reg_width(insn.operands[0]) != 8 or mem.index != "ARM64_REG_NONE" or mem.offset or mem.flags or insn.reloc_addend:
            raise ValueError(f"source-map GOT load must retain its exact base: {insn.raw}")
        value, _ = insn.source_pointer
        tag = "ARM64_SIM_TAG_MAP_VALUE" if value else "ARM64_SIM_TAG_MAP_PTR"
        lines.append(f"\tARM64_SIM_L_WRITE_REG_PTR_TAG({reg_const(insn.operands[0])}, ARM64_SIM_L_READ_REG_PTR({mem.base}), {tag});")
        return
    if op.startswith("b."):
        target = branch_target(insn.operands[0])
        lines.append(f"\tARM64_SIM_A64_JCC({COND[op.split('.', 1)[1]]}, 0x{insn.addr:x}, 0x{target:x}, {label(target)});")
        return
    if op == "b" and is_kfunc_symbol(insn.reloc_symbol):
        lines.append(f"\tARM64_SIM_KFUNC_VOID_CALL({insn.reloc_symbol});")
        lines.append(f"\tARM64_SIM_A64_RET_TO(ARM64_X30, ARM64_SIM_RET_CASES_{insn.addr:x});")
        return
    if op == "b":
        target = branch_target(insn.operands[0])
        lines.append(f"\tARM64_SIM_A64_JMP(0x{insn.addr:x}, 0x{target:x}, {label(target)});")
        return
    if op in {"cbz", "cbnz"}:
        target = branch_target(insn.operands[1])
        macro = "ARM64_SIM_A64_CBZ" if op == "cbz" else "ARM64_SIM_A64_CBNZ"
        if insn.operands[0].lower().startswith("w"):
            macro += "_W"
        lines.append(f"\t{macro}({reg_const(insn.operands[0])}, 0x{insn.addr:x}, 0x{target:x}, {label(target)});")
        return
    if op in {"tbz", "tbnz"}:
        target = branch_target(insn.operands[2])
        macro = "ARM64_SIM_A64_TBZ" if op == "tbz" else "ARM64_SIM_A64_TBNZ"
        lines.append(f"\t{macro}({reg_const(insn.operands[0])}, {parse_imm(insn.operands[1])}, 0x{insn.addr:x}, 0x{target:x}, {label(target)});")
        return
    if op == "bl":
        if insn.reloc_symbol in {"memcpy", "memset"}:
            lines.append(f"\tARM64_SIM_A64_LINK(0x{next_addr:x}ULL);")
            lines.append(f"\tARM64_SIM_LIBC_{insn.reloc_symbol.upper()}();")
            return
        if is_kfunc_symbol(insn.reloc_symbol):
            lines.append(f"\tARM64_SIM_A64_LINK(0x{next_addr:x}ULL);")
            lines.append(f"\tARM64_SIM_KFUNC_VOID_CALL({insn.reloc_symbol});")
            return
        if is_helper_symbol(insn.reloc_symbol):
            lines.append(f"\tARM64_SIM_A64_LINK(0x{next_addr:x}ULL);")
            lines.append(f"\tARM64_SIM_BPF_CALL_{insn.reloc_symbol}();")
            return
        target = branch_target(insn.operands[0])
        if target not in all_addrs or next_addr is None:
            raise ValueError(f"unsupported call target in {insn.raw}")
        lines.append(f"\tARM64_SIM_A64_CALL({label(target)}, 0x{next_addr:x}ULL);")
        return
    if op == "adr":
        lines.append(f"\tARM64_SIM_A64_ADR({reg_const(insn.operands[0])}, 0x{branch_target(insn.operands[1]):x}ULL);")
        return
    if op in {"br", "blr"}:
        append_indirect(lines, insn, targets or frozenset(), next_addr)
        return
    if op == "ret":
        register = reg_const(insn.operands[0]) if insn.operands else "ARM64_X30"
        lines.append(f"\tARM64_SIM_A64_RET_TO({register}, ARM64_SIM_RET_CASES_{insn.addr:x});")
        return
    if op == "orr" and insn.operands[2].startswith("#") and reg_width(insn.operands[0]) == 4:
        # Clear the immediate's bits before adding them: exactly the same OR,
        # while the checker retains the incoming upper bound across the AND.
        # The empty tied-register barrier keeps LLVM from folding it back.
        mask = parse_imm(insn.operands[2]) & 0xffffffff
        lines.extend([
            "\t{",
            f"\t\t__u64 __a64_or = ARM64_SIM_L_READ_REG({reg_const(insn.operands[1])}) & {0xffffffff ^ mask}ULL;",
            "\t\tARM64_SIM_L_ADDRESS_OPACITY(__a64_or);",
            f"\t\tARM64_SIM_L_WRITE_REG_WIDTH({reg_const(insn.operands[0])}, __a64_or + {mask}ULL, ARM64_WIDTH_32);",
            "\t}",
        ])
        return
    enc = encode(insn, rodata_idents, reloc_idents)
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
        lines.append(f"\tgoto {label(insn.addr + 4)};")



def csel_signed_min(insns: list[NativeInsn], index: int, incoming: set[int]):
    """Recover an unchanged W comparison feeding a scalar LT select."""
    select = insns[index]
    if (select.mnemonic != "csel" or select.operands[3] != "lt"
            or reg_width(select.operands[0]) != 4
            or reg_width(select.operands[1]) != 4):
        return None
    source = reg_const(select.operands[1])
    for previous in reversed(insns[:index]):
        if select.addr in incoming:
            return None
        if previous.mnemonic == "cmp":
            args = previous.operands
            if (reg_width(args[0]) == 4 and reg_const(args[0]) == source
                    and len(args) == 2 and args[1].startswith("#")):
                return parse_imm(args[1]) & 0xffffffff
            return None
        # These register-only operations preserve NZCV and have one destination.
        if (previous.mnemonic not in {"mov", "movk", "and", "orr", "eor", "bic",
                                     "add", "sub", "lsl", "lsr", "asr"}
                or reg_const(previous.operands[0]) == source):
            return None
        select = previous
    return None


def entry_skb_headlen_branch(insns: list[NativeInsn], incoming: dict[int, set[int | None]],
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
                if branch_target(args[0]) not in by_addr:
                    return None
                index = by_addr[branch_target(args[0])]
                continue
        if guard is None and op in {"b.cs", "b.hs", "b.cc", "b.lo", "b.hi", "b.ne"}:
            if comparison is None or (not joined and branch_target(args[0]) <= insn.addr):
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
            success = branch_target(args[0]) if at_least else insn.addr + 4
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
        memory = next((parse_mem(args, n) for n, a in enumerate(args) if a.startswith("[")), None)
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
                    memory in {MemRef(base, "ARM64_REG_NONE", "ARM64_MOD_NONE", 0, 208, 0)
                               for base in contexts}):
                data_register = reg_const(args[0])
            if (guard is not None and op == "ldr" and args[0].startswith("x") and
                    memory in {MemRef(base, "ARM64_REG_NONE", "ARM64_MOD_NONE", 0, 208, 0)
                               for base in contexts}):
                found = (*guard, insn.addr, reg_const(args[0]))
                return (*found, tuple(path)) if joined else found
        result = None
        if (op == "ldp" and len(args) == 3 and args[0] != args[1] and
                all(re.fullmatch(r"w(?:[0-9]|[12][0-9]|30)", r) for r in args[:2]) and
                memory in {MemRef(base, "ARM64_REG_NONE", "ARM64_MOD_NONE", 0, 112, 0)
                           for base in contexts}):
            result = ("len", "data_len")
        elif (op == "sub" and len(args) == 3 and args[0].startswith("w") and
              values.get(args[1]) == "len" and values.get(args[2]) == "data_len"):
            result = ("headlen",)
        elif op == "cmp":
            comparison = (parse_imm(args[1]) if len(args) == 2 and
                          values.get(args[0]) == "headlen" and args[1].startswith("#") else
                          f"(__u32)ARM64_SIM_L_READ_REG({reg_const(args[1])})" if
                          len(args) == 2 and values.get(args[0]) == "headlen" and args[1].startswith("w") else None)
            if isinstance(comparison, int) and not 0 < comparison < 2**32:
                return None
        copied_context = (op == "mov" and len(args) == 2 and
                          args[0].startswith("x") and args[1].startswith("x") and
                          reg_const(args[1]) in contexts)
        if op not in {"str", "strh", "stur", "stp", "cmp", "cbz", "cbnz"}:
            writes = args[:2] if op == "ldp" else args[:1]
            for register in writes:
                if register in {"sp", "wsp"} and not (
                        op == "sub" and len(args) == 3 and args[:2] == ("sp", "sp") and
                        args[2].startswith("#") and parse_imm(args[2]) >= 0):
                    return None
                if re.fullmatch(r"[xw](?:[0-9]|[12][0-9]|30)", register):
                    if data_register == reg_const(register) and not (
                            op == "ldr" and register.startswith("x") and
                            memory in {MemRef(base, "ARM64_REG_NONE", "ARM64_MOD_NONE", 0, 208, 0) for base in contexts}):
                        data_register = None
                    contexts.discard(reg_const(register))
                    values.pop("w" + register[1:], None)
            if copied_context:
                contexts.add(reg_const(args[0]))
            if result:
                values.update(zip(args, result))
    return None


def skb_headlen_guards(insns, incoming, indirect):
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
        if op in GPR_WRITE_OPS or op == "adr":
            written = args[:2] if op == "ldp" or op.startswith(("ldadd", "ldclr", "ldset")) else args[:1]
            for r in written:
                if target_register(r) is not None:
                    after.discard(reg_const(r))
        if (op == "mov" and args[0].startswith("x") and args[1].startswith("x")
                and reg_const(args[1]) in before):
            after.add(reg_const(args[0]))
        for n, a in enumerate(args):
            if a.startswith("["):
                mem = parse_mem(args, n)
                if mem.flags:
                    after.discard(mem.base)
        successors = []
        if op in {"bl", "blr"}:
            if op == "bl" and (is_helper_symbol(i.reloc_symbol) or is_kfunc_symbol(i.reloc_symbol)):
                after -= {f"ARM64_X{n}" for n in (*range(19), 30)}
            else:
                after.clear()
                successors.extend(v for k, v in indirect.get(addr, ()) if k == "code")
                if op == "bl" and not i.reloc_symbol:
                    successors.append(branch_target(args[0]))
        if op == "b":
            if not i.reloc_symbol:
                successors.append(branch_target(args[0]))
        elif op == "br":
            successors.extend(v for k, v in indirect.get(addr, ()) if k == "code")
        elif op != "ret":
            if op.startswith("b.") or op in {"cbz", "cbnz", "tbz", "tbnz"}:
                successors.append(branch_target(args[-1]))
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
        memory = next((parse_mem(args, n) for n, a in enumerate(args) if a.startswith("[")), None)
        if op in GPR_WRITE_OPS or op == "adr":
            written = args[:2] if op == "ldp" or op.startswith(("ldadd", "ldclr", "ldset")) else args[:1]
            for r in written:
                after.pop(reg_const(r), None)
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
                  MemRef(base, "ARM64_REG_NONE", "ARM64_MOD_NONE", 0, 112, 0)
                  for base in contexts.get(addr, ())}):
            after[reg_const(args[0])] = ("len", addr, 0)
            after[reg_const(args[1])] = ("data_len", addr, 0)
        elif (op == "ldr" and args[0].startswith("x") and memory in {
                MemRef(base, "ARM64_REG_NONE", "ARM64_MOD_NONE", 0, 208, 0)
                for base in contexts.get(addr, ())}):
            after[reg_const(args[0])] = ("data", 0, 0)
        elif op == "sub" and len(args) == 3 and all(a.startswith("w") for a in args):
            left, right = (before.get(reg_const(r)) for r in args[1:])
            if left and right and left[:2] == ("len", right[1]) and right[0] == "data_len":
                after[reg_const(args[0])] = ("headlen", left[1], 0)
        elif op == "mov" and len(args) == 2 and args[0][0] == args[1][0] and args[1][0] in "wx":
            if reg_const(args[1]) in before:
                after[reg_const(args[0])] = before[reg_const(args[1])]
        compare = by_addr.get(addr - 4)
        for dest in successors_by_addr.get(addr, ()):
            edge = dict(after)
            if (op in {"b.hi", "b.cs", "b.hs", "b.eq", "b.ne"} and not incoming.get(addr) and
                    compare is not None and compare.mnemonic == "cmp" and
                    len(compare.operands) == 2 and compare.operands[0].startswith("w") and
                    compare.operands[1].startswith("#")):
                reg = reg_const(compare.operands[0])
                value = before.get(reg)
                bound = parse_imm(compare.operands[1])
                if value and value[0] == "headlen" and 0 <= bound < 2**32 - 1:
                    taken = dest == branch_target(args[0])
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
        value = state.get(reg_const(compare.operands[0]))
        data = next((r for r, v in state.items() if v[0] == "data"), None)
        bound = parse_imm(compare.operands[1])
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
        guard = entry_skb_headlen_branch(insns, entries, contexts[i.addr], joined=True, start=n)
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


def map_value_intervals(insns, bindings, indirect=None):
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
    roots.update(branch_target(i.operands[-1]) for i in insns
                 if i.mnemonic == "bl" and not i.reloc_symbol)
    roots.update(v for values in (indirect or {}).values() for k, v in values if k == "code")
    facts = {addr: {} for addr in roots if addr in by}
    queue = deque(facts)
    while queue:
        addr = queue.popleft()
        i = by[addr]; op, a = i.mnemonic, i.operands
        before = facts[addr]; after = dict(before)
        if op in GPR_WRITE_OPS or op in {"adr", "adrp"}:
            written = a[:2] if op == "ldp" or op.startswith(("ldadd", "ldclr", "ldset")) else a[:1]
            for r in written:
                after.pop(reg_const(r), None)
        for n, operand in enumerate(a):
            if operand.startswith("["):
                mem = parse_mem(a, n)
                if mem.flags:
                    after.pop(mem.base, None)
        if i.reloc_symbol in shapes and op in {"adrp", "ldr", "add"}:
            after[reg_const(a[0])] = ("map", i.reloc_symbol)
        elif op == "mov" and len(a) == 2:
            if a[1].startswith("#"):
                value = parse_imm(a[1]) & ((1 << (8 * reg_width(a[0]))) - 1)
                after[reg_const(a[0])] = ("scalar", value, value)
            elif a[0].startswith("x") and a[1].startswith("x") and reg_const(a[1]) in before:
                after[reg_const(a[0])] = before[reg_const(a[1])]
        elif op == "and" and len(a) == 3 and a[2].startswith("#"):
            mask = parse_imm(a[2]) & ((1 << (8 * reg_width(a[0]))) - 1)
            after[reg_const(a[0])] = ("scalar", 0, mask)
        elif op in {"add", "adds"} and len(a) == 3 and a[0].startswith("x"):
            lhs = before.get(reg_const(a[1]))
            rhs = (("scalar", parse_imm(a[2]), parse_imm(a[2])) if a[2].startswith("#")
                   else before.get(reg_const(a[2])))
            if lhs and rhs and lhs[0] == "value" and rhs[0] == "scalar":
                _, origin, size, low, high, nonnull = lhs
                low, high = low + rhs[1], high + rhs[2]
                if nonnull and 0 <= low <= high < size:
                    after[reg_const(a[0])] = ("value", origin, size, low, high, True)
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
            successors = [] if i.reloc_symbol else [branch_target(a[-1])]
        elif op in {"ret", "br"}:
            successors = []
        else:
            successors = [addr + 4]
            if op.startswith("b.") or op in {"cbz", "cbnz", "tbz", "tbnz"}:
                successors.append(branch_target(a[-1]))
        for dest in successors:
            if dest not in by:
                continue
            edge = dict(after)
            if (op in {"cbz", "cbnz"} and a[0].startswith("x")
                    and branch_target(a[-1]) != addr + 4):
                tested = before.get(reg_const(a[0]))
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
    targets_by_addr = indirect_targets(all_insns)
    stack_reads = set()
    stack_accesses = {}
    stack_min, stack_max, payload_offsets = collect_layout(all_insns, targets_by_addr, sys.modules[__name__], stack_reads=stack_reads, stack_accesses=stack_accesses)
    returns_by_addr = return_targets(all_insns, targets_by_addr)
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
    }
    called_helpers = {i.reloc_symbol for i in all_insns if is_helper_symbol(i.reloc_symbol)}
    called_helpers.update(HELPER_IDENTS[target] for targets in targets_by_addr.values()
                          for kind, target in targets if kind == "scalar")
    if called_helpers <= nonalias_calls:
        lines.append("#define ARM64_SIM_STACK_NO_OPAQUE_ALIASES 1")
    for addr, targets in sorted(returns_by_addr.items()):
        cases = ' '.join(f'case 0x{target:x}ULL: goto {label(target)};' for target in sorted(targets))
        lines.append(f'#define ARM64_SIM_RET_CASES_{addr:x} {cases}')
    if uses_stack:
        stack_bias = ((-min(0, stack_min) + 7) // 8) * 8
        stack_bytes = max(8, ((stack_bias + max(0, stack_max) + 7) // 8) * 8)
        read_offsets = {i * 8 - stack_bias for i in range((stack_bytes + 7) // 8)
                        if None in stack_reads or i * 8 - stack_bias in stack_reads}
        cells = color_stack_words(stack_accesses, read_offsets)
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
        rodata_objects.append(dict(proof_section=section_name, proof_symbol=ident,
                                   native_symbol=symbol, size=len(value)))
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
        headlen = entry_skb_headlen_branch(insns, headlen_incoming) if kind in {"tc", "cgroup_skb"} and insns is entry_insns else None
        guards = skb_headlen_guards(insns, headlen_incoming, targets_by_addr) if kind in {"tc", "cgroup_skb"} and insns is entry_insns else []
        if headlen is not None:
            guards = [(*headlen, ()), *(g for g in guards if g[0] != headlen[0])]
        branches = {g[0]: g for g in guards}
        loads = {g[3]: g for g in guards}
        for addr in sorted(loads):
            lines.append(f"\t__u64 __a64_guard_data_{addr:x};")
        intervals = map_value_intervals(insns, trusted_map_bindings, targets_by_addr)
        fused = set()
        for index, insn in enumerate(insns):
            if insn.addr in fused:
                continue
            lines.append(f"{label(insn.addr)}:")
            state = intervals.get(insn.addr, {})
            if insn.mnemonic == "adds" and len(insn.operands) == 3 and insn.operands[2].startswith("#"):
                dst, src = map(reg_const, insn.operands[:2])
                value = state.get(src)
                amount = parse_imm(insn.operands[2])
                if (insn.operands[0].startswith("x") and value and value[0] == "value"
                        and value[-1] and 0 <= amount and value[4] + amount < value[2]):
                    lines.extend([
                        "\t/* Nonnull lookup allocation and in-object ADDS preserve bit 63. */",
                        f"\tARM64_SIM_L_WRITE_REG_PTR_TAG({dst}, KPROG_PTR_ADD64_BITS(ARM64_SIM_L_READ_REG_PTR({src}), {amount}ULL), ARM64_SIM_TAG_MAP_VALUE);",
                        "\t__a64_n = 1; __a64_z = 0; __a64_c = 0; __a64_v = 0;",
                    ])
                    continue
            if insn.mnemonic in {"tbz", "tbnz"} and parse_imm(insn.operands[1]) == 63:
                value = state.get(reg_const(insn.operands[0]))
                if insn.operands[0].startswith("x") and value and value[0] == "value" and value[-1]:
                    if insn.mnemonic == "tbnz":
                        lines.append(f"\tgoto {label(branch_target(insn.operands[-1]))};")
                    else:
                        lines.append("\t/* Bit 63 is set throughout this lookup allocation. */")
                    continue
            if insn.addr in branches:
                guard = branches[insn.addr]
                size, at_least = guard[1:3]
                bound = f"{size}ULL" if isinstance(size, int) else f"({size})"
                preloaded = guard[0] == guard[3]
                data = f"__a64_guard_data_{guard[3]:x}"
                # Keep the bounded pointer until the native data load, while
                # emitting every intervening native instruction in order.
                condition = COND[insn.mnemonic.split(".", 1)[1]]
                failed = ("!" if at_least else "") + f"ARM64_SIM_L_EVAL_COND({condition})"
                failed_addr = insn.addr + 4 if at_least else branch_target(insn.operands[0])
                success_addr = branch_target(insn.operands[0]) if at_least else insn.addr + 4
                lines.extend([
                    "\t/* Existing native headlen guard and its successful data load. */",
                    "\t{",
                    "\t\t__u64 __a64_guard_end;",
                    (f"\t\t{data} = (__u64)(long)ARM64_SIM_L_READ_REG_PTR({guard[4]});" if preloaded else
                    f"\t\tARM64_SIM_L_SKB_FIELD_INTO({data}, ctx, data);"),
                    "\t\tARM64_SIM_L_SKB_FIELD_INTO(__a64_guard_end, ctx, data_end);",
                    f"\t\tif ({failed} || {data} + {bound} > __a64_guard_end) "
                    f"goto {label(failed_addr)};",
                    *([f"\t\tARM64_SIM_L_WRITE_REG_PTR_TAG({guard[4]}, (void *)(long){data}, ARM64_SIM_TAG_PACKET);"] if preloaded else []),
                    f"\t\tgoto {label(success_addr)};",
                    "\t}",
                ])
                continue
            if insn.addr in loads:
                guard = loads[insn.addr]
                lines.extend([
                    f"\tARM64_SIM_L_WRITE_REG_PTR_TAG({guard[4]}, "
                    f"(void *)(long)__a64_guard_data_{guard[3]:x}, ARM64_SIM_TAG_PACKET);",
                    f"\tgoto {label(insn.addr + 4)};",
                ])
                continue
            if insn.mnemonic == 'cmp' and index + 2 < len(insns):
                move, branch = insns[index + 1:index + 3]
                if (move.mnemonic == 'mov' and not move.operands[1].startswith('#')
                        and branch.mnemonic in {'b.gt', 'b.lt', 'b.hi', 'b.ls'}
                        and move.addr not in incoming and branch.addr not in incoming):
                    enc = encode(insn, rodata_idents, reloc_idents)
                    effect = []
                    append_insn(effect, move, all_addrs, next_by_addr.get(move.addr),
                                targets_by_addr.get(move.addr), rodata_idents, reloc_idents)
                    # A register MOV preserves NZCV. Capture both CMP operands
                    # before emitting it, including when it overwrites either.
                    lines.extend([
                        f"\t/* 0x{insn.addr:x}: CMP across a flag-preserving MOV. */",
                        f"\tARM64_SIM_A64_CMP_BRANCH_AFTER({enc.op}, {enc.dst}, {enc.src}, "
                        f"{enc.width}, {enc.aux}, {enc.imm}, "
                        f"{COND[branch.mnemonic[2:]]}, "
                        f"{label(branch_target(branch.operands[0]))},",
                        *effect,
                        "\t);",
                    ])
                    fused.update((move.addr, branch.addr))
                    continue
            # Keep a native W mask as the scalar operand of its next ADD.
            # This retains the mask's nonnegative range at memory-call sites.
            if (insn.mnemonic == 'and' and len(insn.operands) == 3
                    and insn.operands[0].startswith('w') and insn.operands[2].startswith('#')
                    and index + 1 < len(insns)):
                following = insns[index + 1]
                if (following.mnemonic == 'add' and len(following.operands) == 3
                        and following.operands[2].startswith('x')
                        and reg_const(following.operands[2]) == reg_const(insn.operands[0])
                        and following.addr == insn.addr + 4):
                    append_insn(lines, insn, all_addrs, next_by_addr.get(insn.addr),
                                targets_by_addr.get(insn.addr), rodata_idents, reloc_idents)
                    lines.extend(['    {',
                                  f'        __u64 __a64_masked_offset = ARM64_SIM_L_READ_REG({reg_const(insn.operands[0])});',
                                  '        asm volatile("" : "+r"(__a64_masked_offset));',
                                  f'        ARM64_SIM_L_WRITE_REG_WIDTH({reg_const(insn.operands[0])}, __a64_masked_offset, ARM64_WIDTH_32);',
                                  '    }'])
                    continue
            # Keep the low-halfword tested by UBFX/CMP as the operand of
            # the following UXTH ADD, including joins at the UBFX itself.
            # The original source register and the CMP flags remain intact.
            if (insn.mnemonic == 'cmp' and index and index + 2 < len(insns)
                    and len(insn.operands) == 2 and insn.operands[0].startswith('w')
                    and insn.operands[1].startswith('#')):
                extract, branch, address = insns[index - 1], insns[index + 1], insns[index + 2]
                if (extract.mnemonic == 'ubfx' and len(extract.operands) == 4
                        and all(r.startswith('w') for r in extract.operands[:2])
                        and extract.operands[0] == insn.operands[0]
                        and extract.operands[0] != extract.operands[1]
                        and branch.mnemonic == 'b.hi'
                        and address.mnemonic == 'add' and len(address.operands) == 4
                        and all(r.startswith('x') for r in address.operands[:2])
                        and address.operands[2] == extract.operands[1]
                        and address.operands[3] == 'uxth'
                        and all(i.addr not in incoming for i in (insn, branch, address))
                        and (extract.addr + 4, insn.addr + 4, branch.addr + 4)
                            == (insn.addr, branch.addr, address.addr)):
                    amount, bits = map(parse_imm, extract.operands[2:])
                    bound = parse_imm(insn.operands[1])
                    if 0 < amount < 16 and amount + bits == 16 and 0 <= bound < (1 << bits) - 1:
                        source = reg_const(extract.operands[1])
                        lhs = reg_const(insn.operands[0])
                        dst, base = map(reg_const, address.operands[:2])
                        limit = ((bound + 1) << amount) - 1
                        lines.extend([
                            '\t/* Existing halfword slice guard and its UXTH address. */',
                            '\t{',
                            f'\t\tARM64_SIM_L_SET_SUB_FLAGS(ARM64_SIM_L_READ_REG({lhs}), {bound}U, ARM64_WIDTH_32);',
                            f'\t\t__u64 __a64_halfword_offset = ARM64_SIM_L_READ_REG({source}) & 65535U;',
                            '\t\tasm volatile("" : "+r"(__a64_halfword_offset));',
                            f'{label(branch.addr)}:',
                            f'\t\tif (__a64_halfword_offset > {limit}U) {{',
                            '#if defined(__bpf__) || defined(__BPF__)',
                            f'\t\t\tasm goto("gotol %l0" : : : : {label(branch_target(branch.operands[0]))});',
                            '#else',
                            f'\t\t\tgoto {label(branch_target(branch.operands[0]))};',
                            '#endif',
                            '\t\t}',
                            f'{label(address.addr)}:',
                            f'\t\t__u8 __a64_halfword_tag = ARM64_SIM_L_REG_TAG({base});',
                            '\t\tif (KPROG_ARM64_ALU_USE_POINTER(ARM64_WIDTH_64, ARM64_ALU_ADD, 0, __a64_halfword_tag == ARM64_SIM_TAG_SCALAR))',
                            f'\t\t\tARM64_SIM_L_WRITE_REG_PTR_TAG({dst}, KPROG_PTR_ADD64_BITS(ARM64_SIM_L_READ_REG_PTR({base}), __a64_halfword_offset), KPROG_PTR_ADD64_TAG(__a64_halfword_tag));',
                            '\t\telse',
                            f'\t\t\tARM64_SIM_L_WRITE_REG_WIDTH({dst}, ARM64_SIM_L_READ_REG({base}) + __a64_halfword_offset, ARM64_WIDTH_64);',
                            '\t}',
                        ])
                        fused.update((branch.addr, address.addr))
                        continue
            # MOV and fixed SP stores leave NZCV and the compared register
            # unchanged. Keep a following W CSEL's comparison on that value.
            if (insn.mnemonic == 'csel' and len(insn.operands) == 4
                    and all(r.startswith('w') for r in insn.operands[:3])
                    and insn.operands[3] in {'cc', 'lo', 'cs', 'hs'}):
                start = index - 1
                while start >= 0 and insns[start].mnemonic in {'mov', 'stp'}:
                    start -= 1
                compare = insns[start] if start >= 0 else None
                middle = insns[start + 1:index]
                if (compare is not None and compare.mnemonic == 'cmp'
                        and len(compare.operands) == 2 and compare.operands[0].startswith('w')
                        and compare.operands[1].startswith('#')
                        and all(i.addr not in incoming for i in insns[start + 1:index + 1])
                        and all(i.addr == compare.addr + 4 * (j + 1)
                                for j, i in enumerate(insns[start + 1:index + 1]))
                        and all((i.mnemonic == 'mov' and reg_const(i.operands[0]) != reg_const(compare.operands[0]))
                                or (i.mnemonic == 'stp' and len(i.operands) == 3
                                    and i.operands[2].startswith('[sp') and i.operands[2].endswith(']'))
                                for i in middle)):
                    dst, src, other, cond = insn.operands
                    compared = reg_const(compare.operands[0])
                    first = '__a64_select_input' if reg_const(src) == compared else f'(__u32)ARM64_SIM_L_READ_REG({reg_const(src)})'
                    second = '__a64_select_input' if reg_const(other) == compared else f'(__u32)ARM64_SIM_L_READ_REG({reg_const(other)})'
                    operator = '<' if cond in {'cc', 'lo'} else '>='
                    bound = parse_imm(compare.operands[1])
                    if 0 <= bound < (1 << 32):
                        lines.extend([f'\t/* 0x{insn.addr:x}: {c_comment(insn.raw)} */',
                                      '\t{',
                                      f'\t\t__u64 __a64_select_input = (__u32)ARM64_SIM_L_READ_REG({compared});',
                                      '\t\tasm volatile("" : "+r"(__a64_select_input));',
                                      '\t\t__u64 __a64_select_value;',
                                      f'\t\tif (__a64_select_input {operator} {bound}U) {{',
                                      f'\t\t\t__a64_select_value = {first};',
                                      '\t\t} else {',
                                      f'\t\t\t__a64_select_value = {second};',
                                      '\t\t}',
                                      f'\t\tARM64_SIM_L_WRITE_REG_WIDTH({reg_const(dst)}, __a64_select_value, ARM64_WIDTH_32);',
                                      '\t}'])
                        continue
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
                        and reg_const(limit.operands[0]) == reg_const(bound)
                        and limit.operands[2].startswith('#') and parse_imm(limit.operands[2]) == 1
                        and init.operands == (counter, 'xzr')
                        and step.operands[1] == counter and step.operands[2].startswith('#')
                        and parse_imm(step.operands[2]) == 1
                        and test.operands[0] == byte and store.operands[0] == byte
                        and load.operands[1].endswith(', ' + counter + ']')
                        and store.operands[1].endswith(', ' + counter + ']')
                        and advance.operands == (counter, next_reg)
                        and len({reg_const(r) for r in (bound, counter, next_reg, byte)}) == 4
                        and branch_target(back.operands[0]) == compare.addr
                        and branch_target(branch.operands[0]) not in {i.addr for i in window}
                        and headlen_incoming.get(compare.addr) == {back.addr}
                        and all(i.addr not in incoming for i in window[1:] if i is not compare)
                        and all(i.addr == init.addr + 4 * j for j, i in enumerate(window))):
                    if (test.operands[1].startswith('#') and parse_imm(test.operands[1]) == 255
                            and back.addr + 4 in all_addrs
                            and all(reg_const(split_operands(i.operands[1][1:-1])[0]) not in
                                    {reg_const(r) for r in (counter, next_reg, byte)}
                                    for i in (load, store))):
                        src_base = split_operands(load.operands[1][1:-1])[0]
                        dst_base = split_operands(store.operands[1][1:-1])[0]
                        lines.extend(['    {', '        int __a64_copy_handled;',
                                      '        __u64 __a64_copy_result;',
                                      f'        ARM64_SIM_L_COPY_SCALAR8_INTO(__a64_copy_handled, __a64_copy_result, {reg_const(bound)}, {reg_const(src_base)}, {reg_const(dst_base)});',
                                      '        if (__a64_copy_handled) {',
                                      '            __u64 __a64_copy_count = (__a64_copy_result >> 8) & 4095ULL;',
                                      '            __u64 __a64_copy_byte = __a64_copy_result & 255ULL;',
                                      f'            ARM64_SIM_L_WRITE_REG_WIDTH({reg_const(counter)}, __a64_copy_count, ARM64_WIDTH_64);',
                                      '            if (__a64_copy_count) {',
                                      f'                ARM64_SIM_L_WRITE_REG_WIDTH({reg_const(next_reg)}, __a64_copy_count, ARM64_WIDTH_64);',
                                      f'                ARM64_SIM_L_WRITE_REG_WIDTH({reg_const(byte)}, __a64_copy_byte, ARM64_WIDTH_8);',
                                      '                if (!__a64_copy_byte) {',
                                      f'                    ARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_TST_IMM, {reg_const(byte)}, ARM64_REG_NONE, ARM64_REG_NONE, ARM64_REG_NONE, ARM64_WIDTH_32, ARM64_AUX_ALU(0, ARM64_MOD_NONE, 0), 255ULL);',
                                      f'                    goto {label(back.addr + 4)};',
                                      '                }', '            }',
                                      f'            ARM64_SIM_L_SET_SUB_FLAGS(ARM64_SIM_L_READ_REG({reg_const(bound)}), __a64_copy_count, ARM64_WIDTH_64);',
                                      f'            goto {label(branch_target(branch.operands[0]))};',
                                      '        }', '    }'])
                    lines.extend([f'{label(branch.addr)}:', '    {',
                                  f'        __u64 __a64_copy_bound = ARM64_SIM_L_READ_REG({reg_const(bound)});',
                                  f'        __u64 __a64_copy_index = ARM64_SIM_L_READ_REG({reg_const(counter)});',
                                  '        ARM64_SIM_L_SET_SUB_FLAGS(__a64_copy_bound, __a64_copy_index, ARM64_WIDTH_64);',
                                  f'        if (__a64_copy_index >= __a64_copy_bound) goto {label(branch_target(branch.operands[0]))};',
                                  '    }'])
                    fused.add(branch.addr)
                    continue
            # Recognized headlen guards must emit their bounded data pointer.
            if (insn.mnemonic == 'cmp' and index + 1 < len(insns)
                    and insns[index + 1].addr not in branches):
                branch = insns[index + 1]
                # Power-of-two CS bounds retain the existing flag lowering:
                # LLVM can turn a direct comparison into a masked temporary.
                cs_limit = (parse_imm(insn.operands[1])
                            if branch.mnemonic in {'b.hs', 'b.cs'} and
                            insn.operands[1].startswith('#') else 0)
                if (branch.mnemonic in {'b.eq', 'b.ne', 'b.cc', 'b.lo', 'b.hi', 'b.ls',
                                       'b.ge', 'b.lt', 'b.gt', 'b.le'} or
                        cs_limit > 0 and cs_limit & (cs_limit - 1)) and branch.addr not in incoming:
                    enc = encode(insn, rodata_idents, reloc_idents)
                    # Compare a high-bit slice by its equivalent bound on
                    # the original W value, preserving the slice and CMP flags.
                    range_source = None
                    if (index and insn.addr not in incoming and len(insn.operands) == 2
                            and insn.operands[1].startswith('#')):
                        shift_index = index - 1
                        while shift_index > 0:
                            between = insns[shift_index]
                            if (between.addr in incoming or between.mnemonic not in
                                    {'ldr', 'ldrb', 'ldrh', 'ldrsb', 'ldrsh', 'ldrsw'} or
                                    len(between.operands) != 2 or not between.operands[1].endswith(']')):
                                break
                            shift_index -= 1
                        shift = insns[shift_index]
                        if (shift.mnemonic in {'lsr', 'ubfx'} and
                                all(reg_const(i.operands[0]) not in
                                    {reg_const(shift.operands[0]), reg_const(shift.operands[1])}
                                    for i in insns[shift_index + 1:index]) and
                                shift.operands[2].startswith('#') and
                                reg_const(shift.operands[0]) == enc.dst and
                                insn.operands[0].startswith('w') and
                                reg_const(shift.operands[0]) != reg_const(shift.operands[1])):
                            amount = parse_imm(shift.operands[2])
                            if ((shift.mnemonic == 'lsr' and shift.operands[0].startswith('w')) or
                                    (shift.mnemonic == 'ubfx' and
                                     parse_imm(shift.operands[3]) == 32 - amount)):
                                adjust = int(branch.mnemonic in {'b.hi', 'b.ls'})
                                limit = ((parse_imm(insn.operands[1]) + adjust) << amount) - 1
                                if 0 < amount < 32 and 0 <= limit < (1 << 32):
                                    range_source = (reg_const(shift.operands[1]), limit)
                    if range_source is not None and branch.mnemonic in {'b.hi', 'b.ls', 'b.cs', 'b.hs', 'b.cc', 'b.lo'}:
                        source, limit = range_source
                        lines.extend([f'{label(branch.addr)}:',
                                      f'    ARM64_SIM_A64_CMP_LSR32({enc.dst}, {enc.imm}, {source}, {limit}U, '
                                      f'{COND[branch.mnemonic[2:]]}, '
                                      f'{label(branch_target(branch.operands[0]))});'])
                        fused.add(branch.addr)
                        continue
                    lines.extend([f'\t/* 0x{insn.addr:x}: {c_comment(insn.raw)}; '
                                  f'0x{branch.addr:x}: {c_comment(branch.raw)} */',
                                  f'{label(branch.addr)}:',
                                  f'\tARM64_SIM_A64_CMP_BRANCH({enc.op}, {enc.dst}, {enc.src}, '
                                  f'{enc.width}, {enc.aux}, {enc.imm}, '
                                  f'{COND[branch.mnemonic[2:]]}, '
                                  f'{label(branch_target(branch.operands[0]))});'])
                    fused.add(branch.addr)
                    continue
            limit = csel_signed_min(insns, index, incoming)
            if limit is not None:
                dst, lhs, rhs = map(reg_const, insn.operands[:3])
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
                continue
            append_insn(lines, insn, all_addrs, next_by_addr.get(insn.addr),
                        targets_by_addr.get(insn.addr),
                        rodata_idents, reloc_idents)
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
