"""Detect wide replay of byte roots, stale snapshots and changed scalar indexing."""
from pathlib import Path
import json
import re
import sys
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import verifier_shaping as shaping


def source(bits=64):
    load = '$w2 = LDB32 %stack.0, 0, implicit-def $r2' if bits == 64 else '$r2 = LDB %stack.0, 0'
    lane, op, offset = ('r', 'ADD_ri', 1) if bits == 64 else ('w', 'ADD_ri_32', -256)
    return f'''---
name: byte_root
stack:
  - {{ id: 0, name: '', type: spill-slot, offset: 0, size: 1, alignment: 1,
      stack-id: default }}
  - {{ id: 1, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,
      stack-id: default }}
body:             |
  bb.0:
    $r1 = MOV_ri 255
    STB32 $w1, %stack.0, 0
    {load}
    ${lane}2 = {op} ${lane}2, {offset}
    STD $r2, %stack.1, 0
    $r7 = LDD %stack.1, 0
    RET
'''


def execute(document):
    head, body = document.split('body:             |', 1)
    cells = {int(m[1]): [None] * int(m[2]) for m in re.finditer(r'id: (\d+),[^\n]*size: (\d+),', head)}
    registers = {}
    for line in body.splitlines():
        line = line.strip().split(', implicit-def')[0]
        if not line or line.startswith(('bb.', 'successors:', 'liveins:')) or line == 'RET':
            continue
        immediate = re.fullmatch(r'\$r(\d+) = MOV_ri (-?\d+)', line)
        store = re.fullmatch(r'(STB32|STW32|STD) \$[rw](\d+), %stack\.(\d+), 0', line)
        load = re.fullmatch(r'\$[rw](\d+) = (LDB32|LDB|LDW32|LDW|LDD) %stack\.(\d+), 0', line)
        add = re.fullmatch(r'\$[rw](\d+) = (ADD_ri_32|ADD_ri) (?:killed )?\$[rw](\d+), (-?\d+)', line)
        if immediate:
            registers[int(immediate[1])] = int(immediate[2]) & ((1 << 64) - 1)
        elif store:
            width = {'STB32': 1, 'STW32': 4, 'STD': 8}[store[1]]
            cell = cells[int(store[3])]
            assert len(cell) >= width
            cell[:width] = list((registers[int(store[2])] & ((1 << (8 * width)) - 1)).to_bytes(width, 'little'))
        elif load:
            width = {'LDD': 8, 'LDW32': 4, 'LDW': 4, 'LDB32': 1, 'LDB': 1}[load[2]]
            value = cells[int(load[3])][:width]
            assert len(value) == width and None not in value
            registers[int(load[1])] = int.from_bytes(value, 'little')
        elif add:
            bits = 32 if add[2].endswith('_32') else 64
            registers[int(add[1])] = (registers[int(add[3])] + int(add[4])) & ((1 << bits) - 1)
        else:
            raise AssertionError(line)
    return registers


@pytest.mark.parametrize('bits', [32, 64])
@pytest.mark.parametrize('lifetimes', [False, True])
def test_replayed_byte_keeps_full_arithmetic_width(bits, lifetimes):
    before = source(bits)
    after, changes = shaping.rematerialize_frame_values(before, lifetimes=lifetimes, byte_roots=True)
    assert changes and all(c['root_bytes'] == 1 for c in changes)
    assert 'STD $r2, %stack.1' not in after
    expected = (255 - 256) & 0xffffffff if bits == 32 else 256
    assert execute(before)[7] == execute(after)[7] == expected
    _, ordinary = shaping.rematerialize_frame_values(before, lifetimes=lifetimes)
    assert ordinary == []


def test_changed_addressed_partial_and_volatile_byte_roots_keep_snapshot():
    original = source()
    for before in [original.replace('    $r7 = LDD', '    STB_imm 7, %stack.0, 0\n    $r7 = LDD'),
                   original.replace('    RET', '    $r3 = FI_ri %stack.0, 0\n    RET'),
                   original.replace('STB32 $w1, %stack.0, 0', 'STH32 $w1, %stack.0, 0'),
                   original.replace('STB32 $w1, %stack.0, 0', 'STB32 $w1, %stack.0, 0 :: (volatile store (s8))'),
                   original.replace('    $r7 = LDD', '    STW32 $w3, %stack.1, 4\n    $r7 = LDD')]:
        for lifetimes in [False, True]:
            after, changes = shaping.rematerialize_frame_values(before, lifetimes=lifetimes, byte_roots=True)
            assert changes == []
            assert 'STD $r2, %stack.1, 0' in after


