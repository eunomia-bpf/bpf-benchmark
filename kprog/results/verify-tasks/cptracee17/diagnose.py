"""Read retained request instructions and checker states without generating or loading B."""
import gzip
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys

REPO = Path('/workspaces/repository')
RAW = Path('/workspaces/kprog-raw/cptracee14')
OUT = Path('/workspaces/kprog-raw/cptracee17')
PROGRAM = 'x86_kvm_corpus_20261201_143829_608812-post-3EJcuD'
OBJECT = RAW / 'gen-active' / PROGRAM / 'trusted_x86.bpf.o'
LOG = RAW / 'load-x86' / (PROGRAM + '.log.gz')
OUT.mkdir(parents=True, exist_ok=True)
sys.path[:0] = [str(REPO / 'kprog'), str(REPO / 'kprog/x86/micro-prog')]
spec = importlib.util.spec_from_file_location(
    'trace_interval', REPO / 'kprog/x86/micro-prog/generate_micro_sim_proofs.py')
isa = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = isa
spec.loader.exec_module(isa)
from verifier_shaping import x86_countdown_branches, x86_loop_length_bound

native, functions, _, _ = isa.parse_native_linked_program('trusted_x86', OBJECT.parent)
insns = sorted(native + [i for body in functions.values() for i in body], key=lambda i: i.addr)
index = next(n for n, i in enumerate(insns) if i.addr == 0x468e)
source_bound = x86_loop_length_bound(insns, isa=isa)(index, 'X86_R8')
branches = x86_countdown_branches(insns, isa=isa)
windows = [(125036, 125063), (125097, 125110), (127105, 127108)]
disassembly = {}
for start, end in windows:
    text = subprocess.check_output([
        'llvm-objdump-18', '-d', '--no-show-raw-insn',
        '--section=raw_tracepoint/trusted', f'--start-address={start * 8}',
        f'--stop-address={end * 8}', str(OBJECT)], text=True, stdin=subprocess.DEVNULL)
    for line in text.splitlines():
        match = re.match(r'\s*(\d+):\s*(.*)', line)
        if match:
            disassembly[match[1]] = match[2]
selected = {}
packed_state = None
summary = []
with gzip.open(LOG, 'rt') as stream:
    for line in stream:
        match = re.match(r'(\d+):', line)
        if match and int(match[1]) in {127105, 127106, 127107, 127448, 127453}:
            selected[match[1]] = line.rstrip()
        if line.startswith('127464:') and 'fp-456=16385' in line:
            packed_state = {}
            for name in ['fp-256=', 'fp-400=', 'fp-408=']:
                packed_state[name[:-1]] = line[line.index(name):].split(' fp-')[0]
        if line.startswith(('invalid access to map value', 'processed ', 'stack depth ')):
            summary.append(line.rstrip())
lookup = subprocess.run([
    'python3', '/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py',
    'lookup', str(OBJECT), str(RAW / 'request-context.json')],
    capture_output=True, text=True, stdin=subprocess.DEVNULL)
if lookup.returncode:
    raise RuntimeError(f'index lookup exit {lookup.returncode}: {lookup.stderr}')
retained = json.loads(lookup.stdout)
record = dict(
    request='post-3EJcuD', application='tracee',
    analysis_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=REPO,
                                           text=True, stdin=subprocess.DEVNULL).strip(),
    generated_source_commit='558638fe486c4352f60c8c02947267ac18a968a4',
    object=str(OBJECT), log=str(LOG), source_request_max=source_bound,
    source_loop_limit_max=source_bound - 1, source_index_max=source_bound - 2,
    bound_analysis_incoming=[],
    note='Standalone direct CFG query; the retained B supplies the instruction evidence.',
    guard_lowering=branches[0x4676], limit_lowering=branches[0x468e],
    iterator_selected='scalar8_iter' in branches[0x4692],
    disassembly=disassembly, checker=selected, packed_state=packed_state,
    checker_summary=summary,
    retained={k: retained[k] for k in ['B_digest', 'key', 'verdict', 'task', 'matching_loads']},
    first_numeric_widening='B125099: w1 += -1 after B125097..125098 packed reload',
    accepted_before=0, accepted_after=0, named_requests=1,
    generations=0, loads=0, production_changes=0)
out = OUT / 'evidence.json'
out.write_text(json.dumps(record, indent=2) + '\n')
print(f'post-3EJcuD: source request <= {source_bound}; iterator selected; retained {retained["verdict"]}')
print('B125061 packs before B125062 nonzero guard; B125099 can produce 0xffffffff')
print('Tracee named cohort: 0/1 -> 0/1; generations=0; loads=0')
print(out)
