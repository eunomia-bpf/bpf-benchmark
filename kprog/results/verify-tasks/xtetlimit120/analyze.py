"""Read the retained capture once and distinguish captured visits from run totals."""
import collections
import gzip
import hashlib
import json
import re
import struct
import subprocess
import sys
from pathlib import Path

from elftools.elf.elffile import ELFFile

RAW = Path('/workspaces/kprog-raw/xtetlimit120')
OLD = Path('/workspaces/kprog-raw/xtetlimit118')
REPO = Path('/workspaces/repository')
CAPTURE = OLD / 'diagnostic/full-state.log.gz'
BINARY = Path('/workspaces/kprog-raw/xtetlimit117/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX/trusted_x86.bpf.o')


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1048576), b''):
            h.update(chunk)
    return h.hexdigest()


def source_evidence(relative, first, last):
    p = REPO / relative
    lines = p.read_text().splitlines()
    return dict(path=relative, sha256=sha(p), first_line=first, last_line=last,
                excerpt='\n'.join(lines[first - 1:last]))


hist = json.loads((OLD / 'diagnostic/histogram.json').read_text())
regional = json.loads((OLD / 'regional-evidence.json').read_text())
counts = collections.Counter()
terminal = {}
last_b = None
first_b = None
uncompressed = 0
pattern = re.compile(rb'^(\d+): \([0-9a-f]{2}\)')
footer = re.compile(rb'^processed (\d+) insns \(limit (\d+)\) max_states_per_insn (\d+) total_states (\d+) peak_states (\d+) mark_read (\d+)')
with gzip.open(CAPTURE, 'rb') as stream:
    for line in stream:
        uncompressed += len(line)
        match = pattern.match(line)
        if match:
            last_b = int(match[1])
            if first_b is None:
                first_b = last_b
            counts[last_b] += 1
        if line.startswith(b'BPF program is too large.'):
            terminal.update(verdict='refused', reason='processed instruction limit',
                            last_logged_B=last_b)
        if line.startswith(b'verification time '):
            terminal['verification_time_usec'] = int(line.split()[2])
        if line.startswith(b'stack depth '):
            terminal['frame_bytes'] = int(line.split()[2])
        match = footer.match(line)
        if match:
            terminal.update(zip(('processed', 'limit', 'max_states_per_insn',
                                 'total_states', 'peak_states', 'mark_read'),
                                map(int, match.groups())))
assert dict(counts) == {int(k): v for k, v in hist['all_B_counts'].items()}
assert sum(counts.values()) == hist['captured_instruction_visits'] == 651472
assert uncompressed == hist['log_bytes'] == 1073741823
assert terminal['processed'] == 16777217 and terminal['last_logged_B'] == 30564
assert terminal['frame_bytes'] == 504
assert sum(s['visits'] for s in regional['sites']) == regional['region_visits']
assert sha(BINARY) == hist['B_sha256']
with BINARY.open('rb') as stream:
    elf = ELFFile(stream)
    code = elf.get_section_by_name('kprobe/trusted').data()
    instructions = []
    for index in range(30548, 30567):
        opcode, regs, offset, immediate = struct.unpack_from('<BBhi', code, index * 8)
        instructions.append(dict(B=index, opcode=hex(opcode), dst=regs & 15,
                                 src=regs >> 4, offset=offset, immediate=immediate,
                                 captured_visits=counts[index]))
    assert instructions[30564 - 30548]['opcode'] == '0x57'

report = dict(
    request='post-13aOPX', source_commit=hist['source_commit'], B_sha256=hist['B_sha256'],
    diagnostic_only=True, indexed_verdict_unchanged=True,
    diagnostic_exit=int((OLD / 'diagnostic/exit').read_text()),
    analysis_exit=int((OLD / 'diagnostic/analyze.exit').read_text()),
    terminal=terminal, first_captured_B=first_b, distinct_captured_B=len(counts),
    captured_visits=sum(counts.values()), captured_fraction=sum(counts.values()) / terminal['processed'],
    visits_outside_capture=terminal['processed'] - sum(counts.values()),
    region_visits=regional['region_visits'],
    region_fraction_of_capture=regional['region_fraction_of_capture'],
    native_categories=regional['native_categories'], generated_categories=regional['generated_categories'],
    stack_restore_plus_store_visits=regional['stack_restore_plus_store_visits'],
    majority_region_sites=regional['majority_region_sites'],
    majority_region_visits=regional['majority_region_visits'],
    majority_region_fraction=regional['majority_region_fraction'],
    full_run_per_site_counts=None,
    distribution_evidence='print_verification_stats emits aggregate counters. max_states_per_insn is the maximum states_cnt at a state-cache lookup; it is not an instruction-visit histogram. The rotating log preserves its terminal records and overwrites earlier records. Per-site processed totals cannot be recovered from these retained outputs.',
    last_logged_P='0x1d30', last_logged_instruction='r1 &= 15',
    terminal_instruction_evidence=instructions,
    checker_source_evidence=[
        source_evidence('vendor/linux-framework/kernel/bpf/verifier.c', 24744, 24766),
        source_evidence('vendor/linux-framework/kernel/bpf/verifier.c', 20733, 20734),
        source_evidence('vendor/linux-framework/kernel/bpf/verifier.c', 21224, 21232),
        source_evidence('vendor/linux-framework/kernel/bpf/log.c', 95, 110),
        source_evidence('vendor/linux-framework/kernel/bpf/log.c', 236, 246)],
    kernel_source_commit=subprocess.check_output(
        ['git', '-C', str(REPO / 'vendor/linux-framework'), 'rev-parse', 'HEAD'],
        stdin=subprocess.DEVNULL, text=True).strip(),
    inputs_sha256={str(p): sha(p) for p in [CAPTURE, OLD / 'diagnostic/histogram.json',
        OLD / 'regional-evidence.json', OLD / 'native-region-counts.tsv',
        OLD / 'native-btf-map.json', BINARY]},
    captured_B_counts={str(k): v for k, v in sorted(counts.items())})
(RAW / 'diagnostic-evidence.json').write_text(json.dumps(report, indent=2) + '\n')
print('refused; processed=16777217; last logged B30564 / P0x1d30')
print('capture=651472; region=610544; full-run per-site counts unavailable')
print('independent counts match all 1923 retained histogram entries')
