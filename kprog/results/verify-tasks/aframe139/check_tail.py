"""Catch embedded tail loads jumping over their constant-offset stores."""
import importlib.util, sys
from pathlib import Path
root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root / "kprog/arm64/micro-prog"))
import generate_micro_sim_proofs as isa
from verifier_shaping import arm64_copy_tail_entries
start, end = 0x100, 0x200
ops = [
 ("tbnz", "w8, #2, 110"), ("tbnz", "w8, #1, 124"),
 ("tbz", "w8, #0, 200"), ("b", "138"),
 ("add", "x11, sp, #0x68"), ("ldr", "w10, [x2, w9, uxtw]"),
 ("str", "w10, [x11, w9, uxtw]"), ("orr", "w9, w9, #4"),
 ("tbz", "w8, #1, 108"), ("add", "x11, sp, #0x68"),
 ("ldrh", "w10, [x2, w9, uxtw]"), ("strh", "w10, [x11, w9, uxtw]"),
 ("add", "w9, w9, #2"), ("tbz", "w8, #0, 200"),
 ("add", "x10, sp, #0x68"), ("ldrb", "w8, [x2, w9, uxtw]"),
 ("strb", "w8, [x10, w9, uxtw]"), ("b", "200")]
insns = [isa.NativeInsn(0xfc, "nop", (), "nop")]
insns += [isa.NativeInsn(start + n*4, op, isa.split_operands(args), op+" "+args)
          for n, (op, args) in enumerate(ops)]
rewrites = arm64_copy_tail_entries(insns, isa=isa, incoming=set(), predecessors={})
assert len(rewrites) == 1
text = rewrites[1][2]

import subprocess, tempfile, hashlib, json
before = Path(sys.argv[2]).read_text()
assert text.count('case ') == 33
assert 'goto arm64_l_118;' not in text and 'goto arm64_l_12c;' not in text and 'goto arm64_l_140;' not in text
lines = text.splitlines()
loads = 0
for n, line in enumerate(lines):
    if 'ARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_LOAD,' in line:
        store = lines[n + 2]
        assert 'ARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_STORE,' in store
        assert line.rsplit(', ', 1)[1] == store.rsplit(', ', 1)[1]
        loads += 1
assert loads == 231
prefix = r"""
#include <stdio.h>
#include <stdlib.h>
typedef unsigned int __u32;
typedef unsigned long long __u64;
#define ARM64_SIM_L_ADDRESS_OPACITY(x) ((void)0)
#define ARM64_SIM_L_WRITE_REG_WIDTH(...) puts("write " #__VA_ARGS__)
#define ARM64_X9 9
#define ARM64_X8 8
#define ARM64_SIM_L_READ_REG(r) ((r) == 9 ? base : bits)
#define ARM64_SIM_RUN_KNOWN_OP3(...) puts(#__VA_ARGS__)
#define ARM64_SIM_A64_TBNZ(...) abort()
void run(unsigned base, unsigned bits) {
"""
suffix = r"""
arm64_l_200: return;
}
int main(void) {
 for (unsigned base = 0; base <= 128; base += 4)
  for (unsigned bits = 0; bits < 8; ++bits) {
   printf("case %u %u\n", base, bits); run(base, bits);
  }
}
"""
outputs = []
with tempfile.TemporaryDirectory() as tmp:
    for name, snippet in [('before', before), ('after', text)]:
        source = Path(tmp) / (name + '.c'); binary = Path(tmp) / name
        source.write_text(prefix + snippet + suffix)
        compiled = subprocess.run(['cc', '-O0', str(source), '-o', str(binary)], stdin=subprocess.DEVNULL, capture_output=True)
        assert compiled.returncode == 0, compiled.stderr.decode()[:1200]
        outputs.append(subprocess.check_output([str(binary)], stdin=subprocess.DEVNULL))
assert outputs[0] == outputs[1], 'native operation sequence changed'
print(json.dumps(dict(paths=264, adjacent_pairs=loads, operation_traces_equal=True,
    emitted_calls_before=before.count('ARM64_SIM_RUN_KNOWN_OP3('),
    emitted_calls_after=text.count('ARM64_SIM_RUN_KNOWN_OP3('),
    trace_sha256=hashlib.sha256(outputs[1]).hexdigest())))
