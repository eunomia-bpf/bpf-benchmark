"""Record conditional cursor arithmetic and the missing relational state."""
import gzip
import hashlib
import json
import re
from pathlib import Path

RAW = Path('/workspaces/kprog-raw/xtetlimit186')
PREV = Path('/workspaces/kprog-raw/xtetlimit185')
program = json.loads((PREV / 'native-program.json').read_text())
pcs = {0x45b, 0x50f, 0x516, 0x5fa, 0x61a, 0x61f, 0x624, 0x62b,
       0x991, 0x996, 0x9a3, 0x9b0, 0x9b8, 0x9bb, 0x9bf, 0x9c1,
       0x9c4, 0x9c7, 0x9ca, 0x9cc, 0x9cf, 0x9d1, 0x9d5, 0x9d8,
       0x9de, 0x9e5, 0xa3d, 0xa40, 0xa57, 0xa72, 0xab1,
       0xaf0, 0xaf5, 0xafa, 0xb15, 0xb18, 0xb27, 0xb2c, 0xb3d,
       0xb50, 0xb53, 0xb55, 0xb5a, 0xb64, 0xb70, 0xb72, 0xb75,
       0xb79, 0xb7e, 0xb82, 0xccb, 0xce4,
       0x2b0f, 0x2b13, 0x2b17, 0x2b1a, 0x2b22, 0x2b25,
       0x2b27, 0x2b29, 0x2b2c, 0x2b2f, 0x2b31, 0x2b34,
       0x2b37, 0x2b3a, 0x2b3c, 0x2b3f, 0x2b47, 0x2b4a,
       0x2b50, 0x2b57, 0x2b6a, 0x2bb9, 0x2bed, 0x2bf8,
       0x2c02, 0x2c4d}
native = [r for r in program if int(r['pc'], 16) in pcs]
(RAW / 'instruction-evidence.json').write_text(json.dumps({
    'source_candidate': '85e0ff8bdd8a6d45a1fd8d1df9c4aa9ece7eafe8',
    'instructions': native,
    'missing_requested_pcs': [hex(pc) for pc in sorted(pcs)
                              if not any(int(r['pc'], 16) == pc for r in native)]
}, indent=2) + '\n')

# For remaining in [0,4096], every unsigned 32-bit length belongs to
# one of two regions: length < remaining, or length >= remaining.
# Enumerate the former exactly; the latter has the constant amount remaining.
# This calculation does not establish the precondition at native joins.
cases = failures = borrow_paths = upper_guard_paths = 0
for remaining in range(4097):
    for length in range(remaining + 1):
        cases += 1
        amount = min(length, remaining) + int(length < remaining)
        new_count = (remaining - amount) & 0xffffffff
        position_offset = remaining - amount
        borrow_paths += int(position_offset < 0)
        upper_guard_paths += int(position_offset > 4095)
        failures += int(not (0 <= amount <= remaining and
                             0 <= new_count <= 4096 and
                             position_offset == new_count))

states = json.loads((PREV / 'callback-summary-source-aliases.json').read_text())
selected_states = [r for r in states['records']
                   if r['pc'] in {'0xb55', '0xb70', '0xccb'}]
log = PREV / ('load-post-13aOPX/'
    'x86_kvm_corpus_20261201_164031_677736-post-13aOPX.log.gz')
measured = {}
with gzip.open(log, 'rt', errors='replace') as stream:
    lines = stream.readlines()
for n, line in enumerate(lines):
    if 'R3 min value is negative' in line:
        measured['reason'] = line.strip()
        measured['instruction_evidence'] = lines[max(0, n-4):n+1]
    if line.startswith('processed '):
        measured['processing'] = line.strip()
    if re.match(r'12368:', line):
        measured['first_refused_instruction'] = line.strip()

proof = {
    'candidate_commit': '85e0ff8bdd8a6d45a1fd8d1df9c4aa9ece7eafe8',
    'request': 'post-13aOPX',
    'log_sha256': hashlib.sha256(log.read_bytes()).hexdigest(),
    'measured': measured,
    'conditional_arithmetic': {
        'entry_premise': 'position = base + remaining; 0 <= remaining <= 4096',
        'length_partition': ['0 <= length < remaining',
                             'remaining <= length <= 4294967295'],
        'amount': 'min(length, remaining) + (length < remaining)',
        'checked_partition_cases': cases,
        'arithmetic_failures': failures,
        'count_only_borrow_paths_under_premise': borrow_paths,
        'count_only_upper_guard_paths_under_premise': upper_guard_paths,
        'published_postcondition': 'position_next = base + remaining_next',
        'positive_count_endpoint': 'position + (4096 - remaining) = base + 4096',
        'capped_position': 'base + 4096 - kept',
        'scope': 'Arithmetic under the stated premise; not a whole-program certificate.'
    },
    'native_state_observations': selected_states,
    'missing_representation': {
        'state_fields': ['defined', 'aliases', 'flags', 'opaque', 'pointers',
                         'constants', 'tags', 'cell_tags'],
        'at_P0xb55_P0xb70_P0xccb':
            'RBX, RBP, R12, R15 constants are unknown; no affine scalar-memory relation is recorded.',
        'callback_return':
            'Copies memory opacity, pointer aliases, and cell tags; no scalar equalities.',
        'join':
            'Keeps equal scalar constants only; no position-minus-remaining equality.'
    },
    'next_implementation': [
        'Represent position - base - zext32(remaining) = 0 as a path-qualified scalar-memory relation.',
        'Establish it from P0x45b/P0x50f/P0x61f/P0x62b, including the intervening map read and writes.',
        'Transfer and join it through the native loop and bpf_loop callback memory effects; invalidate it on overlapping unmodelled writes.',
        'Use base + 4096 - kept only on the P0xb53 fallthrough through P0xb55/P0xb64, retaining native no-progress values and original ADD flag operands.',
        'Generate the two still-refused representatives, compare printed bsame words, claim and load each changed eligible B once.'
    ]
}
(RAW / 'affine-evidence.json').write_text(json.dumps(proof, indent=2) + '\n')
print(json.dumps({'checked_partition_cases': cases, 'arithmetic_failures': failures,
                  'borrow_paths': borrow_paths, 'upper_guard_paths': upper_guard_paths,
                  'instruction_records': len(native), 'endpoint_states': len(selected_states)}))
