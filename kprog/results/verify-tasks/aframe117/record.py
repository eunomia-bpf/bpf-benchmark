from pathlib import Path
import gzip
import hashlib
import json
import re
import shutil
import struct
import subprocess
from elftools.elf.elffile import ELFFile

raw = Path('/workspaces/kprog-raw/aframe117')
prior = Path('/workspaces/kprog-raw/aframe116')
req = 'arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY'
obj = prior / 'gen-combined' / req / 'trusted_arm64.bpf.o'
proof = obj.with_name('trusted_arm64.proof.o')
log = prior / 'result' / (req + '.log.gz')
candidate = json.loads((prior / 'candidate.json').read_text())
index = json.loads((prior / 'index-add.json').read_text())
assert index['added'] and index['verdict'] == 'refused'
for name, expected in [('generation.rc', '0'), ('claim.rc', '1'),
                       ('load-next.rc', '0'), ('worktree-drop.rc', '0')]:
    assert (prior / name).read_text().strip() == expected
assert (prior / 'bsame.txt').read_text().startswith('different:')
assert (prior / 'postprocess.done').exists()
assert not Path('/var/tmp/kprog-worktrees/kprog-aframe116').exists()
processes = []
for name in ['generation.pid', 'load-server.pid']:
    pid = int((prior / name).read_text())
    cmdline = Path('/proc') / str(pid) / 'cmdline'
    cmd = cmdline.read_bytes().replace(b'\0', b' ').decode() if cmdline.exists() else ''
    assert not cmd, (pid, cmd)
    processes.append({'pid_file': name, 'pid': pid, 'state': 'exited'})

with obj.open('rb') as f:
    elf = ELFFile(f)
    b = elf.get_section_by_name('.BTF').data()
    h = struct.unpack_from('<HBBIIIII', b)
    strings = b[h[3] + h[6]:h[3] + h[6] + h[7]]
    def string(n):
        return strings[n:strings.index(0, n)].decode()
    ext = elf.get_section_by_name('.BTF.ext').data()
    h = struct.unpack_from('<HBBIIIIIII', ext)
    off, end = h[3] + h[6], h[3] + h[6] + h[7]
    size = struct.unpack_from('<I', ext, off)[0]
    off += 4
    line_records = []
    while off < end:
        section, n = struct.unpack_from('<II', ext, off)
        off += 8
        for _ in range(n):
            ins, file, line, col = struct.unpack_from('<IIII', ext, off)
            off += size
            if string(section) == 'kprobe/trusted':
                line_records.append(dict(B=ins // 8, file=string(file),
                                         text=string(line), line=col >> 10))
mapping = [r for r in line_records if r['B'] <= 10871][-1]
assert mapping['B'] == 10818
assert 'ARM64_OP_STORE, ARM64_X11, ARM64_X10, ARM64_X9' in mapping['text']
assert 'ARM64_WIDTH_16' in mapping['text']
disassembly = subprocess.check_output(
    ['/usr/bin/llvm-objdump-18', '-d', '--no-show-raw-insn', str(obj)],
    text=True, stdin=subprocess.DEVNULL)
bytecode = []
for line in disassembly.splitlines():
    m = re.match(r'\s*(\d+):', line)
    if m and 10866 <= int(m[1]) <= 10875:
        bytecode.append(line.strip())
native = subprocess.check_output(['aarch64-linux-gnu-objdump', '-dr', str(proof)],
                                 text=True, stdin=subprocess.DEVNULL)
native_excerpt = []
for line in native.splitlines():
    m = re.match(r'\s*([0-9a-f]+):\s', line)
    if m and 0x32e8 <= int(m[1], 16) <= 0x3318:
        native_excerpt.append(line.strip())
assert any(line.startswith('3318:') and 'strh' in line for line in native_excerpt)
with gzip.open(log, 'rt') as f:
    log_lines = f.read().splitlines()
stop = next(i for i, line in enumerate(log_lines) if line.startswith('10871:'))
tail = log_lines[stop:]
assert any('Processed 16777217 insn' in s for s in tail)
assert any('stack depth 440' in s for s in tail)
identity = json.loads((prior / 'result' / 'identity.json').read_text())
assert hashlib.sha256(obj.read_bytes()).hexdigest() == identity['B_sha256']
assert identity['source_commit'] == candidate['source_commit']
evidence = {
    'request': req, 'source_commit': candidate['source_commit'],
    'verification_tool_commit': candidate['verification_tool_commit'],
    'verify_b_sha256': identity['verify_b_sha256'],
    'B_sha256': identity['B_sha256'], 'B_digest': index['B_digest'],
    'indexed_key': index['key'], 'verdict': 'refused',
    'processed': 16777217, 'limit': 16777216, 'stack_bytes': 440,
    'max_states_per_insn': 60, 'total_states': 1087249, 'peak_states': 190043,
    'stopping_instruction': 10871, 'bytecode_excerpt': bytecode,
    'checker_stop': tail, 'nearest_preceding_BTF_line': mapping,
    'native_region': 'P0x3318: strh w10, [x11, w9, uxtw]',
    'native_excerpt': native_excerpt,
    'mapping_scope': 'B10871 is generated metadata/value selection within the P0x3318 halfword-store lowering region; it is not a distinct native instruction.',
    'measured_cause': 'Stock checker processing limit reached; the ordinary log does not identify the growing state dimension.',
    'action': 'Candidate saved and worktree dropped after the refusal; no production landing.',
    'saved_worktree': '/workspaces/kprog-raw/worktrees-saved/kprog-aframe116-20261205T231046Z',
    'new_generations': 0, 'new_claims': 0, 'new_ordinary_loads': 0, 'new_diagnostics': 0,
    'next_step': 'Capture state once for this exact retained B with the arm64 agenerr21 diagnostic path, keeping the indexed ordinary refusal; histogram visited instructions and register dimensions around B10871/P0x3318, bounded-copy iterators and expanded fill tails before selecting the next semantics-preserving lowering change.',
    'predecessor_processes': processes, 'background_jobs': [],
}
(raw / 'instruction-evidence.json').write_text(json.dumps(evidence, indent=2) + '\n')
receipt = Path('/workspaces/repository/kprog/results/verify-tasks/aframe117')
receipt.mkdir(parents=True, exist_ok=False)
for n in ['bsame.txt', 'claim.json', 'claim.rc', 'generation.rc', 'load-next.rc',
          'load-summary.json', 'index-add.json', 'postprocess.done', 'worktree-drop.log',
          'worktree-drop.rc', 'server-stopped', 'verdict-summary.txt', 'candidate.json']:
    shutil.copy2(prior / n, receipt / n)
for n in [req + '.json', req + '.log.gz', 'identity.json']:
    shutil.copy2(prior / 'result' / n, receipt / n)
for n in ['instruction-evidence.json', 'record.py']:
    shutil.copy2(raw / n, receipt / n)
print(json.dumps({'receipt': str(receipt), 'verdict': 'refused',
                  'processed': 16777217, 'stack_bytes': 440,
                  'stopping_instruction': 10871, 'native_region': evidence['native_region']}))
