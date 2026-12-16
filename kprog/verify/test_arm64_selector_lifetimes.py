"""Keep branch-selector spill identity while compacting ordinary byte values."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from verifier_shaping import narrow_byte_frame_lifetimes


def document(body, slots=1):
    return ('---\nname: selector_lifetime\nstack:\n' + ''.join(
        f"  - {{ id: {i}, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,\n"
        '      stack-id: default }\n' for i in range(slots)) +
        'body:             |\n' + body)


def test_selector_reload_keeps_its_complete_reaching_snapshot():
    for lane, store, load, suffix, full_width in [
            ('r', 'STD', 'LDD', '', True),
            ('w', 'STW32', 'LDW32', '_32', False)]:
        for guard in [f'JEQ_ri{suffix} ${lane}7, 0, %bb.1',
                      f'${lane}7 = AND_ri{suffix} ${lane}7, 255\n'
                      f'    JNE_ri{suffix} ${lane}7, 7, %bb.1']:
            source = document(f'''  bb.0:
    successors: %bb.1
    ${lane}1 = MOV_ri{suffix} 7
    {store} ${lane}1, %stack.0, 0
    ${lane}7 = {load} %stack.0, 0
    ''' + guard + '''
  bb.1:
    RET
''')
            assert narrow_byte_frame_lifetimes(
                source, full_width=full_width,
                preserve_discriminators=True) == (source, [])
            # Other callers retain the original byte compaction behavior.
            narrowed, changes = narrow_byte_frame_lifetimes(
                source, full_width=full_width)
            byte_load = 'LDB' if full_width else 'LDB32'
            assert changes and 'STB32 $w1' in narrowed
            assert f'${lane}7 = {byte_load} ' in narrowed


def test_ordinary_lifetime_in_the_same_cell_still_compacts():
    source = document('''  bb.0:
    successors: %bb.1
    $r1 = MOV_ri 2
    STD $r1, %stack.0, 0
    $r8 = LDD %stack.0, 0
    $r8 = ADD_rr $r8, $r3
    $r2 = MOV_ri 1
    STD $r2, %stack.0, 0
    $r7 = LDD %stack.0, 0
    JEQ_ri $r7, 0, %bb.1
  bb.1:
    $r0 = MOV_rr $r8
    RET
''')
    result, changes = narrow_byte_frame_lifetimes(
        source, full_width=True, preserve_discriminators=True)
    assert len(changes) == 1
    assert 'STB32 $w1' in result and '$r8 = LDB ' in result
    assert 'STD $r2, %stack.0, 0' in result
    assert '$r7 = LDD %stack.0, 0' in result


def test_selector_join_keeps_every_reaching_store_and_shared_ordinary_read():
    source = document('''  bb.0:
    successors: %bb.1, %bb.2
    JEQ_ri $r3, 0, %bb.2
  bb.1:
    successors: %bb.3
    $r1 = MOV_ri 0
    STD $r1, %stack.0, 0
    JMP %bb.3
  bb.2:
    successors: %bb.3
    $r2 = MOV_ri 1
    STD $r2, %stack.0, 0
    JMP %bb.3
  bb.3:
    successors: %bb.4
    $r8 = LDD %stack.0, 0
    $r7 = LDD %stack.0, 0
    JEQ_ri $r7, 0, %bb.4
  bb.4:
    $r0 = MOV_rr $r8
    RET
''')
    assert narrow_byte_frame_lifetimes(
        source, full_width=True, preserve_discriminators=True) == (source, [])


def test_caller_clobber_does_not_turn_an_unrelated_value_into_a_selector():
    source = document('''  bb.0:
    successors: %bb.1
    $r2 = MOV_ri 1
    STD $r2, %stack.0, 0
    $r1 = LDD %stack.0, 0
    JAL 1, csr_64
    JEQ_ri $r1, 0, %bb.1
  bb.1:
    RET
''')
    result, changes = narrow_byte_frame_lifetimes(
        source, full_width=True, preserve_discriminators=True)
    assert changes and 'STB32 $w2' in result and '$r1 = LDB ' in result
