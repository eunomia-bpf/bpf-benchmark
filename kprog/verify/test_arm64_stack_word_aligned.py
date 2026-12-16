from pathlib import Path
"""Regression test: ARM64_SIM_L_STACK_WORD_ALIGNED keeps &= 7 inside TAG_STACK."""
import pathlib
import re
import shutil
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
HEADER = ROOT / "kprog" / "arm64" / "arm64_sim_local_bpf.h"
PACKET_BOUNDS = ROOT / "runner" / "build-llvmbpf" / "native_loader" / "packet-bounds"


class TestArm64StackWordAligned(unittest.TestCase):
    def test_dynamic_stack_word_aligned_not_hoisted_past_tag_guard(self):
        self.assertTrue(HEADER.exists(), f"missing {HEADER}")
        self.assertTrue(PACKET_BOUNDS.exists(), f"missing {PACKET_BOUNDS}")
        text = HEADER.read_text()
        self.assertIn("ARM64_SIM_L_STACK_WORD_ALIGNED", text)
        self.assertIn('asm volatile("%0 &= 7" : "+r"(__a64_wa))', text)

        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory(prefix="arm64_wa_") as td:
            d = pathlib.Path(td)
            src = d / "repro.c"
            src.write_text(f"""
typedef unsigned long long __u64;
typedef long long __s64;
typedef unsigned int __u32;
typedef unsigned char __u8;
#define KPROG_ARM64_STACK_WORD_ALIGNED(INDEX) ((((__u64)(INDEX)) & 7ULL) == 0ULL)
#define ARM64_SIM_L_STACK_WORD_ALIGNED(INDEX) \\
    (__builtin_constant_p(INDEX) \\
         ? KPROG_ARM64_STACK_WORD_ALIGNED(INDEX) \\
         : ({{ __u64 __a64_wa = (__u64)(INDEX); asm volatile("%0 &= 7" : "+r"(__a64_wa)); __a64_wa == 0ULL; }}))
extern int bpf_iter_num_new(void *it, int start, int end);
extern int *bpf_iter_num_next(void *it);
extern void bpf_iter_num_destroy(void *it);
volatile __u64 sink;
void test_fn(void *ptr, __u8 tag) {{
    char it[16];
    bpf_iter_num_new(it, 0, 512);
    for (;;) {{
        int *p = bpf_iter_num_next(it);
        if (!p) break;
        __u32 idx = (__u32)*p;
        if (idx >= 512) break;
        __u64 off = (__u64)idx * 8ULL;
        if (tag == 4) {{
            __s64 base = (__s64)(long)ptr;
            __u64 at = (__u64)(base + (__s64)off + 0x120LL);
            asm volatile("" : "+r"(at));
            if (ARM64_SIM_L_STACK_WORD_ALIGNED(at)) sink = at >> 3;
            else sink = at;
        }} else if (tag == 6) {{
            sink = *(__u64 *)((char *)ptr + off);
        }}
    }}
    bpf_iter_num_destroy(it);
}}
""")
            unopt = d / "r.unopt.bc"
            front = d / "r.front.bc"
            bounds = d / "r.bounds.bc"
            asm_out = d / "r.s"
            subprocess.run(
                [(shutil.which("clang") or "/usr/lib/llvm-18/bin/clang"), "-target", "bpf", "-mcpu=v4", "-O2", "-Xclang",
                 "-disable-llvm-passes", "-emit-llvm", "-c", str(src), "-o", str(unopt)],
                check=True,
            )
            subprocess.run(
                [(shutil.which("opt-18") or "/usr/lib/llvm-18/bin/opt-18"), "-passes=function(simplifycfg),default<O2>", str(unopt), "-o", str(front)],
                check=True,
            )
            subprocess.run(
                [str(PACKET_BOUNDS), str(front), "-o", str(bounds), "--stack-arena", "union.anon"],
                check=True, stderr=subprocess.DEVNULL,
            )
            subprocess.run(
                [(shutil.which("clang") or "/usr/lib/llvm-18/bin/clang"), "-target", "bpf", "-mcpu=v4", "-O2", "-S", str(bounds), "-o", str(asm_out)],
                check=True,
            )
            asm_text = asm_out.read_text()
            lines = asm_text.splitlines()
            and7_idx = [i for i, l in enumerate(lines) if "&= 7" in l]
            self.assertEqual(len(and7_idx), 1, f"expected 1 `&= 7`, got {and7_idx}")
            tag4_idx = [i for i, l in enumerate(lines) if re.search(r"if\s+[rw]\d+\s+[!=]=\s+4\b", l)]
            self.assertTrue(tag4_idx, "missing tag == 4 guard")
            self.assertGreater(and7_idx[0], tag4_idx[0], "&= 7 was hoisted above tag == 4 guard")


if __name__ == "__main__":
    unittest.main()


class TestArm64StackBaseBarrier(unittest.TestCase):
    def test_nonsp_stack_base_barrier_blocks_hoist_past_tag_guard(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / 'probe.c'
            obj = Path(td) / 'probe.o'
            src.write_text(r'''
typedef unsigned long long __u64;
typedef long long __s64;
typedef unsigned int __u32;
typedef unsigned char __u8;
#define ARM64_SIM_STACK_BIAS 288
#define ARM64_SIM_L_STACK_BASE_BARRIER(V) asm volatile("%0 = %0" : "+r"(V))
extern __u8 stack_buf[512];
__u8 test_fn(__u64 p, __u32 tag, __u32 n) {
    __u8 acc = 0;
    for (__u32 i = 0; i < n; i++) {
        if (tag == 4) {
            __s64 base = (__s64)p;
            ARM64_SIM_L_STACK_BASE_BARRIER(base);
            __u64 idx = (__u64)(base + (__s64)i + ARM64_SIM_STACK_BIAS);
            if (idx < 512) acc ^= stack_buf[idx];
        } else {
            acc ^= (__u8)(p + i);
        }
    }
    return acc;
}
''')
            clang = shutil.which("clang") or "/usr/lib/llvm-18/bin/clang"
            objdump = shutil.which("llvm-objdump-18") or "/usr/lib/llvm-18/bin/llvm-objdump"
            subprocess.run([clang, '-target', 'bpf', '-mcpu=v4', '-O2', '-c', str(src), '-o', str(obj)], check=True)
            dis = subprocess.check_output([objdump, '-d', str(obj)], text=True)
            import re
            idx_cmp = dis.find('0x4 goto')
            m_bar = re.search(r'(r\d+) = \1\b', dis)
            self.assertGreater(idx_cmp, 0)
            self.assertIsNotNone(m_bar, dis)
            self.assertGreater(m_bar.start(), idx_cmp, dis)
            # Ensure stack_buf pointer add (+= rN) only appears after the barrier
            m_ptr_add = re.search(r'r\d+ \+= r\d+', dis[m_bar.start():])
            self.assertIsNotNone(m_ptr_add, dis)
            # And no global 64-bit load (ll) of stack_buf appears before the tag==4 branch
            self.assertNotIn(' ll\n', dis[:idx_cmp], dis)
