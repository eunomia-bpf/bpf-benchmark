import sys
import unittest
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "kprog"))
sys.path.insert(0, str(ROOT / "kprog/arm64/micro-prog"))

import generate_micro_sim_proofs as gen
from verifier_shaping import arm64_dead_state_at_joins


class Arm64DeadJoinCanonicalizeTest(unittest.TestCase):
    def test_clears_provably_dead_caller_saved_and_keeps_live_regs_at_loop_latch(self):
        disasm = """
0000000000000138 <test_join>:
     138: 5280009c     	mov	w28, #0x4
     13c: 2a1f03f3     	mov	w19, wzr
     150: 11000668     	add	w8, w19, #0x1
     154: 7100051f     	cmp	w8, #0x1
     158: 54000080     	b.eq	168 <test_join+0x30>
     15c: 52800029     	mov	w9, #0x1
     160: 52800020     	mov	w0, #0x1
     164: 14000004     	b	174 <test_join+0x3c>
     168: 52800049     	mov	w9, #0x2
     16c: 52800040     	mov	w0, #0x2
     170: 14000001     	b	174 <test_join+0x3c>
     174: 9100139c     	add	x28, x28, #0x4
     178: f100639f     	cmp	x28, #0x18
     17c: 54fffea1     	b.ne	150 <test_join+0x18>
     180: aa1303e0     	mov	x0, x19
     184: d65f03c0     	ret
"""
        insns = gen.parse_flat_instructions(disasm)
        dead = arm64_dead_state_at_joins(insns, isa=gen, returns_by_addr={0x184: set()}, linked_exit=False)
        # 0x150 is a loop header (preds: 0x13c and backedge 0x17c)
        self.assertIn(0x150, dead)
        dead_regs_150, clear_flags_150 = dead[0x150]
        # x0 and x9 are written in the loop and dead at 0x150; x19 and x28 are live; x8 is written at 0x150 itself
        self.assertIn(0, dead_regs_150)
        self.assertIn(9, dead_regs_150)
        self.assertNotIn(19, dead_regs_150)
        self.assertNotIn(28, dead_regs_150)
        self.assertNotIn(8, dead_regs_150)
        self.assertTrue(clear_flags_150)

        rendered = gen.render_program("dead_join", "test_join", OrderedDict(test_join=insns), "xdp")
        hdr = rendered[rendered.index("arm64_l_150:"):rendered.index("arm64_l_154:")]
        self.assertIn("ARM64_SIM_L_CLEAR_DEAD_REG(ARM64_X0);", hdr)
        self.assertIn("ARM64_SIM_L_CLEAR_DEAD_REG(ARM64_X9);", hdr)
        self.assertIn("ARM64_SIM_L_CLEAR_DEAD_FLAGS();", hdr)
        self.assertNotIn("ARM64_SIM_L_CLEAR_DEAD_REG(ARM64_X19);", hdr)
        self.assertNotIn("ARM64_SIM_L_CLEAR_DEAD_REG(ARM64_X28);", hdr)

    def test_preserves_live_flags_across_join(self):
        disasm = """
0000000000000000 <live_flags>:
       0: 71000400     	cmp	w0, #0x1
       4: 54000060     	b.eq	10 <live_flags+0x10>
       8: 71000800     	cmp	w0, #0x2
       c: 14000002     	b	14 <live_flags+0x14>
      10: 71000c00     	cmp	w0, #0x3
      14: 1a9f17e0     	cset	w0, eq
      18: d65f03c0     	ret
"""
        insns = gen.parse_flat_instructions(disasm)
        dead = arm64_dead_state_at_joins(insns, isa=gen, returns_by_addr={0x18: set()}, linked_exit=False)
        if 0x14 in dead:
            self.assertFalse(dead[0x14][1])


if __name__ == "__main__":
    unittest.main()
