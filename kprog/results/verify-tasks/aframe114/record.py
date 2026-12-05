from pathlib import Path
import datetime
import gzip
import hashlib
import json
import re
import shutil
import struct
import subprocess
from elftools.elf.elffile import ELFFile

raw = Path('/workspaces/kprog-raw/aframe114')
prior = Path('/workspaces/kprog-raw/aframe113')
req = 'arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY'
obj = prior / 'gen-combined' / req / 'trusted_arm64.bpf.o'
proof = obj.with_name('trusted_arm64.proof.o')
log = prior / 'result' / (req + '.log.gz')
candidate = json.loads((prior / 'candidate.json').read_text())
index = json.loads((prior / 'index-add.json').read_text())
assert index['added'] and index['verdict'] == 'refused'
assert (prior / 'worktree-drop.rc').read_text().strip() == '0'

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

disassembly = subprocess.check_output(
    ['/usr/bin/llvm-objdump-18', '-d', '--no-show-raw-insn', str(obj)], text=True)
bytecode = []
for line in disassembly.splitlines():
    m = re.match(r'\s*(\d+):', line)
    if m and 13813 <= int(m[1]) <= 13822:
        bytecode.append(line.strip())
native = subprocess.check_output(['aarch64-linux-gnu-objdump', '-dr', str(proof)], text=True)
native_excerpt = []
for line in native.splitlines():
    m = re.match(r'\s*([0-9a-f]+):\s', line)
    if m and 0x1b7c <= int(m[1], 16) <= 0x1b94:
        native_excerpt.append(line.strip())
with gzip.open(log, 'rt') as f:
    log_lines = f.read().splitlines()
stop = next(i for i, line in enumerate(log_lines) if line.startswith('13819:'))
tail = log_lines[stop:]
assert any('Processed 16777217 insn' in s for s in tail)
assert any('stack depth 440' in s for s in tail)
mapping = [r for r in line_records if r['B'] <= 13819][-1]
assert mapping['B'] == 13807 and 'ARM64_OP_LOAD, ARM64_X8, ARM64_X13' in mapping['text']
identity = json.loads((prior / 'result' / 'identity.json').read_text())
assert hashlib.sha256(obj.read_bytes()).hexdigest() == identity['B_sha256']
evidence = {
    'request': req, 'source_commit': candidate['source_commit'],
    'verification_commit': candidate['source_commit'],
    'verify_b_sha256': identity['verify_b_sha256'],
    'B_sha256': identity['B_sha256'], 'B_digest': index['B_digest'],
    'indexed_key': index['key'], 'verdict': 'refused',
    'processed': 16777217, 'limit': 16777216, 'stack_bytes': 440,
    'stopping_instruction': 13819, 'bytecode_excerpt': bytecode,
    'checker_stop': tail, 'nearest_preceding_BTF_line': mapping,
    'native_region': 'P0x1b84: ldr x8, [x13]',
    'native_excerpt': native_excerpt,
    'mapping_scope': 'B13819 is generated tag dispatch within the P0x1b84 pointer-load lowering region; it is not a distinct native instruction.',
    'measured_cause': 'Stock checker processing limit reached; the ordinary log does not identify the growing state dimension.',
    'new_generations': 0, 'new_ordinary_loads': 0, 'new_diagnostics': 0,
    'next_step': 'Capture state once for this exact retained B with the arm64 agenerr21 diagnostic path, keeping the indexed ordinary refusal; histogram the visited instructions and register dimensions around B13819/P0x1b84 and the bounded-copy iterator regions before selecting a semantics-preserving compiler change.',
    'background_jobs': [],
}
(raw / 'instruction-evidence.json').write_text(json.dumps(evidence, indent=2) + '\n')
receipt = Path('/workspaces/repository/kprog/results/verify-tasks/aframe114')
receipt.mkdir(parents=True, exist_ok=False)
for n in ['bsame.txt', 'claim.json', 'claim.rc', 'generation.rc', 'load-next.rc',
          'load-summary.json', 'index-add.json', 'worktree-drop.log',
          'worktree-drop.rc', 'server-stopped', 'verdict-summary.txt', 'candidate.json']:
    shutil.copy2(prior / n, receipt / n)
for n in [req + '.json', req + '.log.gz', 'identity.json']:
    shutil.copy2(prior / 'result' / n, receipt / n)
shutil.copy2(raw / 'instruction-evidence.json', receipt / 'instruction-evidence.json')
shutil.copy2(__file__, receipt / 'record.py')
print(json.dumps({'receipt': str(receipt), 'verdict': evidence['verdict'],
                  'processed': evidence['processed'], 'stack_bytes': 440,
                  'native_region': evidence['native_region']}))
