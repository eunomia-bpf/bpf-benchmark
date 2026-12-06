"""Regression cases for correlated-predicate certificate replay."""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("replay", Path(__file__).with_name("replay-certificates.py"))
replay = importlib.util.module_from_spec(spec)
spec.loader.exec_module(replay)


class CorrelatedReplay(unittest.TestCase):
    def setUp(self):
        self.definitions = {
            "%p": dict(block=1, operation="call ptr @read()"),
            "%q": dict(block=2, operation="call ptr @read()"),
            "%a": dict(block=3, operation="phi ptr [ %p, %2 ]"),
            "%i": dict(block=4, operation="ptrtoint ptr %a to i64"),
            "%x": dict(block=5, operation="icmp eq i64 %i, 0"),
            "%y": dict(block=6, operation="icmp eq ptr %p, null"),
        }
        self.components = dict(component={str(n): n for n in range(10)}, sizes=[1] * 10)
        self.core = [dict(value="%x", truth=True, block=5, target=6),
                     dict(value="%y", truth=False, block=6, target=7)]
        self.edges = [[2, 3], [5, 6], [6, 7]]

    def check(self):
        return replay.correlated(self.core, self.edges, self.definitions, self.components)

    def test_pointer_integer_alias_preserves_predicate(self):
        self.assertEqual(self.check()["rule"], "opposite SSA predicates")

    def test_agreeing_predicates_are_not_a_contradiction(self):
        self.core[1]["truth"] = True
        with self.assertRaisesRegex(ValueError, "no opposite"):
            self.check()

    def test_distinct_call_results_remain_distinct(self):
        self.definitions["%y"]["operation"] = "icmp eq ptr %q, null"
        with self.assertRaisesRegex(ValueError, "no opposite"):
            self.check()

    def test_narrowing_cast_is_not_removed(self):
        self.definitions["%i"]["operation"] = "ptrtoint ptr %a to i32"
        self.definitions["%x"]["operation"] = "icmp eq i32 %i, 0"
        with self.assertRaisesRegex(ValueError, "no opposite"):
            self.check()

    def test_phi_edge_is_required(self):
        self.edges.remove([2, 3])
        with self.assertRaises(KeyError):
            self.check()

    def test_recurrent_definition_stays_open(self):
        self.components["sizes"][1] = 2
        with self.assertRaisesRegex(ValueError, "recurrent defining"):
            self.check()

    def test_singleton_self_loop_stays_open(self):
        self.components["self_loops"] = {"1"}
        with self.assertRaisesRegex(ValueError, "recurrent defining"):
            self.check()

    def test_ne_predicate_normalizes_polarity(self):
        self.definitions["%y"]["operation"] = "icmp ne ptr %p, null"
        self.core[1]["truth"] = True
        self.assertEqual(self.check()["rule"], "opposite SSA predicates")


if __name__ == "__main__":
    unittest.main()
