"""Catch private-stack coordinate insertion into a proven external ADD base."""
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'arm64/micro-prog')]
import generate_micro_sim_proofs as gen
from arm64_abi import collect_layout
from verifier_shaping import Arm64RangeProvenance


def lower_add(first, second, operands=('x0', 'x8', 'x21'), *, retain_states=True):
    operations = [first, second, ('add', operands), ('ret', ())]
    insns = [gen.NativeInsn(4 * n, op, args, op + ' ' + ', '.join(args))
             for n, (op, args) in enumerate(operations)]
    states = {}
    collect_layout(insns, {}, gen, source_states=states)
    addresses = {i.addr for i in insns}
    next_pc = {a.addr: b.addr for a, b in zip(insns, insns[1:])}
    ranges = Arm64RangeProvenance(
        gen, insns, set(), {}, {}, addresses, next_pc, {}, {},
        packet=False, bindings=[], source_states=states if retain_states else {})
    lines = []
    replaced = ranges.append_access_range(lines, 2, set())
    reference = []
    gen.calls.append_insn(reference, insns[2], addresses, 12, None, {}, {})
    return replaced, lines, reference


@pytest.mark.parametrize('operands,bases', [
    (('x0', 'x8', 'x21'), ('ARM64_X8', 'ARM64_X21')),
    (('x0', 'x21', 'x8'), ('ARM64_X21', 'ARM64_X8')),
])
def test_nonstack_add_retains_pointer_first_dispatch_and_scopes_raw_base(operands, bases):
    replaced, lines, _ = lower_add(
        ('mov', ('x8', '#0x100')), ('mov', ('x21', '#0x10')), operands)
    _, original, _ = lower_add(
        ('mov', ('x8', '#0x100')), ('mov', ('x21', '#0x10')), operands,
        retain_states=False)
    assert replaced
    assert [line for line in lines if not line.startswith('#')] == original
    assert [line for line in lines if line.startswith('#define')] == [
        f'#define ARM64_SIM_L_KNOWN_NONSTACK_REG(REG) ((REG) == {bases[0]} || (REG) == {bases[1]})',
        '#define ARM64_SIM_L_KNOWN_NONSTACK_REG(REG) ((REG) == ARM64_SIM_L_KNOWN_NONSTACK_BASE)',
    ]


@pytest.mark.parametrize('first,second,operands', [
    (('mov', ('x8', 'sp')), ('mov', ('x21', '#0x10')), ('x0', 'x8', 'x21')),
    (('mov', ('x8', '#0x10')), ('mov', ('x21', 'sp')), ('x0', 'x8', 'x21')),
    (('mov', ('x8', 'x30')), ('mov', ('x21', '#0x10')), ('x0', 'x8', 'x21')),
    (('mov', ('x8', '#0x10')), ('mov', ('x21', 'x30')), ('x0', 'x8', 'x21')),
    (('mov', ('x8', '#0x10')), ('mov', ('x21', '#0x20')), ('x0', 'x8', '#0x8')),
    (('mov', ('x8', '#0x10')), ('mov', ('x21', '#0x20')), ('w0', 'w8', 'w21')),
])
def test_stack_return_and_immediate_operands_keep_original_materialization(first, second, operands):
    replaced, lines, reference = lower_add(first, second, operands)
    _, original, _ = lower_add(first, second, operands, retain_states=False)
    assert lines == original
    assert all('KNOWN_NONSTACK_BASE' not in line for line in lines)
    if not replaced:
        assert lines == []


def test_add_without_must_facts_keeps_original_materialization():
    replaced, lines, _ = lower_add(
        ('mov', ('x8', '#0x100')), ('mov', ('x21', '#0x10')), retain_states=False)
    assert replaced
    assert all('KNOWN_NONSTACK_BASE' not in line for line in lines)


def test_compiled_read_scope_keeps_both_inputs_and_restores_default(tmp_path):
    """Catch scoping only the base, or leaking the proof to the next operation."""
    import ctypes
    import subprocess

    header = (ROOT / 'arm64/arm64_sim_local_bpf.h').read_text()
    start = header.index('#define ARM64_SIM_L_READ_REG_INTO(')
    finish = header.index('#define ARM64_SIM_L_READ_REG(REG)', start)
    operation = header[start:finish]
    _, lines, _ = lower_add(('mov', ('x8', '#0x100')), ('mov', ('x21', '#0x10')))
    scopes = [line for line in lines if line.startswith('#')]
    source = '''#include <stdint.h>
#define __u64 uint64_t
#define __u8 uint8_t
#define ARM64_X8 8
#define ARM64_X21 21
#define ARM64_SIM_L_KNOWN_NONSTACK_BASE (-1)
#define ARM64_SIM_L_KNOWN_NONSTACK_REG(REG) ((REG) == ARM64_SIM_L_KNOWN_NONSTACK_BASE)
#define ARM64_SIM_L_READ_REG_RAW_INTO(OUT,REG) ((OUT)=values[(REG)])
#define ARM64_SIM_L_REG_TAG_INTO(OUT,REG) ((OUT)=tags[(REG)])
#define ARM64_SIM_L_MATERIALIZE_INTO(OUT,VALUE,TAG) do { ++calls; (OUT)=(VALUE); } while (0)
'''+operation
    body = '''(uint64_t *out) {
 uint64_t values[32]={0}, first, second; uint8_t tags[32]={0}; int calls=0;
 values[8]=0x100; values[21]=0xffff000000000010ULL;
 ARM64_SIM_L_READ_REG_INTO(first, ARM64_X8);
 ARM64_SIM_L_READ_REG_INTO(second, ARM64_X21);
 out[0]=first; out[1]=second; out[2]=calls;
}
'''
    source += 'void normal'+body+'\n'+'\n'.join(scopes[:2])+'\nvoid scoped'+body+'\n'+'\n'.join(scopes[2:])+'\nvoid restored'+body
    cfile, library = tmp_path / 'reads.c', tmp_path / 'reads.so'
    cfile.write_text(source)
    subprocess.run(['cc', '-shared', '-fPIC', '-O2', str(cfile), '-o', str(library)], check=True, capture_output=True)
    lib = ctypes.CDLL(str(library))
    for name, materializations in [('normal', 2), ('scoped', 0), ('restored', 2)]:
        result = (ctypes.c_uint64 * 3)()
        getattr(lib, name)(result)
        assert list(result) == [0x100, 0xffff000000000010, materializations]
