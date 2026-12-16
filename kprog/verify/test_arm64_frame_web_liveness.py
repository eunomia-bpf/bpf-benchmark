"""Keep every observed byte definition when trimming AArch64 frame dataflow."""
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from frame_webs import pack_frame_webs
from frame_webs import _live_byte_definition_states


def document(blocks):
    header = '''---
name: byte_definitions
stack:
  - { id: 0, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,
      stack-id: default }
  - { id: 1, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,
      stack-id: default }
body:             |
'''
    return header + ''.join(
        f'  bb.{n}:\n' +
        ('    successors: ' + ', '.join(f'%bb.{t}' for t in targets) + '\n' if targets else '') +
        ''.join('    ' + line + '\n' for line in lines)
        for n, (targets, lines) in enumerate(blocks))


def same_layout(blocks):
    source = document(blocks)
    for preserve_widths in (False, True):
        reference = pack_frame_webs(source, preserve_access_widths=preserve_widths)
        actual = pack_frame_webs(source, preserve_access_widths=preserve_widths,
                                 live_byte_ranges=True)
        assert actual == reference


def test_byte_reaching_definitions_preserve_joins_overwrites_and_incoming_bytes():
    cases = [
        [([1, 2], ['STD $r1, %stack.0, 0']),
         ([3], ['STW32 $w2, %stack.0, 4']),
         ([3], ['STB32 $w3, %stack.0, 1']),
         ([], ['$r7 = LDD %stack.0, 0'])],
        [([1], ['STD $r1, %stack.0, 0']),
         ([1, 2], ['STB32 $w2, %stack.0, 0', '$r7 = LDD %stack.0, 0']),
         ([], ['$w8 = LDW32 %stack.0, 4'])],
        [([1, 2], []), ([3], ['STW32 $w1, %stack.0, 0']),
         ([3], []), ([], ['$w7 = LDW32 %stack.0, 0'])],
        [([1], ['STD $r1, %stack.0, 0']),
         ([], ['$w7 = LDB32 %stack.0, 0', 'STW32 $w2, %stack.0, 4']),
         ([2], ['STB32 $w3, %stack.0, 1', '$r8 = LDD %stack.0, 0'])],
    ]
    for blocks in cases:
        same_layout(blocks)


