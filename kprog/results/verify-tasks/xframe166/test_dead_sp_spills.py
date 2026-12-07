"""Private spill retirement preserves reads, byte coverage and address uses."""
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import verifier_shaping as shape

class DeadPopSpills(unittest.TestCase):
    def apply(self, body, source_line="X86_SIM_L_EXEC_POP_DEFER_STACK(X86_R12);"):
        head='''---
name: f
stack:
  - { id: 0, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8, }
  - { id: 1, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8, }
  !1 = !DIFile(filename: "sim.c", directory: "/tmp")
  !2 = distinct !DISubprogram(name: "f", file: !1)
  !3 = !DILocation(line: 1, column: 1, scope: !2)
body:             |
'''
        with tempfile.TemporaryDirectory() as d:
            source=Path(d)/'sim.c'
            source.write_text(source_line+'\n')
            return shape.retire_dead_pop_spills(head+body,source)

    def test_live_boolean_remains_distinct(self):
        text, rows=self.apply('''  bb.0:
    $r1 = MOV_ri 0, debug-location !3
    STD_imm 7, %stack.0, 0
    $r2 = LDD %stack.1, 0
    RET
''')
        self.assertEqual(rows[0]['dead_slots'],[0])
        self.assertIn('STD_imm 0, %stack.0, 0',text)
        self.assertNotIn('STD_imm 0, %stack.1, 0',text)

    def test_partial_write_retains_upper_bytes(self):
        _, rows=self.apply('''  bb.0:
    successors: %bb.1, %bb.2
    $r1 = MOV_ri 0, debug-location !3
    JEQ_ri $r2, 0, %bb.1
    JMP %bb.2
  bb.1:
    STW32 $w1, %stack.0, 0
    $r3 = LDD %stack.0, 0
    RET
  bb.2:
    STD_imm 1, %stack.0, 0
    RET
''')
        self.assertNotIn(0,rows[0]['dead_slots'])

    def test_addressed_storage_keeps_its_value(self):
        _, rows=self.apply('''  bb.0:
    $r1 = MOV_ri 0, debug-location !3
    $r2 = FI_ri %stack.0, 0
    STD_imm 3, %stack.1, 0
    RET
''')
        self.assertEqual(rows[0]['dead_slots'],[1])

    def test_each_successor_overwrites_before_read(self):
        _, rows=self.apply('''  bb.0:
    successors: %bb.1, %bb.2
    $r1 = MOV_ri 0, debug-location !3
    JEQ_ri $r2, 0, %bb.1
    JMP %bb.2
  bb.1:
    STD_imm 1, %stack.0, 0
    $r3 = LDD %stack.0, 0
    RET
  bb.2:
    STW32 $w1, %stack.0, 0
    STW32 $w1, %stack.0, 4
    $r3 = LDD %stack.0, 0
    RET
''')
        self.assertIn(0,rows[0]['dead_slots'])

class DeadSpBranch(DeadPopSpills):
    def test_sp_load_precedes_retirement(self):
        text, rows = self.apply("""  bb.0:
    successors: %bb.1, %bb.2
    $r8 = LDD %stack.0, 0, debug-location !3
    JNE_ri $r8, -184, %bb.2, debug-location !3
    JMP %bb.1
  bb.1:
    STD_imm 1, %stack.0, 0
    $r3 = LDD %stack.1, 0
    RET
  bb.2:
    STD_imm 2, %stack.0, 0
    $r3 = LDD %stack.1, 0
    RET
""", 'if (X86_SIM_L_STACK_SP() == -184LL) {')
        self.assertEqual(rows[0]['dead_slots'], [0])
        self.assertLess(text.index('LDD %stack.0'), text.index('STD_imm 0, %stack.0'))
        self.assertLess(text.index('STD_imm 0, %stack.0'), text.index('JNE_ri'))
        self.assertNotIn('STD_imm 0, %stack.1', text)

    def test_successor_read_preserves_slot(self):
        text, rows = self.apply("""  bb.0:
    successors: %bb.1, %bb.2
    $r8 = LDD %stack.0, 0, debug-location !3
    JNE_ri $r8, -184, %bb.2, debug-location !3
    JMP %bb.1
  bb.1:
    STD_imm 1, %stack.0, 0
    RET
  bb.2:
    $r3 = LDD %stack.0, 0
    RET
""", 'if (X86_SIM_L_STACK_SP() == -184LL) {')
        self.assertNotIn('STD_imm 0, %stack.0', text)

if __name__=='__main__':unittest.main()
