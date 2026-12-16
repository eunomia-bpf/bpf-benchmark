import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'kprog'))

from verifier_shaping import remove_dead_pure_definitions


class DeadPureDefinitionsTest(unittest.TestCase):
    def test_drops_dead_pointer_add_chain_left_by_rematerialization(self):
        mir = """---
name: trusted_prog
body:             |
  bb.0.entry:
    successors: %bb.1(0x80000000)
    liveins: $r5, $r0
    $r1 = MOV_rr $r5
    $r1 = ADD_ri killed $r1(tied-def 0), 8
    $r2 = MOV_rr $r5
    $r1 = LD_imm64 @kprog_stack + 184
    $r2 = ADD_rr killed $r2(tied-def 0), $r1
    $r3 = MOV_rr $r2
    $r3 = ADD_ri killed $r3(tied-def 0), 299
    $r2 = ADD_ri killed $r2(tied-def 0), 296
    $r2 = LDD %stack.1, 0 :: (load (s64) from %stack.1)
    STD killed $r2, %stack.2, 0 :: (store (s64) into %stack.2)
    JMP %bb.1

  bb.1.exit:
    liveins: $r0
    RET implicit $r0
"""
        cleaned, removed = remove_dead_pure_definitions(mir)
        self.assertEqual(len(removed), 8)
        self.assertNotIn('ADD_rr', cleaned)
        self.assertNotIn('LD_imm64', cleaned)
        self.assertIn('$r2 = LDD %stack.1, 0', cleaned)
        self.assertIn('STD killed $r2, %stack.2, 0', cleaned)

    def test_preserves_live_out_and_inlineasm_and_loads(self):
        mir = """---
name: trusted_prog
body:             |
  bb.0.entry:
    successors: %bb.1(0x80000000)
    liveins: $r5
    $r1 = MOV_rr $r5
    $r1 = ADD_ri killed $r1(tied-def 0), 16
    $r4 = LDD %stack.1, 0 :: (load (s64) from %stack.1)
    INLINEASM &"$0 &= 7", 1, 65546, def $r2, 2147483657, $r2(tied-def 3)
    $r3 = ADD_ri $r5, 4
    JMP %bb.1

  bb.1.exit:
    liveins: $r1
    $r0 = MOV_rr $r1
    RET implicit $r0
"""
        cleaned, removed = remove_dead_pure_definitions(mir)
        self.assertEqual(len(removed), 1)
        self.assertEqual(removed[0]['instruction'], '$r3 = ADD_ri $r5, 4')
        self.assertIn('$r1 = ADD_ri killed $r1(tied-def 0), 16', cleaned)
        self.assertIn('$r4 = LDD %stack.1, 0', cleaned)
        self.assertIn('INLINEASM', cleaned)


if __name__ == '__main__':
    unittest.main()
