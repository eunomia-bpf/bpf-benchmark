"""Catch embedded tail loads jumping over their constant-offset stores."""
import importlib.util, sys
from pathlib import Path
root = Path(__file__).resolve().parents[4]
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
# All 33 exact base positions and 8 native tail masks are represented.
assert text.count("switch ((__u32)ARM64_SIM_L_READ_REG(ARM64_X8) & 7U)") == 33
assert text.count("goto arm64_l_200;") == 264
# Successful and recovered reads use the very next specialized store.
assert all("goto arm64_l_" + hex(pc)[2:] + ";" not in text
           for pc in (0x118, 0x12c, 0x140))
lines = text.splitlines()
loads = 0
for n, line in enumerate(lines):
 if "ARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_LOAD," in line:
  store = lines[n+2]
  assert "ARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_STORE," in store
  assert line.rsplit(", ", 1)[1] == store.rsplit(", ", 1)[1]
  loads += 1
assert loads == 396, loads
print("tail continuations: 264 cases, 396 adjacent load/store pairs")
