"""Catch changed ADDS numeric results or NZCV for map-value operands."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def test_map_value_adds_keeps_result_and_nzcv(tmp_path):
    import ctypes
    import subprocess
    # Catch flag-changing truncation or loss of carry when pointer bits are
    # represented as numeric input. Exercise the production ADDS handler.
    source = r'''
#include <stdint.h>
#include <stdlib.h>
typedef uint8_t __u8; typedef uint32_t __u32; typedef uint64_t __u64;
#include "arm64/arm64_sim.h"
#include "formal/generated/arm64_flags.h"
#include "formal/generated/arm64_alu_result.h"
#include "formal/generated/arm64_flag_handler.h"
#include "formal/generated/arm64_flag_operand.h"
#include "arm64/arm64_sim_direct.h"
#define ARM64_SIM_TAG_MAP_VALUE 1
#define ARM64_SIM_L_REG_TAG(REG) tag
#define ARM64_SIM_L_XDP_NUMERIC(VALUE) (numeric_calls++, (VALUE))
#define ARM64_SIM_L_EFFECTIVE_WIDTH(WIDTH) (WIDTH)
#define ARM64_SIM_L_READ_REG(REG) registers[REG]
#define ARM64_SIM_L_MOD(AUX) 0
#define ARM64_SIM_L_SHIFT(AUX) 0
#define ARM64_SIM_L_MOD_VALUE(REG,MOD,SHIFT,WIDTH) registers[REG]
#define ARM64_SIM_L_VALUE(TYPE,NAME,FN,...) TYPE NAME=FN(__VA_ARGS__)
#define ARM64_SIM_L_UNSUPPORTED_OPCODE() abort()
#define ARM64_SIM_L_WRITE_REG_WIDTH(REG,VALUE,WIDTH) (registers[REG]=KPROG_ARM64_APPLY_WIDTH(VALUE,WIDTH))
void adds(uint64_t lhs, uint64_t rhs, unsigned width, unsigned tag, uint64_t *out) {
 uint64_t registers[32] = {lhs, rhs};
 int __a64_n=0, __a64_z=0, __a64_c=0, __a64_v=0, numeric_calls=0;
 ARM64_SIM_DIRECT_BODY_12(ARM64_OP_ADDS_REG, 2, 0, 1, 0, width, 0, 0);
 out[0]=registers[2];
 out[1]=(__a64_n<<3)|(__a64_z<<2)|(__a64_c<<1)|__a64_v;
 out[2]=numeric_calls;
}
'''
    c, so = tmp_path / 'adds.c', tmp_path / 'adds.so'
    c.write_text(source)
    subprocess.run(['cc', '-shared', '-fPIC', '-O2', '-I', str(ROOT), str(c), '-o', str(so)], check=True, capture_output=True)
    fn = ctypes.CDLL(str(so)).adds
    fn.argtypes = [ctypes.c_uint64, ctypes.c_uint64, ctypes.c_uint, ctypes.c_uint, ctypes.POINTER(ctypes.c_uint64)]
    for width, width_enum in [(32, 4), (64, 8)]:
        # The simulator uses byte widths in its operation encoding.
        mask, sign = (1 << width) - 1, 1 << (width - 1)
        for a, b in [(0, 0), (mask, 1), (sign - 1, 1), (sign, sign), (mask - 127, 0xffffff80)]:
            for tag in (0, 1):
                out = (ctypes.c_uint64 * 3)()
                fn(a, b, width_enum, tag, out)
                result = (a + b) & mask
                flags = ((bool(result & sign) << 3) | ((result == 0) << 2) |
                         ((a + b > mask) << 1) | bool((~(a ^ b) & (a ^ result)) & sign))
                assert list(out) == [result, flags, tag]
