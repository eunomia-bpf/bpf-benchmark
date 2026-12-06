"""Bind the budget proof to decoded native code and report storage obligations."""
import argparse
import collections
import hashlib
import importlib.util
import json
import sys
from pathlib import Path


OPEN_WRITES = (0x28DE, 0x3D3F, 0x1188, 0x117C, 0xFDD, 0xFF8,
               0x21A3, 0x1E6C, 0x21E7, 0x288A, 0x2F6B, 0x2F29,
               0x2EF2, 0x1CBC, 0x3F79, 0x3812, 0x4194)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("object_dir", type=Path)
    p.add_argument("native_json", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    sys.path[:0] = [str(a.root / "kprog"), str(a.root / "kprog/x86/micro-prog")]
    spec = importlib.util.spec_from_file_location(
        "native_context_decode", a.root / "kprog/x86/micro-prog/generate_micro_sim_proofs.py")
    isa = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = isa
    spec.loader.exec_module(isa)
    insns, functions, end, _ = isa.parse_native_linked_program("trusted_x86", a.object_dir)
    all_insns = [*insns, *(i for body in functions.values() for i in body)]
    by = {i.addr: i for i in all_insns}
    fixture = json.loads(a.native_json.read_text())
    # Compare every decoded row used by the independent selection proof.
    for r in fixture:
        i = by[int(r["P"], 16)]
        assert (i.end_addr, i.mnemonic, list(i.operands)) == (
            int(r["end"], 16), r["op"], r["args"]), r["P"]
    states, edges = {}, set()
    isa.check_definedness(all_insns, {}, end, isa, packet_abi=True,
                          incoming_states=states, cfg_edges=edges)
    contexts = collections.defaultdict(list)
    parents = collections.defaultdict(set)
    for (_, pc), state in states.items():
        contexts[pc].append(state)
    for src, dst in edges:
        parents[dst].add(src)
    regs = list(dict.fromkeys(r[0] for r in isa.REGS.values()))
    ri = {r: n for n, r in enumerate(regs)}

    def location(pc, operand):
        b, idx, scale, off = isa.parse_mem_terms(operand)
        values = set()
        for state in contexts[pc]:
            if b not in ri or type(state.aliases[ri[b]]) is not int:
                return None
            value = state.aliases[ri[b]] + off
            if idx != "X86_REG_NONE":
                if idx not in ri or state.constants[ri[idx]] is None:
                    return None
                value += state.constants[ri[idx]] << scale
            values.add(value)
        return values.pop() if len(values) == 1 else None

    def row(pc):
        i = by[pc]
        return dict(P=hex(pc), op=i.mnemonic, args=i.operands, symbol=i.reloc_symbol)

    def reaching(pc, register):
        pending, seen, found = list(parents[pc]), set(), []
        while pending:
            pc = pending.pop()
            if pc in seen:
                continue
            seen.add(pc)
            i = by[pc]
            if register in dict(i.effects.writes):
                found.append(row(pc))
            else:
                pending.extend(parents[pc])
        return sorted(found, key=lambda r: int(r["P"], 16))

    def size_bound(pc, register):
        # Demand analysis of the full helper-size register. A narrowing copy
        # provides an unsigned cap; AND and MOVZX may close the proof earlier.
        pending = [(pc, register, (1 << 64) - 1)]
        seen, roots, errors = set(), [], []
        while pending:
            pc, reg, cap = pending.pop()
            if (pc, reg, cap) in seen:
                continue
            seen.add((pc, reg, cap))
            if not parents[pc]:
                errors.append(dict(P=hex(pc), register=reg, reason="unrooted size"))
                continue
            for parent in parents[pc]:
                i = by[parent]
                if reg not in dict(i.effects.writes):
                    pending.append((parent, reg, cap))
                    continue
                aa = i.operands
                dst = isa.reg_info(aa[0]) if aa else None
                if not dst or dst[0] != reg or dst[2] or dst[1] < 32:
                    errors.append(dict(P=hex(parent), register=reg, reason="unsupported definition"))
                    continue
                cap2 = min(cap, (1 << dst[1]) - 1)
                if i.mnemonic == "mov" and isa.is_int(aa[1]):
                    bound = min(cap2, isa.parse_int(aa[1]) & ((1 << dst[1]) - 1))
                elif i.mnemonic == "xor" and aa[0] == aa[1]:
                    bound = 0
                elif i.mnemonic == "and" and isa.is_int(aa[1]):
                    bound = min(cap2, isa.parse_int(aa[1]) & ((1 << dst[1]) - 1))
                elif i.mnemonic == "movzx":
                    src = isa.reg_info(aa[1])
                    width = src[1] if src else isa.operand_width(aa[1])
                    bound = min(cap2, (1 << width) - 1)
                elif i.mnemonic == "mov" and isa.reg_info(aa[1]):
                    src = isa.reg_info(aa[1])
                    if src[2]:
                        errors.append(dict(P=hex(parent), reason="shifted source"))
                        continue
                    pending.append((parent, src[0], min(cap2, (1 << src[1]) - 1)))
                    continue
                elif i.mnemonic == "lea":
                    base, index, _, offset = isa.parse_mem_terms(aa[1])
                    if base == reg or index != "X86_REG_NONE" or offset < 0:
                        errors.append(dict(P=hex(parent), reason="LEA needs a separate interval proof"))
                        continue
                    source = size_bound(parent, base)
                    if not source["proved"]:
                        errors.extend(source["errors"])
                        continue
                    bound = min(cap2, source["upper_bound"] + offset)
                    roots.append(dict(P=hex(parent), bound=bound, op=i.mnemonic,
                                      args=aa, source_bound=source))
                    continue
                else:
                    errors.append(dict(P=hex(parent), register=reg, reason="size arithmetic needs a separate interval proof"))
                    continue
                roots.append(dict(P=hex(parent), bound=bound, op=i.mnemonic, args=aa))
        return dict(proved=bool(roots) and not errors,
                    upper_bound=max((r["bound"] for r in roots), default=None) if not errors else None,
                    states=len(seen), roots=roots, errors=errors)

    # Report actual bounded-write operands without equating an external-region
    # summary with an exact allocation and finite interval proof.
    writes = []
    for pc in OPEN_WRITES:
        i = by[pc]
        r = row(pc)
        if i.mnemonic == "call":
            size_reg = "X86_RDX" if i.reloc_symbol in {"memcpy", "memset"} else "X86_RSI"
            sizes = {s.constants[ri[size_reg]] for s in contexts[pc]}
            r.update(size_register=size_reg, constant_sizes=sorted(sizes, key=repr),
                     decoded_size_bound=size_bound(pc, size_reg),
                     destination_definitions=reaching(pc, "X86_RDI"),
                     missing_premise="Exact destination allocation and finite offset/length interval across both setup edges.")
        else:
            b, idx, scale, off = isa.parse_mem_terms(i.operands[0])
            width = isa.operand_width(i.operands[0]) // 8
            loc = location(pc, i.operands[0])
            r.update(base=b, index=idx, offset=off, width_bytes=width,
                     exact_stack_location=loc, base_definitions=reaching(pc, b),
                     missing_premise="Exact base allocation and finite field interval, independent of saved-root preservation.")
        r["saved_root_disjoint_proved"] = False
        writes.append(r)

    expected = {0x28DE: 4097, 0x1188: 4095, 0x117C: 4095,
                0xFDD: 255, 0xFF8: 255, 0x21A3: 63, 0x288A: 4097,
                0x2F6B: 8, 0x2F29: 8, 0x2EF2: 4, 0x1CBC: 63}
    for r in writes:
        if r["op"] == "call":
            bound = r["decoded_size_bound"]
            assert bound["proved"] and bound["upper_bound"] == expected[int(r["P"], 16)], r
    from dataclasses import replace
    size_mutations = []
    for pc, operands, target, register, limit in [
        (0x17DC, ("eax", "0xffff"), 0x28DE, "X86_RDX", 4097),
        (0xF89, ("esi", "ax"), 0xFDD, "X86_RSI", 255),
    ]:
        original = by[pc]
        by[pc] = replace(original, operands=operands)
        changed = size_bound(target, register)
        assert not changed["proved"] or changed["upper_bound"] > limit
        size_mutations.append(dict(P=hex(pc), target=hex(target), detected=True))
        by[pc] = original

    # These are candidate storage lifetimes, not a claim that no other
    # representation can retain the two origins.
    candidates = [
        ("native total register", 0x4284, "r13", "r14"),
        ("native remaining-budget cell", 0x4293, "QWORD PTR [rsp+0x28]", "rax"),
        ("earlier saved cursor cell", 0x42E4, "QWORD PTR [rsp+0x20]", "rax"),
        ("earlier saved cursor cell, direct-read path", 0x4313, "QWORD PTR [rsp+0x20]", "rcx"),
        ("selected length register", 0x437F, "r14", "rdi"),
        ("declared length cell", 0x4503, "QWORD PTR [rsp+0x38]", "rcx"),
    ]
    lifetimes = []
    for name, pc, destination, source in candidates:
        i = by[pc]
        assert list(i.operands) == [destination, source]
        r = dict(name=name, **row(pc))
        r["effect"] = "updated in place" if i.mnemonic == "add" else (
            "decremented in place" if i.mnemonic == "sub" else "overwritten")
        if isa.is_mem(destination):
            r["stack_location"] = location(pc, destination)
        lifetimes.append(r)

    report = dict(native_sha256=hashlib.sha256((a.object_dir / "trusted_x86.proof.o").read_bytes()).hexdigest(),
                  decoded_fixture_rows_checked=len(fixture), source_states=len(states),
                  source_cfg_edges=len(edges), source_frame_bytes=296,
                  saved_root_slot=[-256, -248], writes=writes,
                  size_mutations=size_mutations,
                  origin_lifetimes=lifetimes,
                  origin_capture_required="Capture T0 from native R13 and B0 from private cell -256 at a selected region entry; retain them separately from the native in-place updates. Sentinel progress requires its own representation.",
                  production_transformation=False)
    a.output.write_text(json.dumps(report, indent=2) + "\n")
    print("decoded rows checked", len(fixture), "open saved-root writes", len(writes),
          "origin storage updates", len(lifetimes))


if __name__ == "__main__":
    main()
