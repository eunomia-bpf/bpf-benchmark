"""Compare counted byte-copy exits and ordered accesses with the prior lowering."""
from pathlib import Path
import subprocess
import tempfile
import unittest


class ByteCopyTests(unittest.TestCase):
    def test_bounded_native_request_alias(self):
        # Execute the emitted representation change for every proven request.
        # Catch a changed alias, lost byte or upper-word residue.
        import sys
        root = Path(__file__).resolve().parents[2]
        sys.path.insert(0, str(root / 'kprog'))
        from verifier_shaping import x86_bounded_request_cells
        fragment = '\n'.join(x86_bounded_request_cells('word', 'request', 4095))
        code = r"""
#include <stdint.h>
typedef uint8_t __u8; typedef uint32_t __u32;
#define X86_WIDTH_32 32
#define X86_SIM_L_WRITE_REG_WIDTH(r,v,w) ((r)=(__u32)(v))
int main(void) {
 for (unsigned input=1; input<=4095; ++input) {
  uint64_t request=0xffffffff00000000ULL|input;
  __u32 word=input;
""" + fragment + r"""
  if(word!=input || request!=input) return 1;
 }
 return 0;
}
"""
        with tempfile.TemporaryDirectory() as d:
            c = Path(d) / 'request.c'; c.write_text(code)
            subprocess.run(['cc', '-O2', str(c), '-o', str(c.with_suffix(''))],
                           stdin=subprocess.DEVNULL, capture_output=True, check=True)
            subprocess.run([str(c.with_suffix(''))], stdin=subprocess.DEVNULL, check=True)
        # The same representation covers every nonzero two-byte request.
        wide_fragment = '\n'.join(x86_bounded_request_cells('word', 'request', 65535))
        wide_code = code.replace(fragment, wide_fragment).replace('input<=4095', 'input<=65535')
        with tempfile.TemporaryDirectory() as d:
            c = Path(d) / 'wide_request.c'; c.write_text(wide_code)
            subprocess.run(['cc', '-O2', str(c), '-o', str(c.with_suffix(''))],
                           stdin=subprocess.DEVNULL, capture_output=True, check=True)
            subprocess.run([str(c.with_suffix(''))], stdin=subprocess.DEVNULL, check=True)
        self.assertEqual(x86_bounded_request_cells('w', 'r', None), [])
        self.assertEqual(x86_bounded_request_cells('w', 'r', 65536), [])

    def test_count_fault_and_overlap_semantics(self):
        root = Path(__file__).resolve().parents[2]
        header = root / 'kprog/formal/c/VerifierLoopShaping.h'
        candidate = header.read_text()

        def function(text, name):
            start = text.index('static __attribute__((always_inline)) inline __u64 x86_sim_bpf_copy_bytes(')
            end = text.index('/* Materialize unresolved', start)
            return text[start:end].replace('x86_sim_bpf_copy_bytes', name)

        code = r'''
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
typedef uint8_t __u8;
typedef uint32_t __u32;
typedef uint64_t __u64;
struct x86_sim_bpf_byte_span { __u8 byte[4095]; };
struct bpf_iter_num { int position, end; };
static unsigned iterator_news, iterator_destroys;
static int bpf_iter_num_new(struct bpf_iter_num *it, int start, int end) {
    ++iterator_news; it->position = start - 1; it->end = end; return 0;
}
static int *bpf_iter_num_next(struct bpf_iter_num *it) {
    return ++it->position < it->end ? &it->position : 0;
}
static void bpf_iter_num_destroy(struct bpf_iter_num *it) {
    (void)it; ++iterator_destroys;
}
static unsigned reads, fault;
static unsigned offsets[4095];
static unsigned char values[4095];
static unsigned char *base;
static int bpf_probe_read_kernel(void *out, unsigned size, const void *in) {
    (void)size;
    unsigned n = reads++;
    offsets[n] = (const unsigned char *)in - base;
    values[n] = n == fault ? 0 : *(const unsigned char *)in;
    *(unsigned char *)out = values[n];
    return n == fault ? -1 : 0;
}
'''
        code += r'''
static __u64 reference(struct x86_sim_bpf_byte_span *dest, __u64 source, __u64 bound) {
    __u32 completed = 0, limit = (__u32)bound & 4095U;
    __u8 value = 0;
    while (completed < limit) {
        bpf_probe_read_kernel(&value, 1, (const void *)(uintptr_t)(source + completed));
        dest->byte[completed++] = value;
        if (!value) break;
    }
    return ((__u64)completed << 8) | value;
}
'''
        code += function(candidate, 'candidate')
        code += r'''
int main(void) {
    static unsigned char oldmem[12288], newmem[12288];
    static unsigned old_offsets[4095];
    static unsigned char old_values[4095];
    unsigned limits[] = {0, 1, 2, 7, 63, 4094, 4095};
    unsigned zeros[] = {0, 1, 6, 62, 4093, 4094, 5000};
    unsigned faults[] = {0, 1, 31, 4094, 5000};
    unsigned sources[] = {0, 4095, 4097};
    unsigned cases = 0;
    for (unsigned a = 0; a < 7; ++a)
    for (unsigned b = 0; b < 7; ++b)
    for (unsigned c = 0; c < 5; ++c)
    for (unsigned d = 0; d < 3; ++d) {
        for (unsigned i = 0; i < sizeof(oldmem); ++i)
            oldmem[i] = 1U + i % 255U;
        oldmem[sources[d] + zeros[b]] = 0;
        memcpy(newmem, oldmem, sizeof(oldmem));
        reads = 0; fault = faults[c]; base = oldmem;
        __u64 expected = reference((void *)(oldmem + 4096),
            (__u64)(uintptr_t)(oldmem + sources[d]), limits[a]);
        unsigned old_reads = reads;
        memcpy(old_offsets, offsets, reads * sizeof(*offsets));
        memcpy(old_values, values, reads);
        reads = 0; base = newmem;
        iterator_news = iterator_destroys = 0;
        __u64 actual = candidate((void *)(newmem + 4096),
            (__u64)(uintptr_t)(newmem + sources[d]), limits[a]);
        if (iterator_news != 1 || iterator_destroys != 1 ||
            actual != expected || reads != old_reads ||
            memcmp(oldmem, newmem, sizeof(oldmem)) ||
            memcmp(offsets, old_offsets, reads * sizeof(*offsets)) ||
            memcmp(values, old_values, reads)) {
            fprintf(stderr, "copy mismatch limit=%u zero=%u fault=%u source=%u\n",
                limits[a], zeros[b], faults[c], sources[d]);
            return 1;
        }
        ++cases;
    }
    printf("%u ordered byte-copy comparisons passed\n", cases);
    return 0;
}
'''
        with tempfile.TemporaryDirectory(prefix='xlsframe106-') as scratch:
            source = Path(scratch) / 'copy.c'
            binary = Path(scratch) / 'copy'
            source.write_text(code)
            subprocess.run(['cc', '-O2', '-Wall', '-Wextra', '-Werror',
                            str(source), '-o', str(binary)],
                           stdin=subprocess.DEVNULL, check=True)
            subprocess.run([str(binary)], stdin=subprocess.DEVNULL, check=True)


if __name__ == '__main__':
    unittest.main()
