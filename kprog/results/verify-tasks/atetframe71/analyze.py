from pathlib import Path
import collections
import gzip
import hashlib
import json
import re
import subprocess

RAW = Path('/workspaces/kprog-raw/atetframe71')
REPO = Path('/workspaces/repository')
CANDIDATE = '91b6ec8aaf'
BASE = Path('/workspaces/kprog-raw/atetframe63/gen/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ')
CONTEXT = Path('/workspaces/repository/kprog/results/verify-tasks/atetframe67/JJoagQ.context.json')
B = BASE / 'trusted_arm64.bpf.o'
P = BASE / 'trusted_arm64.proof.o'

def run(args):
    result = subprocess.run(args, stdin=subprocess.DEVNULL, capture_output=True, text=True)
    result.check_returncode()
    return result.stdout

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

index = json.loads(run(['python3', '/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py', 'lookup', str(B), str(CONTEXT)]))
assert index['verdict'] == 'refused' and index['matching_loads'] == 1
(RAW / 'index-lookup.json').write_text(json.dumps(index, indent=2) + '\n')
pdis = run(['llvm-objdump-18', '-dr', '--no-show-raw-insn', str(P)])
bdis = run(['llvm-objdump-18', '-d', '--no-show-raw-insn', str(B)])

def section(text, name):
    start = text.index('<' + name + '>:')
    stop = text.find('\n000000000000', start + 1)
    return text[start:stop if stop >= 0 else len(text)]

def insns(text):
    return {int(m[1], 16): m[2].strip() for line in text.splitlines()
            if (m := re.match(r'\s*([0-9a-f]+):\s+(.+)', line)) and not m[2].startswith('R_')}

entry = insns(section(pdis, 'generic_retkprobe_filter_arg'))
filebuf = insns(section(pdis, 'filter_file_buf'))
filetype = insns(section(pdis, 'filter_file_type'))
expected = {
    0x30: 'bl\t0x30', 0x3c: 'mov\tx20, x0',
    0x144: 'ldr\tx8, [x8, #0x5e78]', 0x148: 'and\tx8, x8, #0x7ff',
    0x14c: 'add\tx8, x20, x8', 0x150: 'add\tx1, x8, #0x90',
    0x1a8: 'add\tx1, x1, #0x4', 0x1ac: 'bl\t0x42c', 0x2dc: 'bl\t0x42c',
}
for pc, operand in expected.items():
    assert entry[pc].startswith(operand), (hex(pc), entry.get(pc))
assert 'R_AARCH64_CALL26\tbpf_map_lookup_elem' in section(pdis, 'generic_retkprobe_filter_arg')
assert 'R_AARCH64_ADR_GOT_PAGE\tprocess_call_heap' in section(pdis, 'generic_retkprobe_filter_arg')
assert filebuf[0x4a4].startswith('bl\t0x2fc0')
assert filetype[0x2fc8] == 'ldr\tw8, [x1]'
assert filetype[0x2fd0].startswith('cmp\tw8, #0x1, lsl #12')
assert filetype[0x2fd4].startswith('b.hi\t0x30bc')
assert filetype[0x2fd8] == 'add\tx8, x1, x8'
assert filetype[0x2fdc] == 'adds\tx2, x8, #0x8'
assert filetype[0x2fe0].startswith('b.pl\t0x2ff8')
assert filetype[0x2fe4].startswith('tbz\tx2, #0x3f, 0x301c')
assert filetype[0x2fe8] == 'ldrh\tw8, [x2]'
selected = []
for title, data, pcs in [
    ('map origin and argument', entry, [0x24,0x2c,0x30,0x34,0x3c,0x128,0x12c,0x130,0x134,0x138,0x140,0x144,0x148,0x14c,0x150,0x1a8,0x1ac,0x2dc]),
    ('forwarding call', filebuf, [0x4a0,0x4a4]),
    ('full-address predicates', filetype, list(range(0x2fc8, 0x2fec, 4))),
]:
    selected.append(title)
    selected.extend(f'{pc:#06x}: {data[pc]}' for pc in pcs)
(RAW / 'P-origin.txt').write_text('\n'.join(selected) + '\n')
bi = {int(m[1]): m[2].strip() for l in bdis.splitlines()
      if (m := re.match(r'\s*([0-9]+):\s+(.+)', l))}
pcs = [33728,33732,33733,33790,33791,33792,33793,33794,33798,33800,33801,33802,33803,33804,33805,33806,33808]
(RAW / 'B-spill-predicates.txt').write_text('\n'.join(f'{pc}: {bi[pc]}' for pc in pcs) + '\n')
assert bi[33792] == 'r1 = *(u64 *)(r10 - 0x148)'
assert bi[33793] == 'r6 += r1'
assert bi[33802] == 'r6 += 0x8'
assert bi[33804] == 'r1 ^= -0x1'

