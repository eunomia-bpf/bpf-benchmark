"""Check the measured native cursor/length recurrence without loading B."""
import json
from pathlib import Path

ROOT = Path('/workspaces/kprog-raw/copyhelper159')
PREV = Path('/workspaces/kprog-raw/copyhelper158')
KEY = 'x86_kvm_corpus_20261201_164031_677736-post-fg2gAp'
rows = json.loads((ROOT / 'native-instructions.json').read_text())
callback = json.loads((ROOT / 'native-functions.json').read_text())
by = {int(i['pc'], 16): i for i in rows + callback}
checked_sites = []


def instruction(pc, op, args):
    i = by[pc]
    assert (i['op'], i['args']) == (op, args), (hex(pc), i)
    checked_sites.append(i)


# Initial pointer displacement and remaining length are equal on both entries.
instruction(0xb61, 'lea', ['r15', '[r13+0x1000]'])
instruction(0xbc9, 'mov', ['r15', 'r13'])
instruction(0xbcc, 'add', ['r15', '0xff6'])
instruction(0xbee, 'mov', ['eax', '0xff6'])
instruction(0xbf5, 'mov', ['eax', '0x1000'])
instruction(0xc2c, 'mov', ['QWORD PTR [rsp+0x60]', 'r15'])
instruction(0xc35, 'mov', ['DWORD PTR [rsp+0x68]', 'eax'])

# The inline body consumes min(name, remaining) plus its slash bit from both.
instruction(0xf3f, 'sub', ['ecx', 'r13d'])
instruction(0xf47, 'cmovb', ['ecx', 'edi'])
instruction(0xf4a, 'setb', ['dil'])
instruction(0xf50, 'mov', ['eax', 'ebp'])
instruction(0xf58, 'add', ['esi', 'eax'])
instruction(0xf5d, 'sub', ['edi', 'esi'])
instruction(0xf5f, 'mov', ['DWORD PTR [rsp+0x68]', 'edi'])
instruction(0xf63, 'sub', ['r15', 'rsi'])
instruction(0xf6c, 'cmp', ['r15', '0xfff'])

# The helper callback has the same recurrence at its closure field offsets.
instruction(0x4b46, 'sub', ['r8', 'rdi'])
instruction(0x4b49, 'mov', ['ebp', 'DWORD PTR [rbx+0x38]'])
instruction(0x4b56, 'sub', ['esi', 'ebp'])
instruction(0x4b58, 'cmovb', ['esi', 'eax'])
instruction(0x4b5b, 'setb', ['al'])
instruction(0x4b60, 'mov', ['ecx', 'r15d'])
instruction(0x4b66, 'add', ['r9d', 'ecx'])
instruction(0x4b6b, 'sub', ['eax', 'r9d'])
instruction(0x4b6e, 'mov', ['DWORD PTR [rbx+0x38]', 'eax'])
instruction(0x4b76, 'sub', ['r8', 'r9'])
instruction(0x4b7f, 'cmp', ['r8', '0xfff'])

# The final length is zero on an unchanged-pointer path, otherwise 4096-L.
instruction(0x10c4, 'mov', ['eax', 'DWORD PTR [rsp+0x68]'])
instruction(0x10d1, 'mov', ['esi', '0x1000'])
instruction(0x10d6, 'sub', ['esi', 'eax'])
instruction(0x10f9, 'xor', ['eax', 'eax'])
instruction(0x110f, 'and', ['r12d', '0xfff'])
instruction(0x1250, 'mov', ['eax', 'ecx'])
instruction(0x1252, 'movzx', ['ecx', 'BYTE PTR [r15+rax*1]'])

