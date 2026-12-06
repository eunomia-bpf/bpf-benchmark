"""Extract sufficient constant-certificate edges, then use ordinary replay.

The existing independent checker records the phi edges it actually traverses.
This instrumentation emits those edges rather than every solver dependency.
The emitted certificates still require replay by the unchanged checker.
"""
import argparse
import ast
import json
import sys
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('--checker', type=Path, required=True)
parser.add_argument('--source', type=Path, required=True)
parser.add_argument('--evidence', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args()
tree = ast.parse(args.checker.read_text())
count = 0
for node in ast.walk(tree):
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == 'append':
        if isinstance(node.func.value, ast.Name) and node.func.value.id == 'checked':
            for keyword in node.args[0].keywords:
                if keyword.arg == 'edges':
                    keyword.value = ast.parse('sorted(used, key=str)', mode='eval').body
                    count += 1
assert count == 1
temporary = args.output.with_suffix('.used-edges.json')
sys.argv = [str(args.checker), '--source', str(args.source), '--evidence',
            str(args.evidence), '--output', str(temporary)]
exec(compile(ast.fix_missing_locations(tree), str(args.checker), 'exec'), {})
checks = json.loads(temporary.read_text())
records = json.loads(args.evidence.read_text())['candidates'][0]['iterations']
assert len(records) == len(checks['certificates'])
reduced = []
before = after = 0
for record, check in zip(records, checks['certificates']):
    constraint = record['constraints']
    assert len(constraint['core']) == 1
    assert constraint['core'][0]['block'] == check['block']
    original = constraint['excluded_edge_conjunction']
    edges = check['edges']
    assert set(map(tuple, edges)) <= set(map(tuple, original))
    before += len(original)
    after += len(edges)
    reduced.append(dict(constraints=dict(constraint, excluded_edge_conjunction=edges)))
args.output.write_text(json.dumps(dict(candidates=[dict(iterations=reduced)]), indent=2)+'\n')
print(json.dumps(dict(certificates=len(reduced), original_edges=before, sufficient_edges=after)))
