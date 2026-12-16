"""Preserve saved scalar fields when sharing an immutable loaded-word capture."""
from pathlib import Path
import re
import sys

sys.path[:0] = [str(Path(__file__).resolve().parents[1]),
                str(Path(__file__).resolve().parents[1] / 'arm64/micro-prog')]
from arm64.frame_extracts import shared_extract_plans, extract_reload
from arm64_frame_layout import frame_root_lifetime_valid
from frame_webs import pack_frame_webs
from verifier_shaping import machine_blocks


BODY = '''  bb.0:
    successors: %bb.1
    $r1 = LDD %stack.0, 0
    $r2 = COPY $r1
    $r2 = SRL_ri $r2, 36
    $w2 = AND_ri_32 $w2, 15, implicit-def $r2
    STW32 $w2, %stack.1, 0
    $w2 = COPY $w1
    $w2 = SRL_ri_32 $w2, 28
    STW32 $w2, %stack.2, 0
    STD_imm -1, %stack.0, 0
    JAL 1, csr_64
    JMP %bb.1
  bb.1:
    $w7 = LDW32 %stack.1, 0, implicit-def $r7
    $w8 = LDW32 %stack.2, 0
    RET
'''


def plan(body=BODY):
    blocks = machine_blocks(body)
    groups = []
    for slot in [1, 2]:
        group = []
        for n, block in blocks.items():
            for i, line in enumerate(block['lines']):
                if f'%stack.{slot}, 0' in line:
                    group.append((n, i, 'STW32' in line, 0, 4))
        groups.append(group)
    return shared_extract_plans(blocks, groups, 3, frame_root_lifetime_valid)


def evaluate_reload(text, captured):
    value = None
    for line in text.splitlines():
        if ' = LDD ' in line:
            value = captured
            continue
        instruction = re.search(r'= (\w+) \$[rw]\d+(?:, (-?\d+))?', line)
        opcode, immediate = instruction.groups()
        if opcode.endswith('_32'):
            value &= 0xffffffff
        if opcode.startswith('SRL'):
            value >>= int(immediate)
        elif opcode.startswith('AND'):
            value &= int(immediate)
    return value & 0xffffffff


def test_capture_preserves_fields_after_source_overwrite_and_helper_call():
    plans, snapshots, records = plan()
    assert set(plans) == {0, 1} and len(snapshots) == 1 and len(records) == 2
    for captured in [0, 1, 0x12345678abcdef01, 0xffffffffffffffff]:
        for web, expected in [(0, (captured >> 36) & 15),
                              (1, (captured & 0xffffffff) >> 28)]:
            slot, operations = plans[web]
            text = extract_reload('    $w7 = LDW32 %stack.1, 0', slot, operations)
            assert evaluate_reload(text, captured) == expected
            assert '%stack.0' not in text


def test_recaptured_word_on_loop_does_not_replace_an_older_saved_field():
    body = BODY.replace('    RET', '    successors: %bb.0\n    JMP %bb.0')
    # A fresh root reaches the next iteration's stores before either reload,
    # so every saved field is refreshed too.
    assert len(plan(body)[0]) == 2
    # This loop can reach reloads without refreshing the saved fields.
    body = BODY.replace('    successors: %bb.1\n',
                        '    successors: %bb.1, %bb.2\n', 1).replace(
        '    $r2 = COPY $r1',
        '    JEQ_ri $r1, 0, %bb.2\n  bb.1:\n    successors: %bb.2\n    $r2 = COPY $r1', 1)
    body = body.replace('    JMP %bb.1\n  bb.1:', '    JMP %bb.2\n  bb.2:\n    successors: %bb.0')
    assert plan(body)[0] == {}


def test_volatile_saved_fields_and_clobbered_expression_keep_their_spills():
    for body in [BODY.replace(
                     'STW32 $w2, %stack.1, 0', 'STW32 $w2, %stack.1, 0 :: (volatile store (s32))'),
                 BODY.replace('    STW32 $w2, %stack.1',
                              '    $r2 = ADD_rr $r2, $r3\n    STW32 $w2, %stack.1'),
                 BODY.replace('    STW32 $w2, %stack.1',
                              '    JAL 1, csr_64\n    STW32 $w2, %stack.1')]:
        assert plan(body)[0] == {}


def test_distinct_native_reads_are_not_replaced_with_the_same_capture():
    # The same source address may contain a different value on the second read.
    body = BODY.replace('    $w2 = COPY $w1',
                        '    $r1 = LDD %stack.0, 0\n    $w2 = COPY $w1')
    assert plan(body)[0] == {}


def test_packing_emits_one_capture_and_removes_only_replaced_field_stores():
    header = '---\nname: shared_fields\nstack:\n'
    for slot in range(3):
        header += (f"  - {{ id: {slot}, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,\n"
                   '      stack-id: default }\n')
    source = header + 'body:             |\n' + BODY
    result, report = pack_frame_webs(
        source, preserve_access_widths=True, live_byte_ranges=True,
        separate_discriminator_slots=True, shared_fields=frame_root_lifetime_valid)
    assert len(report['shared_fields']) == 2
    assert result.count('STD $r1, %stack.3, 0') == 1
    assert 'STW32' not in result
    assert 'STD_imm -1, %stack.0, 0' in result
    assert '$r7 = LDD %stack.3, 0' in result and '$r8 = LDD %stack.3, 0' in result


def test_captured_words_share_storage_only_with_disjoint_private_lifetimes():
    header = '---\nname: capture_coloring\nstack:\n'
    for slot in range(4):
        header += (f"  - {{ id: {slot}, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,\n"
                   '      stack-id: default }\n')
    for concurrent in [False, True]:
        body = BODY.replace('    $r1 = LDD %stack.0, 0',
                            '    STD $r3, %stack.3, 0\n' +
                            ('' if concurrent else '    $r6 = LDD %stack.3, 0\n') +
                            '    $r1 = LDD %stack.0, 0')
        if concurrent:
            body = body.replace('    RET', '    $r6 = LDD %stack.3, 0\n    RET')
        result, report = pack_frame_webs(
            header + 'body:             |\n' + body,
            preserve_access_widths=True, live_byte_ranges=True,
            separate_discriminator_slots=True, shared_fields=frame_root_lifetime_valid)
        assert report['extent'] == (16 if concurrent else 8)
        if concurrent:
            assert 'STD $r3, %stack.3, 0' in result
            assert 'STD $r1, %stack.4, 0' in result
        else:
            places = {p['slot']: p['offset'] for p in report['placement']}
            assert set(places) == {3, 4} and places[3] == places[4]
