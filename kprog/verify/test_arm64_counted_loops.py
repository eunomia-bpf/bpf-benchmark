"""Catch changed recurrence, skipped zero rounds, and alternate loop entries."""
import importlib.util
from pathlib import Path
import sys
from dataclasses import replace

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'arm64/micro-prog')]
spec = importlib.util.spec_from_file_location('counted_arm64_isa', ROOT / 'arm64/micro-prog/generate_micro_sim_proofs.py')
G = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = G
spec.loader.exec_module(G)
from verifier_shaping import _arm64_indexed_qword_loops, _arm64_literal_countdowns


def instructions(rows):
    return [G.NativeInsn(n * 4, op, args, '') for n, (op, args) in enumerate(rows)]


def countdown():
    return instructions([
        ('mov', ('w8', '#0x3ff')), ('mov', ('w19', 'w8')),
        ('cbz', ('x0', '0x1c')), ('sub', ('w8', 'w19', '#0x1')),
        ('mov', ('x25', 'x28')), ('cbnz', ('w19', '0x4')),
        ('nop', ()), ('ret', ())])


def copy():
    return instructions([
        ('and', ('w9', 'w3', '#0x3ff')), ('csel', ('w22', 'wzr', 'w9', 'eq')),
        ('mov', ('x9', 'xzr')), ('and', ('w8', 'w22', '#0x3f8')),
        ('ldr', ('x10', '[x2, x9]')), ('str', ('x10', '[x1, x9]')),
        ('add', ('x10', 'x9', '#0x10')), ('add', ('x9', 'x9', '#0x8')),
        ('cmp', ('x10', 'x22')), ('b.ls', ('0x10',)), ('ret', ())])


def lower(fn, insns, pred=None):
    return fn(list(range(len(insns))), insns, isa=G, incoming=set(), predecessors=pred or {})


def test_countdown_keeps_zero_round_and_native_operations():
    insns = countdown()
    plan = lower(_arm64_literal_countdowns, insns)
    assert 'bpf_for(__a64_countdown_iter, 0, 1024) {' in plan
    assert ('header', 1, 'ARM64_SIM_L_WRITE_REG_WIDTH(ARM64_X8, 1023U - (__u32)__a64_countdown_iter, ARM64_WIDTH_32);') in plan
    assert plan[plan.index('#else') + 1:plan.index('#endif')] == list(range(1, 6))
    # Original CB(N)Z uses the pre-decrement W19, so zero is a real round;
    # W8 must wrap on that round, rather than stopping at one.
    for initial in (0, 1, 2, 1023, 99999):
        old = initial
        for index in range(initial + 1):
            assert old == initial - index
            decremented = (old - 1) & 0xffffffff
            if old == 0:
                assert index == initial and decremented == 0xffffffff
                break
            old = decremented


def test_countdown_rejects_bypass_modified_counter_and_alternate_entry():
    original = countdown()
    for index, op, args in [(2, 'cbz', ('x0', '0x10')),
                             (3, 'sub', ('w8', 'w19', '#0x2')),
                             (4, 'mov', ('w19', 'w28')),
                             (2, 'bl', ('0x100',)),
                             (0, 'ldr', ('w8', '[x2]'))]:
        bad = list(original)
        bad[index] = replace(bad[index], mnemonic=op, operands=args)
        assert lower(_arm64_literal_countdowns, bad) == list(range(len(bad)))
    assert lower(_arm64_literal_countdowns, original, {8: {100}}) == list(range(len(original)))
    called = original + [G.NativeInsn(0x100, 'bl', ('0x4',), '')]
    assert lower(_arm64_literal_countdowns, called) == list(range(len(called)))


def test_renderer_keeps_modeled_helper_return_inside_countdown():
    from collections import OrderedDict
    insns = instructions([
        ('mov', ('w8', '#0x3ff')), ('mov', ('w19', 'w8')),
        ('bl', ('0x0',)), ('cbz', ('x0', '0x20')),
        ('sub', ('w8', 'w19', '#0x1')), ('mov', ('x25', 'x28')),
        ('cbnz', ('w19', '0x4')), ('nop', ()), ('ret', ())])
    insns[2] = replace(insns[2], reloc_symbol='bpf_ktime_get_ns')
    # The real renderer supplies None for helper return addresses. It must
    # distinguish that modeled fallthrough from an arbitrary body entry.
    text = G.render_program('countdown', 'entry', OrderedDict(entry=insns),
                            'raw', program_section='kprobe/test', linked_exit=True)
    assert 'bpf_for(__a64_countdown_iter, 0, 1024)' in text
    bad = lower(_arm64_literal_countdowns, insns, {16: {None}})
    assert bad == list(range(len(insns)))


def test_qword_preserves_each_access_and_final_comparison():
    insns = copy()
    plan = lower(_arm64_indexed_qword_loops, insns)
    assert 'bpf_for(__a64_qword_iter, 0, 127) {' in plan
    assert any(isinstance(i, tuple) and i[0] == 'header' and i[1] == 4 for i in plan)
    # Both native instructions and their order remain; CMP and the final
    # condition retain explicit replacements outside compare/branch fusion.
    assert plan[plan.index('#else') + 1:plan.index('#endif')] == list(range(4, 10))
    for length in range(1024):
        offsets, counter = [], 0
        while True:
            offsets.append(counter)
            endpoint = counter + 16
            counter += 8
            if endpoint > length:
                break
        assert offsets == [i * 8 for i in range(max(1, length // 8))]
        assert (counter, endpoint) == (len(offsets) * 8, len(offsets) * 8 + 8)


def test_qword_rejects_unbounded_length_changed_stride_and_body_entry():
    original = copy()
    for index, op, args in [(0, 'ldr', ('w9', '[x3]')),
                             (7, 'add', ('x9', 'x9', '#0x10')),
                             (2, 'mov', ('x9', 'x0')),
                             (3, 'bl', ('0x100',)),
                             (6, 'add', ('x10', 'x9', '#0x18'))]:
        bad = list(original)
        bad[index] = replace(bad[index], mnemonic=op, operands=args)
        assert lower(_arm64_indexed_qword_loops, bad) == list(range(len(bad)))
    assert lower(_arm64_indexed_qword_loops, original, {20: {100}}) == list(range(len(original)))
    called = original + [G.NativeInsn(0x100, 'bl', ('0x10',), '')]
    assert lower(_arm64_indexed_qword_loops, called) == list(range(len(called)))
