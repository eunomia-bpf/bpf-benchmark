"""Preserve narrow spill truncation, joins and helper clobbers when rebuilding constants."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from verifier_shaping import rematerialize_frame_constants


def document(width, body):
    return ('---\nname: narrow_constant\nstack:\n'
            f"  - {{ id: 0, name: '', type: spill-slot, offset: 0, size: {width}, alignment: {width},\n"
            '      stack-id: default }\nbody:             |\n'+body)


def test_narrow_constants_keep_store_truncation_and_reload_register_width():
    for width,store,load,lane in [(1,'STB32','LDB32','w'),(1,'STB32','LDB','r'),(4,'STW32','LDW32','w')]:
        for value in [-1,0,255,256,0x100000001]:
            source=document(width,f'  bb.0:\n    $r1 = LD_imm64 {value}\n    {store} $w1, %stack.0, 0\n    ${lane}7 = {load} %stack.0, 0\n    RET\n')
            result,changes=rematerialize_frame_constants(source,narrow_cells=True)
            expected=value&((1<<(width*8))-1)
            if lane=='w' and expected>=1<<31:expected-=1<<32
            assert f'${lane}7 = MOV_ri'+('_32'if lane=='w'else'')+f' {expected}' in result
            assert '%stack.0'not in result and changes
            assert rematerialize_frame_constants(source)==(source,[])


def test_narrow_constants_do_not_assume_incoming_or_clobbered_register_values():
    for setup in ['', '    $r1 = MOV_ri 0\n    JAL 1, csr_64\n']:
        source=document(1,'  bb.0:\n'+setup+'    STB32 $w1, %stack.0, 0\n    $w7 = LDB32 %stack.0, 0\n    RET\n')
        assert rematerialize_frame_constants(source,narrow_cells=True)==(source,[])


def test_narrow_constants_keep_partial_volatile_and_address_observed_cells():
    base='  bb.0:\n    $r1 = MOV_ri 0\n    STB32 $w1, %stack.0, 0\n    $w7 = LDB32 %stack.0, 0\n    RET\n'
    cases=[document(4,base.replace('    RET','    $w8 = LDW32 %stack.0, 0\n    RET')),document(1,base.replace('    RET','    $r3 = MOV_rr %stack.0\n    RET')),document(1,base.replace('STB32 $w1, %stack.0, 0','STB32 $w1, %stack.0, 0 :: (volatile store (s8) into %ir.x)'))]
    for source in cases:assert rematerialize_frame_constants(source,narrow_cells=True)==(source,[])


def test_narrow_constants_require_all_reaching_stores_to_agree():
    for other in [255, 0]:
        source = document(1, f'''  bb.0:
    successors: %bb.1, %bb.2
    JEQ_ri $r2, 0, %bb.2
  bb.1:
    successors: %bb.3
    STB_imm -1, %stack.0, 0
    JMP %bb.3
  bb.2:
    successors: %bb.3
    STB_imm {other}, %stack.0, 0
    JMP %bb.3
  bb.3:
    $w7 = LDB32 %stack.0, 0
    RET
''')
        result, changes = rematerialize_frame_constants(source, narrow_cells=True)
        if other == 255:
            assert '$w7 = MOV_ri_32 255' in result and changes
            assert '%stack.0' not in result
        else:
            assert (result, changes) == (source, [])


def test_narrow_constants_keep_unknown_reaching_store_and_wrapped_addition():
    source = document(1, '''  bb.0:
    $r1 = MOV_ri 255
    $r1 = ADD_ri $r1, 2
    STB32 $w1, %stack.0, 0
    $w7 = LDB32 %stack.0, 0
    STB32 $w2, %stack.0, 0
    $w8 = LDB32 %stack.0, 0
    RET
''')
    result, changes = rematerialize_frame_constants(source, narrow_cells=True)
    assert '$w7 = MOV_ri_32 1' in result and changes
    assert 'STB32 $w2, %stack.0, 0' in result
    assert '$w8 = LDB32 %stack.0, 0' in result


def test_uniform_low_byte_or_word_values_do_not_observe_spill_padding():
    for store, load, width in [('STB32', 'LDB32', 1), ('STW32', 'LDW32', 4)]:
        source = document(8, f'''  bb.0:
    $r1 = LD_imm64 4294967553
    {store} $w1, %stack.0, 0
    $w7 = {load} %stack.0, 0
    RET
''')
        result, changes = rematerialize_frame_constants(source, narrow_cells=True)
        value = 4294967553 & ((1 << (width * 8)) - 1)
        assert f'$w7 = MOV_ri_32 {value}' in result and changes
        assert '%stack.0' not in result


def test_padding_observed_by_a_shifted_or_wider_access_stays_intact():
    base = '''  bb.0:
    $r1 = MOV_ri 0
    STB32 $w1, %stack.0, 0
    $w7 = LDB32 %stack.0, 0
    RET
'''
    for extra in ['$r8 = LDD %stack.0, 0', '$w8 = LDB32 %stack.0, 1',
                  'STB_imm 1, %stack.0, 1', '$r3 = FI_ri %stack.0, 0']:
        source = document(8, base.replace('    RET', '    ' + extra + '\n    RET'))
        assert rematerialize_frame_constants(source, narrow_cells=True) == (source, [])


def test_narrow_reload_keeps_its_implicit_superregister_definition():
    source = document(8, '''  bb.0:
    $r1 = MOV_ri 257
    STB32 $w1, %stack.0, 0
    $w7 = LDB32 %stack.0, 0, implicit-def $r7, debug-location !4
    RET
''')
    result, changes = rematerialize_frame_constants(source, narrow_cells=True)
    assert changes and '%stack.0' not in result
    assert '$w7 = MOV_ri_32 1, implicit-def $r7, debug-location !4' in result


def test_unrelated_implicit_register_definition_is_not_discarded():
    source = document(8, '''  bb.0:
    $r1 = MOV_ri 1
    STB32 $w1, %stack.0, 0
    $w7 = LDB32 %stack.0, 0, implicit-def $r8
    RET
''')
    assert rematerialize_frame_constants(source, narrow_cells=True) == (source, [])
