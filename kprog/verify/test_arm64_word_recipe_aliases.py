"""Recover full scalar spills through real zero-extending word definitions."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from frame_webs import frame_address_recipes, pack_frame_webs
from verifier_shaping import machine_blocks


def document(body):
    return '''---
name: word_alias
stack:
  - { id: 0, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,
      stack-id: default }
body:             |
''' + body


def test_full_spill_keeps_zero_extended_word_constants_and_signed_immediates():
    for value in [0, 1, 255, 0x7fffffff, -1, -2147483648]:
        for metadata in ['', ', implicit-def $r1']:
            source = document(f'''  bb.0:
    $w1 = MOV_ri_32 {value}{metadata}
    STD $r1, %stack.0, 0
    $r0 = LDD %stack.0, 0
    RET
''')
            result, report = pack_frame_webs(
                source, preserve_access_widths=True,
                separate_discriminator_slots=True)
            expected = value & 0xffffffff
            opcode = 'MOV_ri' if expected < 1 << 31 else 'LD_imm64'
            assert f'$r0 = {opcode} {expected}' in result
            assert '%stack.0' not in result and report['rematerialized'] == 1
            assert pack_frame_webs(source, preserve_access_widths=True)[0] == source


def test_word_copy_keeps_full_view_but_overwrite_invalidates_both_views():
    for overwrite in ['', '    $r2 = ADD_rr $r2, $r3\n']:
        body = '''  bb.0:
    $w1 = MOV_ri_32 -1
    $w2 = MOV_rr_32 $w1
''' + overwrite + '''    STD $r2, %stack.0, 0
    RET
'''
        recipes = frame_address_recipes(machine_blocks(body), word_aliases=True)
        if overwrite:
            assert recipes == {}
        else:
            assert list(recipes.values()) == [('LD_imm64 4294967295',)]


def test_helper_clobbers_only_caller_saved_constant_aliases():
    for reg in [1, 7]:
        body = f'''  bb.0:
    $w{reg} = MOV_ri_32 7
    JAL 1, csr_64
    STD $r{reg}, %stack.0, 0
    RET
'''
        recipes = frame_address_recipes(machine_blocks(body), word_aliases=True)
        assert list(recipes.values()) == ([('MOV_ri 7',)] if reg == 7 else [])


def test_immediate_private_store_keeps_full_or_word_extension():
    for store, load, lane, move in [('STD_imm', 'LDD', 'r', 'MOV_ri'),
                                    ('STW_imm', 'LDW32', 'w', 'MOV_ri_32')]:
        for value in [0, -1, -2147483648, 2147483647]:
            source = document(f'''  bb.0:
    {store} {value}, %stack.0, 0
    ${lane}0 = {load} %stack.0, 0
    RET
''')
            result, report = pack_frame_webs(
                source, preserve_access_widths=True,
                separate_discriminator_slots=True)
            assert f'${lane}0 = {move} {value}' in result
            assert '%stack.0' not in result and report['rematerialized'] == 1