def test_byte_dataflow_keeps_exact_layout_across_mixed_width_cfgs():
    rng = random.Random(47912)
    widths = [(1, 'STB32', 'LDB32'), (1, 'STB32', 'LDB'), (2, 'STH32', 'LDH32'),
              (4, 'STW32', 'LDW32'), (8, 'STD', 'LDD')]
    for _ in range(96):
        blocks = []
        for n in range(6):
            targets = sorted({rng.randrange(6) for _ in range(rng.randrange(3))})
            lines = []
            for _ in range(rng.randrange(1, 6)):
                width, store, load = rng.choice(widths)
                slot = rng.randrange(2)
                offset = rng.randrange(8 // width) * width
                lane = 'r' if width == 8 or load == 'LDB' else 'w'
                if rng.randrange(2):
                    lines.append(f'{store} ${"r" if width == 8 else "w"}1, %stack.{slot}, {offset}')
                else:
                    lines.append(f'${lane}7 = {load} %stack.{slot}, {offset}')
            blocks.append((targets, lines))
        same_layout(blocks)


def test_byte_component_solver_keeps_root_unknowns_and_independent_overwrites():
    edges = {0: [1], 1: [2], 2: [1, 3], 3: [4], 4: [3, 5], 5: []}
    blocks = {n: dict(successors=targets) for n, targets in edges.items()}
    parents = {n: set() for n in edges}
    for n, targets in edges.items():
        for target in targets:
            parents[target].add(n)
    ops = {0: [(0, True, 0, 1)], 2: [(0, True, 1, 1)],
           4: [(0, True, 0, 1)]}
    definitions = {(0, 0): 1, (2, 0): 2, (4, 0): 3}
    live_after = {n: 3 if n != 5 else 0 for n in edges}
    result = _live_byte_definition_states(
        blocks, parents, ops, definitions, {0}, live_after, 2)
    assert result == {0: (2, 1), 1: (2, 5), 2: (2, 4),
                      3: (10, 4), 4: (8, 4), 5: (0, 0)}


def test_dead_lanes_stay_zero_without_losing_high_byte_root_values():
    # The high byte crosses a loop and a join. Its incoming unknown bit must
    # survive alongside both writes, while all unobserved bytes remain zero.
    blocks = {0: dict(successors=[1, 2]), 1: dict(successors=[1, 2]),
              2: dict(successors=[])}
    parents = {0: set(), 1: {0, 1}, 2: {0, 1}}
    ops = {1: [(0, True, 0, 1), (1, True, 7, 1)]}
    definitions = {(1, 0): 1, (1, 1): 2}
    for mask in (0, 1 << 7, (1 << 7) | 1):
        result = _live_byte_definition_states(
            blocks, parents, ops, definitions, {0},
            {0: mask, 1: mask, 2: mask}, 8)
        expected = {0: [0] * 8, 1: [0] * 8, 2: [0] * 8}
        for lane, definition in ((0, 2), (7, 4)):
            if mask & (1 << lane):
                expected[0][lane] = 1
                expected[1][lane] = definition
                expected[2][lane] = 1 | definition
        assert result == {n: tuple(value) for n, value in expected.items()}


def test_full_register_byte_reads_pack_disjoint_live_lanes():
    source = document([([], ['STB32 $w1, %stack.0, 0',
                             'STB32 $w2, %stack.1, 0',
                             '$r7 = LDB %stack.0, 0',
                             '$r8 = LDB %stack.1, 0'])])
    assert pack_frame_webs(source)[0] == source
    result, report = pack_frame_webs(source, preserve_access_widths=True,
                                     live_byte_ranges=True)
    assert report['extent'] == 2
    assert result.count(' = LDB ') == 2
    assert result.count('STB32 ') == 2
    assert 'size: 8, alignment: 8' in result


def test_byte_read_with_later_full_read_keeps_high_word_bytes():
    source = document([([], ['STD $r1, %stack.0, 0',
                             'STB32 $w2, %stack.0, 0',
                             '$r7 = LDB %stack.0, 0',
                             '$r8 = LDD %stack.0, 0'])])
    result, report = pack_frame_webs(source, preserve_access_widths=True,
                                     live_byte_ranges=True)
    assert report['extent'] == 8
    for opcode in ['STD ', 'STB32 ', ' = LDB ', ' = LDD ']:
        assert opcode in result


def test_full_cell_cycles_preserve_reaching_values_and_exact_packing():
    same_layout([
        ([1], ['STD $r1, %stack.0, 0']),
        ([1, 2], ['$r7 = LDD %stack.0, 0', 'STD $r2, %stack.1, 0']),
        ([3], ['STD $r3, %stack.0, 0']),
        ([1, 4], ['$r8 = LDD %stack.0, 0', '$r9 = LDD %stack.1, 0']),
        ([], ['$r7 = LDD %stack.1, 0']),
    ])


def test_discriminator_cells_keep_separate_spill_granules_without_wider_accesses():
    # Adjacent partial scalar stores otherwise lose each other's tag bounds.
    source = document([
        ([1], ['STW32 $w1, %stack.0, 0', 'STW32 $w2, %stack.1, 0']),
        ([2], ['$w7 = LDW32 %stack.0, 0', '$w7 = AND_ri_32 $w7, 255', 'JNE_ri_32 $w7, 7, %bb.2']),
        ([3], ['$w8 = LDW32 %stack.1, 0', '$w8 = AND_ri_32 $w8, 255', 'JNE_ri_32 $w8, 4, %bb.3']),
        ([], ['RET']),
    ]).replace('size: 8, alignment: 8', 'size: 4, alignment: 4')
    packed, report = pack_frame_webs(
        source, preserve_access_widths=True, live_byte_ranges=True,
        separate_discriminator_slots=True)
    places = report['placement']
    assert len(places) == 2
    assert all(p['size'] == 8 and p['alignment'] == 8 for p in places)
    assert abs(places[0]['offset'] - places[1]['offset']) >= 8
    assert packed.count('STW32 ') == 2 and packed.count('LDW32 ') == 2
    assert 'STD ' not in packed and '= LDD ' not in packed


def test_discriminator_separation_leaves_ordinary_scalar_cells_compact():
    source = document([([], ['STW32 $w1, %stack.0, 0',
                            'STW32 $w2, %stack.1, 0',
                            '$w7 = LDW32 %stack.0, 0',
                            '$w8 = LDW32 %stack.1, 0', 'RET'])]).replace(
                                'size: 8, alignment: 8', 'size: 4, alignment: 4')
    options = dict(preserve_access_widths=True, live_byte_ranges=True)
    assert pack_frame_webs(source, separate_discriminator_slots=True, **options) == pack_frame_webs(source, **options)


def test_separated_discriminator_granules_reuse_after_the_last_read():
    source = document([
        ([1], ['STW32 $w1, %stack.0, 0', '$w7 = LDW32 %stack.0, 0',
               '$w7 = AND_ri_32 $w7, 255', 'JNE_ri_32 $w7, 7, %bb.1']),
        ([2], ['STW32 $w2, %stack.1, 0', '$w8 = LDW32 %stack.1, 0',
               '$w8 = AND_ri_32 $w8, 255', 'JNE_ri_32 $w8, 4, %bb.2']),
        ([], ['RET']),
    ])
    _, report = pack_frame_webs(
        source, preserve_access_widths=True, live_byte_ranges=True,
        separate_discriminator_slots=True)
    assert report['extent'] == 8
    assert {p['offset'] for p in report['placement']} == {0}


def test_byte_zero_discriminators_keep_independent_spill_granules():
    for register, opcode in [('w', 'LDB32'), ('r', 'LDB')]:
        source = document([
            ([1], ['STB32 $w1, %stack.0, 0', 'STB32 $w2, %stack.1, 0']),
            ([2], [f'${register}7 = {opcode} %stack.0, 0',
                   f'JEQ_ri{"_32" if register=="w" else ""} ${register}7, 0, %bb.2']),
            ([3], [f'${register}8 = {opcode} %stack.1, 0',
                   f'JNE_ri{"_32" if register=="w" else ""} ${register}8, 0, %bb.3']),
            ([], ['RET']),
        ]).replace('size: 8, alignment: 8', 'size: 1, alignment: 1')
        options = dict(preserve_access_widths=True, live_byte_ranges=True)
        _, compact = pack_frame_webs(source, **options)
        packed, separated = pack_frame_webs(source, separate_discriminator_slots=True, **options)
        assert compact['extent'] == 2
        assert separated['extent'] == 16
        assert all(p['size'] == 8 and p['alignment'] == 8 for p in separated['placement'])
        assert len({p['offset'] // 8 for p in separated['placement']}) == 2
        assert packed.count('STB32 ') == 2
        assert packed.count(' = ' + opcode + ' ') == 2
