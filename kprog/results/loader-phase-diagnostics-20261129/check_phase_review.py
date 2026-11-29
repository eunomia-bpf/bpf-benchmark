"""Check missing/duplicate/nested phase handling; these inputs are not measurements."""
import json
from pathlib import Path
import tempfile
import unittest
from review_phases import review


class PhaseReview(unittest.TestCase):
    def test_nested_and_missing_durations_do_not_become_totals_or_zeros(self):
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory) / 'parents.jsonl'
            parent.write_text(json.dumps(dict(pid=1, tid=2, total_ns=100,
                companion_total_ns=70, companion_lookup_spec_ns=60,
                native_link_exec_ns=20)) + '\n')
            result = review(parent)
            row = result['parents']['rows'][0]
            self.assertEqual(row['seconds']['total_ns'], 100 / 1e9)
            self.assertEqual(row['nested_within_companion_total'], ['companion_lookup_spec_ns'])
            self.assertNotIn('manifest_ns', row['seconds'])
            self.assertIsNone(result['children'])
            self.assertIsNone(result['parent_child_join'])

    def test_failed_duplicate_and_incomplete_children_are_all_retained(self):
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory) / 'parents.jsonl'
            parent.write_text('{"pid":1,"total_ns":100}\n')
            child = Path(directory) / 'children.jsonl'
            raw = dict(record='native_link_stage', phase='frozen_compile', pid=3,
                       output='same.bin', symbol='entry', duration_ns=50, status=1,
                       flock_stdout='unparsed lock diagnostic\n')
            child.write_text(json.dumps(raw) + '\n' + json.dumps(raw) + '\n')
            result = review(parent, child)
            self.assertEqual(len(result['children']['rows']), 2)
            self.assertEqual(result['child_groups'][0]['missing_phases'], ['frozen_proof'])
            self.assertEqual(result['child_groups'][0]['repeated_phases'], ['frozen_compile'])
            self.assertEqual(result['children']['rows'][1]['raw'], raw)
            self.assertIsNone(result['parent_child_join'])


if __name__ == '__main__':
    unittest.main()