def test_wide_read_of_byte_storage_is_not_changed_to_a_byte_read():
    before = source().replace('$w2 = LDB32 %stack.0, 0, implicit-def $r2', '$r2 = LDD %stack.0, 0')
    after, changes = shaping.rematerialize_frame_values(before, byte_roots=True)
    assert '$r7 = LDD %stack.0, 0' in after
    assert all('root_bytes' not in c for c in changes)


def test_two_byte_snapshots_follow_their_own_stores():
    before = source().replace('    $r7 = LDD', '    $r3 = LDD', 1).replace('    RET', '''    $r1 = MOV_ri 7
    STB32 $w1, %stack.0, 0
    $r2 = LDB %stack.0, 0
    STD $r2, %stack.1, 0
    $r7 = LDD %stack.1, 0
    RET''')
    after, changes = shaping.rematerialize_frame_values(before, lifetimes=True, byte_roots=True)
    assert len(changes) == 2
    assert execute(before)[3] == execute(after)[3] == 256
    assert execute(before)[7] == execute(after)[7] == 7


def test_arm_reference_index_keeps_prefix_ids_and_observed_halves():
    data = json.loads((Path(__file__).parent / 'fixtures/arm64_scalar_index.json').read_text())
    for case in data['cases']:
        ordinary = shaping.narrow_scalar_storage(case['input'])
        indexed = shaping.narrow_scalar_storage(case['input'], indexed_uses=True)
        assert ordinary == indexed == (case['expected'], case['changes']), case['name']


def test_symbol_recipe_reads_only_the_byte_root():
    before = source().replace('    $r2 = ADD_ri $r2, 1',
                              '    $r3 = LD_imm64 @lookup_base\n    $r2 = ADD_rr $r3, $r2')
    after, changes = shaping.rematerialize_frame_values(
        before, lifetimes=True, global_addresses=True, byte_roots=True)
    assert len(changes) == 1 and changes[0]['root_bytes'] == 1
    assert changes[0]['symbol'] == '@lookup_base'
    assert 'STD $r2, %stack.1, 0' not in after
    assert '= LDD %stack.0, 0' not in after
    assert after.count('= LDB %stack.0, 0') == 1
    assert '$r7 = LD_imm64 @lookup_base' in after


def word_source(bits=64):
    return (source(bits).replace('size: 1, alignment: 1', 'size: 4, alignment: 4')
            .replace('STB32', 'STW32').replace('LDB32', 'LDW32').replace('LDB', 'LDW')
            .replace('MOV_ri 255', 'MOV_ri 4294967295').replace(', -256', ', 1'))


@pytest.mark.parametrize('bits', [32, 64])
@pytest.mark.parametrize('lifetimes', [False, True])
def test_replayed_word_retains_zero_extension_and_arithmetic_wrap(bits, lifetimes):
    before = word_source(bits)
    after, changes = shaping.rematerialize_frame_values(
        before, lifetimes=lifetimes, word_roots=True)
    assert changes and all(c['root_bytes'] == 4 for c in changes)
    assert 'STD $r2, %stack.1' not in after
    assert '= LDD %stack.0, 0' not in after
    expected = 0 if bits == 32 else 1 << 32
    assert execute(before)[7] == execute(after)[7] == expected
    assert shaping.rematerialize_frame_values(before, lifetimes=lifetimes)[1] == []


@pytest.mark.parametrize('lifetimes', [False, True])
def test_changed_observed_partial_and_volatile_words_keep_snapshot(lifetimes):
    original = word_source()
    for before in [original.replace('    $r7 = LDD', '    STW_imm 7, %stack.0, 0\n    $r7 = LDD'),
                   original.replace('    RET', '    $r3 = FI_ri %stack.0, 0\n    RET'),
                   original.replace('STW32 $w1, %stack.0, 0', 'STH32 $w1, %stack.0, 0'),
                   original.replace('STW32 $w1, %stack.0, 0', 'STW32 $w1, %stack.0, 0 :: (volatile store (s32))'),
                   original.replace('implicit-def $r2', 'implicit-def $r3'),
                   original.replace('    $r7 = LDD', '    STW32 $w3, %stack.1, 4\n    $r7 = LDD')]:
        after, changes = shaping.rematerialize_frame_values(
            before, lifetimes=lifetimes, word_roots=True)
        assert changes == []
        assert 'STD $r2, %stack.1, 0' in after


def test_wide_read_of_word_storage_keeps_its_original_access_width():
    before = word_source().replace('$w2 = LDW32 %stack.0, 0, implicit-def $r2',
                                   '$r2 = LDD %stack.0, 0')
    after, changes = shaping.rematerialize_frame_values(before, word_roots=True)
    assert '$r7 = LDD %stack.0, 0' in after
    assert all('root_bytes' not in change for change in changes)
