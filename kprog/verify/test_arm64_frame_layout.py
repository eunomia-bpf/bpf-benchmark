"""Catch compare redirection after a changed operand or caller-saved clobber."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'arm64/micro-prog'))
from arm64_frame_layout import redirect_zext32_compare
from arm64_frame_layout import narrow_u32_frame_cells
from verifier_shaping import narrow_byte_frame_lifetimes, reuse_frame_storage
import verifier_shaping as shaping
from scalar_payload_layout import layout_scalar_payloads


def document(extra='', op='JUGT', imm=4095):
    return f'''---
name: compare
body:             |
  bb.0:
    successors: %bb.1
    $r7 = MOV_rr $r2
    $r7 = SLL_ri $r7, 32
    $r7 = SRL_ri $r7, 32
{extra}    {op}_ri_32 $w2, {imm}, %bb.1, implicit $r2
  bb.1:
    RET
'''


def test_redirect_unsigned_compare_preserves_branch_and_bound():
    source = document()
    result, changes = redirect_zext32_compare(source)
    assert 'JUGT_ri $r7, 4095, %bb.1' in result
    assert len(changes) == 1
    assert 'implicit $r2' not in result


def test_keep_signed_and_high_unsigned_comparisons_in_low_word():
    for op, imm in [('JSGT', -1), ('JULT', 2147483648), ('JEQ', -1)]:
        result, changes = redirect_zext32_compare(document(op=op, imm=imm))
        assert f'{op}_ri_32 $w7, {imm}, %bb.1' in result
        assert len(changes) == 1


def test_changes_to_either_operand_and_call_clobbers_stop_redirection():
    for extra in ['    $w2 = MOV_ri_32 4\n', '    $r7 = ADD_ri $r7, 1\n',
                  '    JAL 1, csr_64, implicit-def $r0\n']:
        source = document(extra)
        result, changes = redirect_zext32_compare(source)
        assert result == source
        assert changes == []


def test_incomplete_or_other_shift_pair_keeps_original_compare():
    for source in [document().replace('SRL_ri $r7, 32', 'SRL_ri $r7, 31'),
                   document().replace('    $r7 = SRL_ri $r7, 32\n', '')]:
        result, changes = redirect_zext32_compare(source)
        assert result == source
        assert changes == []


def byte_document(value=7, extra='', load='LDD', offset=0):
    return f'''---
name: byte_cell
stack:
  - {{ id: 0, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,
      stack-id: default }}
body:             |
  bb.0:
    $r1 = MOV_ri {value}
{extra}    STD $r1, %stack.0, 0
    $r7 = {load} %stack.0, {offset}
    RET
'''


def test_full_scalar_byte_lifetime_keeps_zero_extended_word():
    for value in (0, 7, 255):
        original = byte_document(value)
        result, changes = narrow_byte_frame_lifetimes(original, full_width=True)
        assert len(changes) == 1
        assert 'STB32 $w1, %stack.1, 0' in result
        assert '$r7 = LDB %stack.1, 0' in result
        assert 'size: 1, alignment: 1' in result
        assert narrow_byte_frame_lifetimes(original) == (original, [])


def test_u32_cell_keeps_full_value_and_discriminator_comparison_operand():
    source = byte_document(7).replace(
        '    RET', '    JNE_ri $r7, 4, %bb.1\n  bb.1:\n    RET')
    result, changes = narrow_u32_frame_cells(source)
    assert changes == [0]
    assert 'size: 4, alignment: 4' in result
    assert 'STW32 $w1, %stack.0, 0' in result
    assert '$w7 = LDW32 %stack.0, 0' in result
    assert 'JNE_ri $r7, 4, %bb.1' in result


def test_u32_cell_preserves_high_bits_unknowns_partial_and_address_uses():
    sources = [byte_document(1 << 32), byte_document(-1),
               byte_document(extra='    $r1 = MOV_rr $r2\n'),
               byte_document(extra='    JAL 1, csr_64, implicit-def $r1\n'),
               byte_document(load='LDW32'),
               byte_document().replace('    RET', '    $r2 = FI_ri %stack.0, 0\n    RET'),
               byte_document().replace(
                   'STD $r1, %stack.0, 0', 'STD $r1, %stack.0, 0 :: (volatile store (s64))'),
               byte_document().replace('type: spill-slot', 'type: default')]
    for source in sources:
        assert narrow_u32_frame_cells(source) == (source, [])


def test_u32_cell_keeps_explicit_access_metadata_and_mixed_initialization_unchanged():
    source = byte_document().replace('STD $r1, %stack.0, 0',
                                     'STD $r1, %stack.0, 0 :: (store (s64))')
    assert narrow_u32_frame_cells(source) == (source, [])
    partial = byte_document().replace('    $r7 = LDD',
        '    STW32 $w2, %stack.0, 0\n    $r7 = LDD')
    assert narrow_u32_frame_cells(partial) == (partial, [])


def test_u32_cell_does_not_truncate_a_pointer_typed_context_field_load():
    source = byte_document(extra='    $w1 = LDW32 $r2, 0\n')
    assert narrow_u32_frame_cells(source) == (source, [])


def test_u32_cell_keeps_the_mask_that_proves_its_stored_numeric_value():
    source = byte_document(extra='    $r1 = LDD $r2, 0\n    $r1 = AND_ri $r1, 15\n')
    result, changes = narrow_u32_frame_cells(source)
    assert changes == [0]
    assert '$r1 = AND_ri $r1, 15' in result
    assert 'STW32 $w1, %stack.0, 0' in result


def test_u32_cell_requires_every_branch_store_to_preserve_the_upper_half():
    for definition, narrow in [('$r1 = MOV_ri 2147483647', True),
                               ('$r1 = LD_imm64 4294967296', False),
                               ('$r1 = MOV_rr $r2', False)]:
        source = byte_document().replace(
            '    $r7 = LDD',
            '    successors: %bb.1, %bb.2\n'
            '  bb.1:\n    successors: %bb.2\n'
            f'    {definition}\n    STD $r1, %stack.0, 0\n'
            '  bb.2:\n    $r7 = LDD')
        result, changes = narrow_u32_frame_cells(source)
        if narrow:
            assert changes == [0]
            assert result.count('STW32 ') == 2
            assert '$w7 = LDW32 %stack.0, 0' in result
        else:
            assert (result, changes) == (source, [])


def u32_chain(extra=''):
    source = byte_document(extra=extra)
    source = source.replace('body:             |',
        "  - { id: 1, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,\n"
        "      stack-id: default }\nbody:             |")
    return source.replace('    $r7 = LDD %stack.0, 0',
        '    $r2 = LDD %stack.0, 0\n'
        '    STD $r2, %stack.1, 0\n'
        '    $r7 = LDD %stack.1, 0')


def test_u32_proof_follows_private_cells_from_a_scalar_initializer():
    result, changes = narrow_u32_frame_cells(u32_chain())
    assert changes == [0, 1]
    assert result.count('size: 4, alignment: 4') == 2
    assert '$w2 = LDW32 %stack.0, 0' in result
    assert 'STW32 $w2, %stack.1, 0' in result
    assert '$w7 = LDW32 %stack.1, 0' in result


def test_u32_proof_does_not_seed_copies_from_pointer_fields_or_unknowns():
    for extra in ['    $w1 = LDW32 $r3, 0\n', '    $r1 = MOV_rr $r3\n']:
        source = u32_chain(extra)
        assert narrow_u32_frame_cells(source) == (source, [])


def test_u32_copy_cycle_without_initializer_stays_unproved():
    source = u32_chain().replace('    $r1 = MOV_ri 7',
                                 '    $r1 = LDD %stack.1, 0')
    assert narrow_u32_frame_cells(source) == (source, [])


def test_u32_proof_retains_address_observed_roots_and_dependent_cells():
    source = u32_chain().replace('    RET', '    $r3 = FI_ri %stack.0, 0\n    RET')
    assert narrow_u32_frame_cells(source) == (source, [])


def test_u32_proof_keeps_loads_before_initialization_full_width():
    source = byte_document().replace('  bb.0:\n',
                                    '  bb.0:\n    $r8 = LDD %stack.0, 0\n')
    assert narrow_u32_frame_cells(source) == (source, [])


def test_u32_proof_keeps_a_join_path_without_complete_initialization():
    source = byte_document().replace(
        '    $r1 = MOV_ri 7\n    STD $r1, %stack.0, 0',
        '    successors: %bb.1, %bb.2\n'
        '  bb.1:\n    successors: %bb.2\n'
        '    $r1 = MOV_ri 7\n    STD $r1, %stack.0, 0\n'
        '  bb.2:')
    assert narrow_u32_frame_cells(source) == (source, [])


def test_byte_compaction_keeps_high_bits_clobbers_and_partial_reads():
    for source in (byte_document(256), byte_document(-1),
                   byte_document(extra='    JAL 1, csr_64, implicit-def $r1\n'),
                   byte_document(offset=4)):
        assert narrow_byte_frame_lifetimes(source, full_width=True) == (source, [])


def test_unsigned_byte_load_spills_keep_exact_zero_extended_values():
    for lane, opcode in [('r', 'LDB'), ('w', 'LDB32')]:
        source = byte_document(extra=f'    ${lane}1 = {opcode} $r2, 0\n')
        result, changes = narrow_byte_frame_lifetimes(source, full_width=True)
        assert len(changes) == 1
        assert f'${lane}1 = {opcode} $r2, 0' in result
        assert 'STB32 $w1, %stack.1, 0' in result
        assert '$r7 = LDB %stack.1, 0' in result
        assert narrow_byte_frame_lifetimes(source) == (source, [])


def test_byte_load_fact_does_not_narrow_signed_wider_or_clobbered_values():
    for extra in ['    $r1 = LDSB $r2, 0\n',
                  '    $w1 = LDH32 $r2, 0\n',
                  '    $w1 = LDB32 $r2, 0\n    JAL 1, csr_64, implicit-def $r1\n',
                  '    $w1 = LDB32 $r2, 0\n    $r1 = MOV_rr $r3\n']:
        source = byte_document(extra=extra)
        assert narrow_byte_frame_lifetimes(source, full_width=True) == (source, [])


def test_byte_compaction_rejects_unknown_store_reaching_join():
    source = byte_document().replace(
        '    STD $r1, %stack.0, 0\n',
        '    STD $r1, %stack.0, 0\n'
        '    successors: %bb.1, %bb.2\n'
        '  bb.1:\n'
        '    successors: %bb.2\n'
        '    STD $r2, %stack.0, 0\n'
        '  bb.2:\n')
    assert narrow_byte_frame_lifetimes(source, full_width=True) == (source, [])


def test_full_register_byte_reloads_pack_without_overlapping_live_bytes():
    source = '''---
name: byte_cells
stack:
  - { id: 0, name: '', type: spill-slot, offset: 0, size: 1, alignment: 1,
      stack-id: default }
  - { id: 1, name: '', type: spill-slot, offset: 0, size: 1, alignment: 1,
      stack-id: default }
body:             |
  bb.0:
    STB32 $w1, %stack.0, 0
    STB32 $w2, %stack.1, 0
    $r7 = LDB %stack.0, 0
    $r8 = LDB %stack.1, 0
    RET
'''
    assert reuse_frame_storage(source) == (source, [])
    result, changes = reuse_frame_storage(source, full_width_bytes=True)
    assert changes
    assert 'size: 2, alignment: 1' in result
    assert '$r7 = LDB %stack.0, 0' in result
    assert '$r8 = LDB %stack.0, 1' in result
    assert 'STB32 $w2, %stack.0, 1' in result


def test_arm_scalar_comparison_storage_keeps_default_and_pointer_components():
    source = byte_document().replace('  bb.0:\n', '  bb.0:\n    successors: %bb.1\n').replace(
        '    RET\n', '    JUGT_rr $r7, $r2, %bb.1\n  bb.1:\n    RET\n')
    module = ('--- |\n  @arena = internal global [8 x i8] zeroinitializer, '
              'section ".bss.kprog_stack", align 8\n')
    default, _ = layout_scalar_payloads([module, source], shaping.machine_blocks, shaping.register_effects)
    assert not any('@__kprog_scalar_spills' in d for d in default)
    relocated, _ = layout_scalar_payloads([module, source], shaping.machine_blocks,
                                         shaping.register_effects, preserve_ordered_comparisons=False)
    assert any('@__kprog_scalar_spills' in d for d in relocated)
    assert 'JUGT_rr $r7, $r2, %bb.1' in relocated[1]
    pointer_source = source.replace('$r1 = MOV_ri 7', '$r1 = MOV_rr $r2')
    retained, _ = layout_scalar_payloads([module, pointer_source], shaping.machine_blocks,
                                        shaping.register_effects, preserve_ordered_comparisons=False)
    assert not any('@__kprog_scalar_spills' in d for d in retained)


def test_private_scalar_cells_move_only_with_explicit_layout_selection():
    source = byte_document().replace('type: spill-slot', 'type: default')
    module = ('--- |\n  @arena = internal global [8 x i8] zeroinitializer, '
              'section ".bss.kprog_stack", align 8\n')
    original, _ = layout_scalar_payloads([module, source], shaping.machine_blocks,
                                         shaping.register_effects)
    assert original == [module, source]
    relocated, changes = layout_scalar_payloads([module, source], shaping.machine_blocks,
        shaping.register_effects, include_private_cells=True)
    assert changes
    assert '@__kprog_scalar_spills' in relocated[0]
    assert 'STD $r1, %stack.0, 0' not in relocated[1]
    assert '$r7 = LDD %stack.0, 0' not in relocated[1]


def test_address_observed_and_pointer_private_cells_keep_frame_representation():
    source = byte_document().replace('type: spill-slot', 'type: default')
    module = ('--- |\n  @arena = internal global [8 x i8] zeroinitializer, '
              'section ".bss.kprog_stack", align 8\n')
    for retained in (source.replace('$r1 = MOV_ri 7', '$r1 = MOV_rr $r2'),
                     source.replace('    RET', '    $r2 = FI_ri %stack.0, 0\n    RET')):
        result, changes = layout_scalar_payloads([module, retained], shaping.machine_blocks,
            shaping.register_effects, include_private_cells=True)
        assert result == [module, retained]
        assert not changes


def test_private_immediate_initialization_keeps_exact_bits_and_scalar_type():
    module = ('--- |\n  @arena = internal global [8 x i8] zeroinitializer, '
              'section ".bss.kprog_stack", align 8\n')
    for immediate in (0, 255, -1, -2147483648):
        source = byte_document().replace('type: spill-slot', 'type: default').replace(
            '    STD $r1, %stack.0, 0', f'    STD_imm {immediate}, %stack.0, 0')
        original, _ = layout_scalar_payloads([module, source], shaping.machine_blocks,
                                             shaping.register_effects)
        assert original == [module, source]
        result, changes = layout_scalar_payloads([module, source], shaping.machine_blocks,
            shaping.register_effects, include_private_cells=True)
        assert changes
        assert '@__kprog_scalar_spills' in result[0]
        assert f'STD_imm {immediate}, killed $r' in result[1]
        assert '%stack.0' not in result[1].split('body:             |')[1]


def test_immediate_initialization_does_not_scalarize_later_pointer_store():
    source = byte_document().replace('type: spill-slot', 'type: default').replace(
        '    $r1 = MOV_ri 7', '    STD_imm 0, %stack.0, 0\n    $r1 = MOV_rr $r2')
    module = ('--- |\n  @arena = internal global [8 x i8] zeroinitializer, '
              'section ".bss.kprog_stack", align 8\n')
    result, changes = layout_scalar_payloads([module, source], shaping.machine_blocks,
        shaping.register_effects, include_private_cells=True)
    # The unobserved initial zero may move; the actual pointer store and load
    # remain connected through a frame cell.
    assert 'STD $r1, %stack.' in result[1]
    assert '$r7 = LDD %stack.' in result[1]


def test_private_immediate_store_keeps_address_observed_cell():
    source = byte_document().replace('type: spill-slot', 'type: default').replace(
        '    STD $r1, %stack.0, 0', '    STD_imm 0, %stack.0, 0').replace(
        '    RET', '    $r2 = FI_ri %stack.0, 0\n    RET')
    module = ('--- |\n  @arena = internal global [8 x i8] zeroinitializer, '
              'section ".bss.kprog_stack", align 8\n')
    result, changes = layout_scalar_payloads([module, source], shaping.machine_blocks,
        shaping.register_effects, include_private_cells=True)
    assert result == [module, source]
    assert not changes


def test_arm_width_preservation_keeps_live_u32_cells_disjoint():
    # Three live four-byte values must fit three distinct aligned lanes.
    # Widening them would undo ARM64 frame compaction before allocation.
    from frame_webs import pack_frame_webs
    declarations = ''.join(
        f"  - {{ id: {i}, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,\n"
        "      stack-id: default }\n" for i in range(3))
    source = '---\nname: narrow_cells\nstack:\n' + declarations + """body:             |
  bb.0:
    $w1 = LDW32 $r6, 0
    $w2 = LDW32 $r6, 4
    $w3 = LDW32 $r6, 8
    STW32 $w1, %stack.0, 0
    STW32 $w2, %stack.1, 0
    STW32 $w3, %stack.2, 0
    $w7 = LDW32 %stack.0, 0
    $w8 = LDW32 %stack.1, 0
    $w9 = LDW32 %stack.2, 0
    RET