context = json.loads(CONTEXT.read_text())
shape = next(m for m in context['maps'] if m['name'] == 'process_call_heap')
assert shape['value_size'] == 25632
with gzip.open(index['log'], 'rt') as stream:
    logs = stream.read()
processed = int(re.search(r'processed (\d+) insns', logs)[1])
frame = int(re.search(r'stack depth (\d+)', logs)[1])
assert processed == 702715 and frame == 504
assert '33804: (a7)' in logs
map_state = [l.strip() for l in logs.splitlines() if l.startswith('33802:')][0]
assert 'off=152' in map_state and 'umax32=6143' in map_state
(RAW / 'retained-verdict.json').write_text(json.dumps({
    'verdict':index['verdict'], 'processed':processed, 'frame_bytes':frame,
    'first_refusal_instruction':33804, 'typed_pointer_state':map_state,
    'index_key':index['key'], 'matching_loads':index['matching_loads'],
    'log':index['log'],
}, indent=2)+'\n')

header = 'kprog/arm64/arm64_sim_local_bpf.h'
source = run(['git', '-C', str(REPO), 'show', CANDIDATE + ':' + header])
assert 'union arm64_sim_gpr {\n\tvoid *ptr;\n\t__u64 x;\n\t__u32 w;\n};' in source
materialize = source[source.index('#define ARM64_SIM_L_MATERIALIZE_INTO'):source.index('#define ARM64_SIM_L_MATERIALIZE(VALUE')]
assert 'ARM64_SIM_TAG_STACK' in materialize and 'ARM64_SIM_TAG_RETURN' in materialize
assert 'MAP_VALUE' not in materialize

# Arithmetic witnesses describe 64-bit words, not measured native map bases.
mask = (1 << 64) - 1
cases = []
for base in [0, 1 << 32, 0x7ffffffffffff000, 0xffff000000000000]:
    for delta in [0, 4]:
        for d in [0, 2047]:
            for length in [0, 4096]:
                off = 0x90 + delta + d + length + 8
                value = (base + off) & mask
                n = value >> 63
                pl = int(n == 0)
                tbz = int((value & (1 << 63)) == 0)
                assert pl == tbz
                cases.append(dict(base=hex(base), delta=delta, d=d, length=length,
                                  offset=off, value=hex(value), PL=pl, TBZ=tbz,
                                  offset_PL=int(off >> 63 == 0)))
assert len(cases) == 32
max_offset = 0x90 + 4 + 2047 + 4096 + 8
assert max_offset + 2 <= shape['value_size']
evidence = dict(
    request='post-JJoagQ', retained_source='5d8324c98e049a00ae456673f9b3b2c090f46cec',
    restored_candidate=run(['git','-C',str(REPO),'rev-parse',CANDIDATE]).strip(),
    verify_source='c65d03ba6587a59916d4e33853e8757c12664b10',
    P_sha256=sha(P), B_sha256=sha(B), header_sha256=hashlib.sha256(source.encode()).hexdigest(),
    shape=shape,
    origin='H = successful process_call_heap lookup result at P0x30, retained in x20 at P0x3c',
    argument='x1 = H + 144 + (recorded_argument_offset & 2047) + delta; delta in {0,4}',
    result='x2 = (H + 152 + delta + d + length) mod 2^64; d in [0,2047], length in [0,4096]',
    flags='PL = (bit63(x2) == 0); TBZ at P0x2fe4 tests the identical bit without an intervening x2 write',
    correlation='Along P0x2fe0 fallthrough N=1, so P0x2fe4 TBZ is untaken.',
    offset_interval=[152,max_offset], halfword_end_max=max_offset+2,
    arithmetic_cases=cases,
    offset_only_differences=sum(c['PL'] != c['offset_PL'] for c in cases),
    representation='The existing union preserves typed pointer bits, not an independent scalar full address. A copy, a spill and a reload retain that pointer type. Materialize adds bases only for STACK and RETURN.',
    limitation='P and request map shape identify H and its bounds but supply no independent scalar full-address H binding. The absolute value is a runtime helper result. No equality between an independent scalar and H has been established.',
    classification='Retained B has a type-operation refusal. These instruction and interval checks establish no genuine semantic refusal of P.',
    operations=dict(generation=0,bsame=0,claim=0,load=0,index_lookup=1),
)
(RAW/'instruction-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
print(json.dumps(dict(request='post-JJoagQ',verdict=index['verdict'],processed=processed,first_refusal=33804,arithmetic_cases=len(cases),offset_only_differences=evidence['offset_only_differences'],max_offset=max_offset)))
