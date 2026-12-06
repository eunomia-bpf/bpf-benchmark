"""Lookup provenance retains tags without changing pointer payloads or paths."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_map_value_provenance import isa
from verifier_shaping import Arm64RangeProvenance
from arm64_map_value_provenance import map_value_intervals

class MapValueTags(unittest.TestCase):
    def emit(self, rows, pc):
        insns = [isa.NativeInsn(i * 4, op, tuple(args), '', reloc)
                 for i, (op, args, reloc) in enumerate(rows)]
        ranges = Arm64RangeProvenance.__new__(Arm64RangeProvenance)
        ranges.isa = isa
        ranges.intervals = map_value_intervals(isa, insns, [dict(
            native_symbol='heap', map_type=6, value_offset=None, value_size=25632)])
        lines = []
        ranges.append_pointer_tags(lines, next(i for i in insns if i.addr == pc))
        return lines

    prefix = [('adrp', ('x0', '0'), 'heap'),
              ('bl', ('0',), 'bpf_map_lookup_elem'),
              ('cbz', ('x0', '0xfffc'), None),
              ('mov', ('x20', 'x0'), None)]

    def test_lookup_base_keeps_tag_and_payload(self):
        lines = self.emit(self.prefix + [('ldr', ('x19', '[x20, #96]'), None)], 16)
        self.assertEqual(lines, ['\t*__a64_tag_cells[KPROG_ARM64_GPR_CELL(ARM64_X20)] = ARM64_SIM_TAG_MAP_VALUE;'])

    def test_native_pair_spill_and_reload(self):
        rows = self.prefix + [
            ('stp', ('x30', 'x20', '[sp, #-16]!'), None),
            ('mov', ('x20', '#7'), None),
            ('ldp', ('x30', 'x20', '[sp]', '#16'), None),
            ('ldr', ('x19', '[x20, #96]'), None)]
        self.assertEqual(len(self.emit(rows, 28)), 1)

    def test_call_that_changes_base_supplies_no_fact(self):
        rows = self.prefix + [
            ('bl', ('0x1c',), None),
            ('ldr', ('x19', '[x20, #96]'), None),
            ('b', ('0xfffc',), None),
            ('adrp', ('x20', '0'), 'heap'), ('ret', (), None)]
        self.assertEqual(self.emit(rows, 20), [])

    def test_nullable_or_scalar_base_supplies_no_fact(self):
        for rows in [self.prefix[:2], [('mov', ('x0', '#7'), None)]]:
            self.assertEqual(self.emit(rows + [('ldr', ('x19', '[x0, #96]'), None)], len(rows)*4), [])

    def test_join_with_changed_origin_supplies_no_fact(self):
        rows = self.prefix + [('cbz', ('x1', '0x18'), None),
            ('adrp', ('x20', '0'), 'heap'),
            ('ldr', ('x19', '[x20, #96]'), None)]
        self.assertEqual(self.emit(rows, 24), [])

    def test_scaled_arithmetic_operand_keeps_proven_lookup_tag(self):
        rows = self.prefix + [('add', ('x8', 'x20', 'x8', 'lsl #3'), None)]
        self.assertEqual(self.emit(rows, 16), [
            '\t*__a64_tag_cells[KPROG_ARM64_GPR_CELL(ARM64_X20)] = ARM64_SIM_TAG_MAP_VALUE;'])

    def test_arithmetic_after_pair_reload_keeps_tag(self):
        rows = self.prefix + [
            ('stp', ('x30', 'x20', '[sp, #-16]!'), None),
            ('mov', ('x20', '#7'), None),
            ('ldp', ('x30', 'x20', '[sp]', '#16'), None),
            ('add', ('x8', 'x20', 'x8', 'lsl #3'), None)]
        self.assertEqual(len(self.emit(rows, 28)), 1)

    def test_unknown_nullable_and_joined_arithmetic_operands(self):
        cases = [self.prefix[:2], [('mov', ('x0', '#7'), None)],
                 self.prefix[:3] + [('cbz', ('x1', '0x14'), None),
                                    ('mov', ('x0', '#7'), None)]]
        for rows in cases:
            with self.subTest(rows=rows):
                self.assertEqual(self.emit(rows + [
                    ('add', ('x8', 'x0', 'x8', 'lsl #3'), None)], len(rows)*4), [])

    def test_guarded_scaled_index_retains_identity_bound(self):
        rows = self.prefix + [
            ('ldr', ('w8', '[x1]'), None),
            ('cmp', ('w8', '#4'), None),
            ('b.hi', ('0xfffc',), None),
            ('add', ('x8', 'x20', 'x8', 'lsl #3'), None)]
        lines = self.emit(rows, 28)
        self.assertEqual(len(lines), 2)
        self.assertIn('ARM64_X20', lines[0])
        self.assertIn('ARM64_X8) & 7ULL', lines[1])
        self.assertTrue(all((x & 7) == x for x in range(5)))

    def test_guarded_index_and_pointer_survive_full_width_native_spill(self):
        rows = self.prefix + [
            ('ldr', ('w8', '[x1]'), None),
            ('cmp', ('w8', '#4'), None),
            ('b.hi', ('0xfffc',), None),
            ('stp', ('x20', 'x8', '[sp, #-16]!'), None),
            ('mov', ('x20', '#0'), None), ('mov', ('x8', '#0'), None),
            ('ldp', ('x20', 'x8', '[sp]', '#16'), None),
            ('add', ('x8', 'x20', 'x8', 'lsl #3'), None)]
        lines = self.emit(rows, 44)
        self.assertEqual(len(lines), 2)
        self.assertIn('ARM64_X20', lines[0])
        self.assertIn('ARM64_X8) & 7ULL', lines[1])

    def test_unbounded_index_keeps_ordinary_payload(self):
        rows = self.prefix + [('ldr', ('x8', '[x1]'), None),
            ('add', ('x8', 'x20', 'x8', 'lsl #3'), None)]
        self.assertEqual(len(self.emit(rows, 20)), 1)

    def test_read_modify_write_arithmetic_keeps_original_tag(self):
        rows = self.prefix + [('add', ('x20', 'x20', '#8'), None)]
        self.assertEqual(len(self.emit(rows, 16)), 1)

if __name__ == '__main__':
    unittest.main()