"""
    _, ordinary = pack_frame_webs(source)
    result, compact = pack_frame_webs(source, preserve_access_widths=True)
    assert len(ordinary['widened']) == 3
    assert compact['widened'] == []
    assert compact['extent'] == 12
    assert 'size: 16, alignment: 8' in result
    offsets = [entry['offset'] for entry in compact['placement']]
    assert sorted(offsets) == [0, 4, 8]
    assert result.count('STW32 ') == 3
    assert result.count('LDW32 %stack.') == 3
    assert 'STD ' not in result
    assert ' = LDD ' not in result


def test_root_event_walk_preserves_spill_overwrite_and_reload_order():
    from arm64_frame_layout import frame_root_lifetime_valid
    for lines, spill, reloads, expected in [
        (['STD $r1, %stack.0, 0', 'STD $r2, %stack.1, 0', '$r3 = LDD %stack.1, 0'], (0, 1), {(0, 2)}, True),
        (['STD $r2, %stack.1, 0', 'STD $r1, %stack.0, 0', '$r3 = LDD %stack.1, 0'], (0, 0), {(0, 2)}, False),
        (['$r3 = LDD %stack.1, 0', 'STD $r2, %stack.1, 0'], (0, 1), {(0, 0)}, False),
        (['STD $r2, %stack.1, 0', 'STD $r1, %stack.10, 0', '$r3 = LDD %stack.1, 0'], (0, 0), {(0, 2)}, True),
    ]:
        blocks = {0: dict(lines=lines, successors=[])}
        refs = [(0, i, line) for i, line in enumerate(lines) if '%stack.0' in line or '%stack.10' in line]
        assert frame_root_lifetime_valid(blocks, spill, 0, refs, reloads) is expected


def test_root_event_walk_rejects_missing_spill_on_one_join_path():
    from arm64_frame_layout import frame_root_lifetime_valid
    blocks = {0: dict(successors=[1, 2]), 1: dict(successors=[3]),
              2: dict(successors=[3]), 3: dict(successors=[])}
    assert not frame_root_lifetime_valid(blocks, (1, 0), 0, [], {(3, 0)})
    assert frame_root_lifetime_valid(blocks, (0, 0), 0, [], {(3, 0)})


def test_root_event_walk_keeps_root_changes_across_backedges():
    from arm64_frame_layout import frame_root_lifetime_valid
    blocks = {0: dict(successors=[1]), 1: dict(successors=[2, 3]),
              2: dict(successors=[1]), 3: dict(successors=[])}
    assert not frame_root_lifetime_valid(
        blocks, (0, 0), 0, [(2, 0, 'STD $r1, %stack.0, 0')], {(1, 0)})
    # Each visit to the spill refreshes the snapshot after the root changes.
    assert frame_root_lifetime_valid(
        blocks, (1, 1), 0, [(1, 0, 'STD $r1, %stack.0, 0')], {(1, 2)})


def test_root_event_walk_ignores_unreachable_root_changes():
    from arm64_frame_layout import frame_root_lifetime_valid
    blocks = {0: dict(successors=[1]), 1: dict(successors=[]),
              2: dict(successors=[1])}
    assert frame_root_lifetime_valid(
        blocks, (0, 0), 0, [(2, 0, 'STD $r1, %stack.0, 0')], {(1, 0)})


def root_reconstruction_document(overwrite=''):
    return '''---
name: reconstruct
stack:
  - { id: 0, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,
      stack-id: default }
  - { id: 1, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,
      stack-id: default }
body:             |
  bb.0:
    STD $r1, %stack.0, 0
    $r2 = LDD %stack.0, 0
    $r2 = ADD_ri $r2, 8
    STD $r2, %stack.1, 0
''' + overwrite + '''    $r3 = LDD %stack.1, 0
    RET
'''


def test_sparse_arm_frame_walk_matches_existing_reconstruction_output():
    for overwrite, expected_count in [('', 1), ('    STD $r4, %stack.0, 0\n', 0)]:
        source = root_reconstruction_document(overwrite)
        prior = shaping.rematerialize_frame_values(source)
        current = shaping.rematerialize_frame_values(source, sparse_root_walk=True)
        assert current == prior
        assert len(current[1]) == expected_count


def test_live_byte_webs_keep_partial_join_loop_and_dead_store_rewrites():
    # Dropping a byte before its next read would separate definitions which
    # must share storage. Dead bytes must not change component numbering.
    bodies = [
        '''  bb.0:
    STD_imm 1, %stack.0, 0
    $r1 = LDD %stack.0, 0
    STD_imm 2, %stack.0, 0
    $r2 = LDD %stack.0, 0
    RET
''',
        '''  bb.0:
    successors: %bb.1, %bb.2
    STD_imm 0, %stack.0, 0
  bb.1:
    successors: %bb.3
    STB_imm 1, %stack.0, 0
  bb.2:
    successors: %bb.3
    STH_imm 2, %stack.0, 2
  bb.3:
    $r1 = LDD %stack.0, 0
    RET
''',
        '''  bb.0:
    successors: %bb.1, %bb.2
  bb.1:
    successors: %bb.3
    STD_imm 1, %stack.0, 0
  bb.2:
    successors: %bb.3
  bb.3:
    $r1 = LDD %stack.0, 0
    STD_imm 2, %stack.0, 0
    $r2 = LDD %stack.0, 0
    RET
''',
        '''  bb.0:
    successors: %bb.1
  bb.1:
    successors: %bb.2, %bb.3
    $r1 = LDD %stack.0, 0
  bb.2:
    successors: %bb.1
    STW_imm 7, %stack.0, 4
  bb.3:
    RET
''',
        '''  bb.0:
    successors: %bb.1
    STD_imm 1, %stack.0, 0
    STD_imm 2, %stack.0, 0
  bb.1:
    STB_imm 3, %stack.0, 7
    RET
''',
        '''  bb.0:
    successors: %bb.1
    STB_imm 1, %stack.0, 0
  bb.1:
    successors: %bb.2
    $r1 = LDH32 %stack.0, 0
  bb.2:
    STD_imm 2, %stack.0, 0
    $r2 = LDD %stack.0, 0
    RET
''',
    ]
    header = '''---
name: byte_webs
stack:
  - { id: 0, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,
      stack-id: default }
body:             |
'''
    for index, body in enumerate(bodies):
        source = header + body
        assert shaping.split_word_lifetime_webs(source, live_byte_ranges=True) == shaping.split_word_lifetime_webs(source), index


def test_arm_discriminator_compaction_keeps_u32_store_and_zero_extension():
    module = ('--- |\n  @arena = internal global [8 x i8] zeroinitializer, '
              'section ".bss.kprog_stack", align 8\n')
    source = byte_document().replace('    STD $r1, %stack.0, 0', '    STW32 $w1, %stack.0, 0').replace(
        '$r7 = LDD', '$w7 = LDW32').replace('    RET', '    JNE_ri_32 $w7, 13, %bb.1\n  bb.1:\n    RET')
    options = dict(preserve_ordered_comparisons=False, include_private_cells=True)
    wide, report = layout_scalar_payloads([module, source], shaping.machine_blocks,
        shaping.register_effects, **options)
    narrow, report2 = layout_scalar_payloads([module, source], shaping.machine_blocks,
        shaping.register_effects, preserve_discriminator_widths=True, **options)
    assert report[0]['discriminator_components'] == 1
    assert report2[0]['discriminator_components'] == 1
    assert 'STD $r1' in wide[1] and '$r7 = LDD' in wide[1]
    assert 'STW32 $w1' in narrow[1] and '$w7 = LDW32' in narrow[1]
    assert 'size: 4, alignment: 4' in narrow[1]
    assert 'MOV_rr_32 $w7' not in narrow[1]


def test_arm_discriminator_compaction_retains_full_or_mixed_word_accesses():
    module = ('--- |\n  @arena = internal global [8 x i8] zeroinitializer, '
              'section ".bss.kprog_stack", align 8\n')
    source = byte_document().replace('    RET', '    JNE_ri $r7, 13, %bb.1\n  bb.1:\n    RET')
    options = dict(preserve_ordered_comparisons=False, include_private_cells=True)
    for source in [source, source.replace('    $r7 = LDD', '    renamable $w6 = LDW32 %stack.0, 0\n    $r7 = LDD')]:
        prior = layout_scalar_payloads([module, source], shaping.machine_blocks,
            shaping.register_effects, **options)
        current = layout_scalar_payloads([module, source], shaping.machine_blocks,
            shaping.register_effects, preserve_discriminator_widths=True, **options)
        assert current == prior


def test_u32_cell_preserve_discriminators_skips_tag_compare():
    source = byte_document(9).replace(
        '    RET', '    JEQ_ri_32 $w7, 9, %bb.1\n  bb.1:\n    RET')
    result, changes = narrow_u32_frame_cells(source, preserve_discriminators=True)
    assert result == source
    assert changes == []


def test_widen_u32_spill_slots_gives_dedicated_8byte_slots():
    from arm64_frame_layout import widen_u32_spill_slots
    source = byte_document(9).replace('size: 8, alignment: 8', 'size: 4, alignment: 4')
    result, widened = widen_u32_spill_slots(source)
    assert widened == [0]
    assert 'size: 8, alignment: 8' in result
    assert 'size: 4, alignment: 4' not in result


def test_tag_compare_slots_tracks_cross_block_tag_compare():
    from arm64_frame_layout import tag_compare_slots, widen_u32_spill_slots
    source = '''---
name: xblk_tag
stack:
  - { id: 0, name: '', type: spill-slot, offset: 0, size: 4, alignment: 4,
      stack-id: default }
  - { id: 1, name: '', type: spill-slot, offset: 0, size: 4, alignment: 4,
      stack-id: default }
body:             |
  bb.0:
    successors: %bb.1
    $w6 = LDW32 %stack.0, 0
    $w7 = LDW32 %stack.1, 0
    JMP %bb.1
  bb.1:
    successors: %bb.2
    $r1 = MOV_ri 1
    JMP %bb.2
  bb.2:
    JEQ_ri_32 killed renamable $w6, 9, %bb.3
  bb.3:
    RET
'''
    body = source.split('body:             |', 1)[1]
    slots = tag_compare_slots(body)
    assert slots == {0}
    res, widened = widen_u32_spill_slots(source, only_slots=slots)
    assert widened == [0]
