"""Catch signed W-register selects being narrowed to an unsigned interval."""
import ctypes
import importlib.util
from pathlib import Path
import random
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'arm64/micro-prog')]
spec = importlib.util.spec_from_file_location(
    'signed_select_isa', ROOT / 'arm64/micro-prog/generate_micro_sim_proofs.py')
G = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = G
spec.loader.exec_module(G)
from verifier_shaping import Arm64RangeProvenance


def range_for(instructions, incoming=()):
    addresses = {i.addr for i in instructions}
    next_pc = {a.addr: b.addr for a, b in zip(instructions, instructions[1:])}
    return Arm64RangeProvenance(
        G, instructions, set(incoming), {}, {}, addresses, next_pc, {}, {},
        packet=False, bindings=[], source_states={})


@pytest.fixture(scope='module')
def select(tmp_path_factory):
    directory = tmp_path_factory.mktemp('signed-select')
    # Use the production encoder and direct instruction handlers together.
    # A W destination must discard upper bits without changing signed LT.
    instructions = [G.NativeInsn(0, 'cmp', ('w19', '#0x7f'), ''),
                    G.NativeInsn(4, 'csel', ('w28', 'w19', 'w8', 'lt'), '')]
    lines = []
    for instruction in instructions:
        e = G.encode(instruction, {}, {})
        lines.append(f'ARM64_SIM_RUN_KNOWN_OP3({e.op}, {e.dst}, {e.src}, '
                     f'{e.src2}, {e.src3}, {e.width}, {e.aux}, {e.imm});')
    shaped = []
    assert range_for(instructions).append_compare_range(shaped, 1, set())
    source = '''#include <stdint.h>
#include <stdlib.h>
typedef uint8_t __u8; typedef uint32_t __u32; typedef uint64_t __u64;
typedef int32_t __s32;
#include "arm64/arm64_sim.h"
#include "formal/generated/arm64_cond.h"
#include "formal/generated/arm64_flags.h"
#include "formal/generated/arm64_flag_handler.h"
#include "formal/generated/arm64_flag_operand.h"
#include "formal/generated/arm64_csel.h"
#include "formal/generated/arm64_csel_ptr.h"
#include "arm64/arm64_sim_direct.h"
#define ARM64_SIM_L_EFFECTIVE_WIDTH(WIDTH) (WIDTH)
#define ARM64_SIM_L_TRUNC32(VALUE) ((__u32)(VALUE))
#define ARM64_SIM_L_READ_REG(REG) registers[(REG)]
#define ARM64_SIM_L_MOD(AUX) 0
#define ARM64_SIM_L_SHIFT(AUX) 0
#define ARM64_SIM_L_MOD_VALUE(REG,MOD,SHIFT,WIDTH) 0ULL
#define ARM64_SIM_L_VALUE(TYPE,NAME,FN,...) TYPE NAME=FN(__VA_ARGS__)
#define ARM64_SIM_L_UNSUPPORTED_OPCODE() abort()
#define ARM64_SIM_L_EVAL_COND(COND) KPROG_ARM64_EVAL_COND(COND, __a64_n, __a64_z, __a64_c, __a64_v, abort())
#define ARM64_SIM_L_CSEL_VALUE(OP,SRC,SRC2,TAKEN) KPROG_ARM64_CSEL_VALUE(OP, registers[SRC], registers[SRC2], TAKEN, abort())
#define ARM64_SIM_L_WRITE_REG_WIDTH(REG,VALUE,WIDTH) (registers[REG]=KPROG_ARM64_APPLY_WIDTH(VALUE,WIDTH))
#define ARM64_SIM_L_READ_REG_PTR(REG) registers[REG]
#define ARM64_SIM_L_REG_TAG(REG) 0
#define ARM64_SIM_L_WRITE_REG_PTR_TAG(REG,VALUE,TAG) (registers[REG]=(VALUE))
'''
    function = '''void NAME(uint64_t input, uint64_t *output) {
 uint64_t registers[32]={0};
 int __a64_n=0, __a64_z=0, __a64_c=0, __a64_v=0;
 registers[19]=input; registers[8]=127;
BODY
 output[0]=registers[28];
 output[1]=(__a64_n<<3)|(__a64_z<<2)|(__a64_c<<1)|__a64_v;
 output[2]=registers[19]; output[3]=registers[8];
}
'''
    source += function.replace('NAME', 'select_word').replace('BODY', '\n'.join(lines))
    source += function.replace('NAME', 'shaped_word').replace(
        'BODY', lines[0] + '\n' + '\n'.join(shaped))
    cfile, library = directory / 'select.c', directory / 'select.so'
    cfile.write_text(source)
    subprocess.run(['cc', '-std=gnu11', '-O2', '-shared', '-fPIC',
                    '-I', str(ROOT), str(cfile), '-o', str(library)],
                   check=True, capture_output=True)
    module = ctypes.CDLL(str(library))
    functions = [module.select_word, module.shaped_word]
    for function in functions:
        function.argtypes = [ctypes.c_uint64, ctypes.POINTER(ctypes.c_uint64)]
        function.restype = None
    return functions


def test_signed_select_retains_values_flags_and_zero_extension(select):
    rng = random.Random(40)
    words = [0, 1, 126, 127, 128, 0x7fffffff, 0x80000000,
             0x8000007e, 0x8000007f, 0xffffff80, 0xffffffff]
    words += [rng.getrandbits(32) for _ in range(1024)]
    for word in words:
        signed = word if word < 0x80000000 else word - (1 << 32)
        result = (word - 127) & 0xffffffff
        flags = ((result >> 31) << 3) | ((word == 127) << 2)
        flags |= (word >= 127) << 1
        flags |= bool((word ^ 127) & (word ^ result) & 0x80000000)
        for upper in (0, 0xffffffff00000000):
            for function in select:
                output = (ctypes.c_uint64 * 4)()
                function(upper | word, output)
                assert list(output) == [word if signed < 127 else 127,
                                        flags, upper | word, 127]


def test_signed_select_does_not_establish_a_nonnegative_interval(select):
    # The comparison consumes the reloaded word. An earlier read's sign test
    # does not constrain this input without a separate memory-stability proof.
    for reloaded in (0x80000000, 0xffffff80, 0xffffffff):
        for function in select:
            output = (ctypes.c_uint64 * 4)()
            function(reloaded, output)
            assert output[0] == reloaded
            assert output[0] > 127


@pytest.mark.parametrize('intervening,incoming', [
    ([('mov', ('w19', '#3'))], ()),
    ([('adds', ('w8', 'w8', '#1'))], ()),
    ([('bl', ('helper',))], ()),
    ([], (4,)),
    ([('mov', ('w8', '#3'))], (4,)),
])
def test_select_recognition_stops_at_changed_operands_flags_or_entries(intervening, incoming):
    operations = [('cmp', ('w19', '#127'))] + intervening
    operations += [('csel', ('w28', 'w19', 'w8', 'lt'))]
    instructions = [G.NativeInsn(n * 4, op, args, '')
                    for n, (op, args) in enumerate(operations)]
    ranges = range_for(instructions, incoming)
    assert ranges.csel_signed_min(instructions, len(instructions) - 1, set(incoming)) is None