# Enumerate direct writes to the coupled fields, including all post-copy paths.
main_fields = {'QWORD PTR [rsp+0x60]', 'DWORD PTR [rsp+0x68]'}
callback_fields = {'QWORD PTR [rbx+0x30]', 'DWORD PTR [rbx+0x38]'}
main_writes = [i for i in rows if i['op'] == 'mov' and i['args'][0] in main_fields]
callback_writes = [i for i in callback if i['op'] == 'mov' and i['args'][0] in callback_fields]
assert {i['pc'] for i in main_writes} == {'0xc2c', '0xc35', '0xf5f', '0xfce', '0xfe5', '0x1000', '0x103f'}
assert {i['pc'] for i in callback_writes} == {'0x4b6e', '0x4be8', '0x4c31', '0x4c7c'}

MASK32 = (1 << 32) - 1
transitions = 0
for remaining in range(4097):
    # Every name < remaining is checked. Names >= remaining have identical
    # consumption; the comparison boundaries and full-width extreme are checked.
    names = range(remaining)
    for name in (*names, remaining, remaining + 1, MASK32):
        carry = name < remaining
        zero = name == remaining
        eax = remaining if not carry and not zero else name
        consumed = int(carry) + eax
        after_length = (remaining - consumed) & MASK32
        after_offset = (remaining - consumed) & ((1 << 64) - 1)
        assert 0 <= after_offset <= 4096
        assert after_length == after_offset
        # Both native error branches after the update are unreachable under
        # this invariant: no subtraction borrow, and the result is <4096.
        assert consumed <= remaining and after_offset < 4096
        transitions += 1

copy_cases = 0
byte_cases = 0
for offset in range(4097):
    size = (4096 - offset) & 0xfff
    if size:
        assert offset + size - 1 <= 4095
    if size & 1:
        # Native 8-byte loop followed by the ordered 4-, 2-, 1-byte tail.
        cursor = size // 8 * 8 + (size & 4) + (size & 2)
        assert cursor == size - 1
        assert offset + cursor == 4095
        byte_cases += 1
    copy_cases += 1
assert ((4096 - 4086) & 0xfff) == 10
assert not (10 & 1)

mapping = json.loads((ROOT / 'native-btf-map.json').read_text())
record = [r for r in mapping['B_to_P']
          if r['B'] <= 17255 and r.get('P') == '0x1252'][-1]
art = json.loads((PREV / 'gen' / KEY / 'artifacts.json').read_text())
result = {
    'source_commit': mapping['source_commit'],
    'requests': ['post-fg2gAp', 'post-vGBOlO'],
    'verdict': 'refused', 'processed': 9963730, 'frame_bytes': 496,
    'first_refusal_B': 17255, 'first_refusal_P': '0x1252',
    'BTF_record': record, 'log': mapping['log'],
    'B_sha256': mapping['B_sha256'],
    'native_sha256': art['native_sha256'],
    'map_value_size': 4352, 'observed_base_offset': 4086,
    'observed_index': 266, 'observed_effective_offset': 4352,
    'native_relation': 'cursor - buffer_base == remaining in [0,4096]',
    'native_transition': 'consume = min(name_u32,remaining) + (name_u32 < remaining); subtract consume from cursor and remaining',
    'native_copy_length': '0 when unchanged; otherwise (4096-remaining)&4095',
    'at_observed_base': {'possible_lengths': [0, 10],
                         'last_possible_read_offset': 4095,
                         'final_byte_tail_reachable': False},
    'classification': 'The measured read state is incompatible with the native cursor/length relation. This is local instruction evidence, not a verdict for all behavior of P.',
    'native_sites': checked_sites,
    'coupled_field_writes': main_writes + callback_writes,
    'checks': {'native_sites': len(checked_sites), 'transition_cases': transitions,
               'copy_offsets': copy_cases, 'byte_tail_offsets': byte_cases},
    'scope': 'Finite arithmetic checks cover all reachable remaining values, every smaller name, and the saturated comparison class. Induction uses the source/native initialization and field updates; this is not a whole-program proof.',
}
(ROOT / 'instruction-evidence.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result['checks'], sort_keys=True))
print('native offset 4086: copy length 0 or 10; final byte tail is unreachable')
