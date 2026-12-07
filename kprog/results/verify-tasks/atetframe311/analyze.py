"""Record the reaching definitions of the named substring-length scalar."""
from pathlib import Path
from collections import defaultdict
import hashlib
import json
import re
import subprocess

ROOT = Path('/workspaces/kprog-raw/atetframe311')
KEY = 'arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ'
OLD = Path('/workspaces/kprog-raw/atetframe304/gen') / KEY
RESTORED = Path('/workspaces/kprog-raw/atetframe307/gen') / KEY

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def disassemble(path):
    return subprocess.check_output(
        ['llvm-objdump-18', '-d', '--no-show-raw-insn', str(path)], text=True)

native_text = disassemble(OLD / 'trusted_arm64.proof.o')
b_text = disassemble(OLD / 'trusted_arm64.bpf.o')
native = {}
for line in native_text.splitlines():
    match = re.match(r'\s*([0-9a-f]+):\s*(.*)', line)
    if match:
        native[int(match[1], 16)] = match[2]
ins = {}
for line in b_text.splitlines():
    match = re.match(r'\s*(\d+):\s*(.*)', line)
    if match:
        ins[int(match[1])] = match[2]

# Instruction offsets are relative to the following eight-byte instruction;
# ldimm64 occupies two instruction positions. Follow both conditional edges.
keys = sorted(ins)
pred = defaultdict(list)
for position, index in enumerate(keys[:-1]):
    text = ins[index]
    targets = []
    branch = re.search(r'(?:goto|gotol) ([+-]0x[0-9a-f]+)', text)
    if branch:
        targets.append(index + 1 + int(branch[1], 16))
    if not text.startswith(('goto ', 'gotol ', 'exit')):
        targets.append(keys[position + 1])
    for target in targets:
        assert target in ins, (index, target)
        pred[target].append(index)

# Stop at every direct frame write overlapping any byte of fp-344..fp-337.
# Both first reaching writes below initialize the complete eight-byte cell.
seen = set()
pending = [54093]
stores = []
loads = []
while pending:
    index = pending.pop()
    if index in seen:
        continue
    seen.add(index)
    text = ins[index]
    store = re.match(r'\*\(u(8|16|32|64) \*\)\(r10 - (0x[0-9a-f]+)\)', text)
    if store:
        lower = -int(store[2], 16)
        upper = lower + int(store[1]) // 8
        if lower < -336 and upper > -344:
            stores.append(index)
            continue
    if 'r10 - 0x158)' in text:
        loads.append(index)
    pending.extend(pred[index])
assert sorted(stores) == [31850, 60927], stores
assert sorted(loads) == [53850, 54088, 54093], loads
assert ins[53851].startswith('if w1 == 0x0 ')
for read, store in [(31847, 31850), (60924, 60927)]:
    assert ins[read] == 'r4 = *(u32 *)(r9 - 0x4)'
    assert ins[store] == '*(u64 *)(r10 - 0x158) = r4'

native_pcs = [0x24, 0x2c, 0x30, 0x34, 0x3c, 0x140, 0x144, 0x148,
              0x14c, 0x150, 0x1e8, 0x1ec, 0x300, 0x304,
              0xbbc, 0xbc0, 0xc24, 0xc2c, 0xc30, 0xc34, 0xc50, 0xc54,
              0xc58, 0x152c, 0x1534, 0x175c, 0x1760, 0x1764, 0x176c,
              0x1ad4, 0x1ad8, 0x1adc, 0x1b0c, 0x1b10, 0x1b14, 0x1b18,
              0x1b1c, 0x1b20, 0x1b24, 0x1b28, 0x1b2c, 0x1b30, 0x1b34,
              0x1b38, 0x1b3c]
b_indices = list(range(31844, 31851)) + list(range(60921, 60928))
b_indices += [53850, 53851] + list(range(54087, 54101))
evidence = {
    'request': 'post-JJoagQ',
    'retained_source_commit': '51466d1844db96c051996795173f861e30bac81d',
    'restored_candidate': '72d95f1365f2df9825bf261cfecb79f6f35dae75',
    'retained_B': str(OLD / 'trusted_arm64.bpf.o'),
    'retained_B_sha256': sha(OLD / 'trusted_arm64.bpf.o'),
    'native_proof_sha256': sha(OLD / 'trusted_arm64.proof.o'),
    'native_proof_matches_restored_candidate':
        sha(OLD / 'trusted_arm64.proof.o') == sha(RESTORED / 'trusted_arm64.proof.o'),
    'native_instructions': {hex(pc): native[pc] for pc in native_pcs},
    'B_instructions': {str(index): ins[index] for index in b_indices},
    'reaching_direct_stack_writes': sorted(stores),
    'reaching_stack_reads': sorted(loads),
    'backward_CFG_instructions': len(seen),
    'entry_length_interval': [0, 0xffffffff],
    'header_provenance': {
        'map': 'process_call_heap',
        'map_relocation_P': ['0x24', '0x2c'],
        'base': 'X20 = nonnull map lookup result at P0x30..P0x3c',
        'index': 'map-derived offset masked with 0x7ff at P0x148',
        'argument_X1': 'X20 + masked_offset + 0x90 at P0x14c..P0x150',
        'argument_W2': '8 at P0x300',
        'header_address': 'X20 + masked_offset + 0x94',
        'guard_scope':
            'The mask bounds the address offset, not the u32 contents read at P0xbc0.',
    },
    'nonzero_substring_length_interval': [1, 0xffffffff],
    'interval_loss_instruction': None,
    'interval_conclusion':
        'The native word load has no narrower bound on the substring path. '
        'The complete scalar is stored and reloaded in one 64-bit frame cell. '
        'The [0,4095] copy-length mask is in a different callee.',
    'P1760': {
        'callee': 'filter_char_buf_equal',
        'word_result': '(W23-W1) modulo 2^32, zero extended into X8',
        'fallthrough_guard': 'P0x1764 excludes signed results <= 0 using SUBS NZCV',
        'sound_positive_word_interval': [1, 0x7fffffff],
        'P176c_W2_interval': [0, 4095],
        'substring_relation':
            'P0xc48 calls this callee; P0xc58 calls filter_char_substring. '
            'The copy mask does not define the latter call argument.',
    },
    'loop_relation': 'N=X24; X8=k; X10=N-k; 0<=k<N on the native loop body',
    'retained_verdict': {'verdict': 'refused', 'B': 54705, 'P': '0x1b3c',
                         'processed': 3400277, 'jumps': 65537, 'frame_bytes': 416},
    'new_generations': 0, 'new_claims': 0, 'new_loads': 0,
}
assert evidence['native_proof_matches_restored_candidate']
(ROOT / 'instruction-evidence.json').write_text(json.dumps(evidence, indent=2) + '\n')
print('post-JJoagQ: two full-width reaching stores; native interval [1,0xffffffff]; no interval loss')
