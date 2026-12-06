"""Compare layout decisions on the captured production pre-layout MIR."""
from pathlib import Path
import gzip
import json
import subprocess
import sys

root = Path('/workspaces/kprog-raw/xlsframe79')
worktree = Path('/var/tmp/kprog-worktrees/kprog-xlsframe79')
sys.path.insert(0, str(worktree / 'kprog'))
from verifier_shaping import machine_blocks, register_effects

baseline = {}


def capture(state):
    baseline[state['di']] = set(state['selected'])


source = subprocess.check_output(
    ['git', 'show', 'cdbe6c87b9:kprog/scalar_payload_layout.py'],
    cwd=worktree, text=True)
needle = '        selected = set(sorted(selected)'
assert source.count(needle) == 1
source = source.replace(needle, '        capture(locals())\n' + needle)
namespace = dict(capture=capture)
exec(compile(source, 'baseline-layout-diagnostic', 'exec'), namespace)
with gzip.open(root / 'pre-layout.mir.gz', 'rt') as stream:
    documents = stream.read().split('\n---\n')
_, reports = namespace['layout_scalar_payloads'](
    documents, machine_blocks, register_effects)
summary = []
for path in sorted(root.glob('components-*.json')):
    data = json.loads(path.read_text())
    selected = baseline.get(data['document'], set())
    promoted = [row for row in data['components'] if row['discriminator']
                and (row['slot'], row['component']) in selected]
    numeric = [row for row in data['components'] if row['proven_numeric']
               and row['selected_before_discriminator'] and not row['discriminator']]
    summary.append(dict(document=data['document'],
        baseline_selected_components=len(selected),
        current_selected_components=data['selected_components'] - data['discriminator_components'],
        discriminator_components=data['discriminator_components'],
        baseline_array_components_now_full_width_frame=promoted,
        proven_numeric_components_moved_from_frame=numeric,
        extra_full_width_frame_storage_before_reuse=8 * len(promoted)))
result = dict(request='post-LSEu4v', application='tracee',
    baseline_source='cdbe6c87b9', candidate_source='0ea82ca30a',
    input='production pre-layout MIR captured before scalar payload layout',
    comparison='Both layout algorithms applied to the same captured MIR; frame allocation is subsequently coalesced.',
    baseline_reports=reports, documents=summary)
(root / 'measured-components.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(dict(documents=len(summary), promoted=sum(
    len(row['baseline_array_components_now_full_width_frame']) for row in summary))))
