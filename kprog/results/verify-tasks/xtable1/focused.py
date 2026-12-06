#!/usr/bin/env python3
"""Exercise the six immutable tables and recovered-load fallback semantics."""
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'kprog'))
from verifier_shaping import readonly_load_declarations

raw = Path('/workspaces/kprog-raw/xtable1')
scratch = Path('/var/tmp/kprog-tmp/xtable1/focused')
scratch.mkdir(parents=True, exist_ok=True)
tables = json.loads(Path('/workspaces/repository/kprog/results/verify-tasks/xrest3/diagnosis.json').read_text())
prefix = r'''
#include <stdint.h>
#include <string.h>
#include <assert.h>
typedef uint8_t __u8;
typedef uint32_t __u32;
typedef uint64_t __u64;
#undef __always_inline
#define __always_inline inline __attribute__((always_inline))
#define KPROG_C_COPY_BYTES(D,S,N) memcpy(D,S,N)
#define KPROG_C_VALUE_BARRIER_VAR(V) asm volatile("" : "+r"(V))
#define KPROG_PTR_ADD64_BITS(B,O) ((const __u8 *)(B)+(O))
static unsigned calls;
static long bpf_probe_read_kernel(void *out, unsigned width, const void *source) {
    ++calls;
    memset(out, 0, width);
    if ((uintptr_t)source < 4096) return -14;
    memcpy(out, source, width);
    return 0;
}
static __u64 ordinary_load(const void *p, unsigned width) {
    __u64 value = 0; memcpy(&value, p, width); return value;
}
#define KPROG_X86_MEM_LOAD(P,W) ordinary_load(P,W)
'''
checks = []
for record in tables:
    data = b''.join(x.to_bytes(4, 'little') for x in record['table'])
    body = prefix + '\nstatic const __u8 table[] = {' + ','.join(map(str, data)) + '};\n'
    body += '\n'.join(readonly_load_declarations([('table', data)]))
    body += r'''
int main(void) {
    for (unsigned width = 1; width <= 8; width *= 2) {
        for (unsigned offset = 0; offset + width <= sizeof(table); ++offset) {
            __u64 expected = 0, value = 0; long error = 17;
            memcpy(&expected, table + offset, width);
            assert(table_recovered_value(offset, width, &error) == expected);
            assert(error == 0 && calls == 0);
            X86_SIM_L_RECOVERED_DATA_LOAD_INTO(value, error, table, offset, width);
            assert(value == expected && error == 0 && calls == 0);
            assert(table_value(offset, width) == expected);
        }
    }
    __u64 value = 0; long error = 17;
    X86_SIM_L_RECOVERED_DATA_LOAD_INTO(value, error, (void *)16, 0, 4);
    assert(value == 0 && error == -14 && calls == 1);
    error = 17;
    value = table_recovered_value((uintptr_t)16-(uintptr_t)table, 4, &error);
    assert(value == 0 && error == -14 && calls == 2);
    value = table_recovered_value(0, 3, &error);
    assert(value == ordinary_load(table, 3) && error == 0 && calls == 3);
    return 0;
}
'''
    c = scratch / (record['post'] + '.c')
    binary = c.with_suffix('')
    c.write_text(body)
    subprocess.run(['clang-18', '-O2', '-Wall', '-Werror', str(c), '-o', str(binary)],
                   stdin=subprocess.DEVNULL, check=True, capture_output=True)
    subprocess.run([str(binary)], stdin=subprocess.DEVNULL, check=True)
    checks.append(dict(post=record['post'], result='passed', exact_reads=sum(len(data)-width+1 for width in (1,2,4,8)),
                       cases='all represented offsets and widths; unknown base; fault; unrepresented width'))
(raw / 'focused.json').write_text(json.dumps(checks, indent=2) + '\n')
print('Six tables: exact bytes, recovered errors and ordinary fallback passed.')
