"""Catch a joined unsigned W edge using signed bounds or changing upper X bits."""
import ctypes
from pathlib import Path
import random
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'arm64/micro-prog')]
import generate_micro_sim_proofs as gen
from verifier_shaping import Arm64RangeProvenance


def emit(condition, immediate, incoming=(0,)):
    insns = [gen.NativeInsn(0, 'cmp', ('w8', f'#{immediate}'), ''),
             gen.NativeInsn(4, condition, ('0xc',), ''),
             gen.NativeInsn(8, 'ret', (), ''),
             gen.NativeInsn(12, 'ret', (), '')]
    ranges = Arm64RangeProvenance(gen, insns, set(incoming), {}, {},
                                 {0, 4, 8, 12}, {0: 4, 4: 8, 8: 12}, {}, {},
                                 packet=False, bindings=[], source_states={})
    lines, fused = [], set()
    assert ranges.append_compare_range(lines, 0, fused)
    return lines, fused


@pytest.fixture(scope='module')
def branches(tmp_path_factory):
    directory = tmp_path_factory.mktemp('joined-comparison')
    source = '''#include <stdint.h>
#include <stdlib.h>
typedef uint8_t __u8; typedef uint32_t __u32; typedef uint64_t __u64;
typedef int32_t __s32;
#include "arm64/arm64_sim.h"
#include "formal/generated/arm64_flags.h"
#include "formal/generated/arm64_flag_handler.h"
#include "formal/generated/arm64_flag_operand.h"
#define ARM64_SIM_L_READ_REG(REG) registers[(REG)]
#define ARM64_SIM_L_UNSUPPORTED_OPCODE() abort()
'''
    cases = []
    for n, condition in enumerate(('b.hi', 'b.ls', 'b.lo', 'b.cc', 'b.hs', 'b.cs')):
        for k, limit in enumerate((0, 127, 0x7fffffff, 0xffffffff)):
            lines, fused = emit(condition, limit)
            assert fused == {4}
            name = f'edge_{n}_{k}'
            source += f'''void {name}(uint64_t input, uint64_t *output) {{
 uint64_t registers[32]={{0}}; registers[8]=input;
 int __a64_n=0,__a64_z=0,__a64_c=0,__a64_v=0; int taken=0;
{chr(10).join(lines)}
 goto done;
arm64_l_c: taken=1;
done:
 output[0]=taken; output[1]=registers[8];
 output[2]=(__a64_n<<3)|(__a64_z<<2)|(__a64_c<<1)|__a64_v;
}}
'''
            cases.append((name, condition, limit))
    cfile, library = directory / 'compare.c', directory / 'compare.so'
    cfile.write_text(source)
    subprocess.run(['cc', '-O2', '-shared', '-fPIC', '-I', str(ROOT),
                    str(cfile), '-o', str(library)], check=True, capture_output=True)
    loaded = ctypes.CDLL(str(library))
    functions = []
    for name, condition, limit in cases:
        function = getattr(loaded, name)
        function.argtypes = [ctypes.c_uint64, ctypes.POINTER(ctypes.c_uint64)]
        function.restype = None
        functions.append((function, condition, limit))
    return functions


def test_joined_unsigned_edges_preserve_decision_register_and_nzcv(branches):
    rng = random.Random(131)
    words = [0, 1, 126, 127, 128, 0x7fffffff, 0x80000000, 0xffffffff]
    words += [rng.getrandbits(32) for _ in range(100)]
    for function, condition, limit in branches:
        for word in words:
            result = (word - limit) & 0xffffffff
            flags = ((result >> 31) << 3) | ((word == limit) << 2)
            flags |= (word >= limit) << 1
            flags |= bool((word ^ limit) & (word ^ result) & 0x80000000)
            decision = {'b.hi': word > limit, 'b.ls': word <= limit,
                        'b.lo': word < limit, 'b.cc': word < limit,
                        'b.hs': word >= limit, 'b.cs': word >= limit}[condition]
            for upper in (0, 0xffffffff00000000):
                output = (ctypes.c_uint64 * 3)()
                function(upper | word, output)
                assert list(output) == [decision, upper | word, flags]


def test_branch_with_an_independent_entry_keeps_its_own_flags():
    lines, fused = emit('b.hi', 127, incoming=(0, 4))
    assert not fused
    assert all('goto arm64_l_c' not in line for line in lines)
