"""Reuse the existing provenance oracle to catch lost saved pointer facts.

This checks all tags, direct/aliased reloads, overlapping writes, and released
slots. It does not stand in for a stock-verifier verdict on the map-backed B.
"""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path('/workspaces/repository')
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=False)
build = Path('/var/tmp/kprog-tmp/perf/sparse-stack-cache')
build.mkdir(parents=True, exist_ok=True)
commands, observations = [], {}

def run(command):
    result = subprocess.run(list(map(str, command)), text=True, capture_output=True)
    commands.append(dict(command=list(map(str, command)), returncode=result.returncode,
                         stdout=result.stdout, stderr=result.stderr))
    (out / 'commands.json').write_text(json.dumps(commands, indent=2) + '\n')
    result.check_returncode()
    return result.stdout

for name, words in [('full', range(8)), ('sparse', [1, 5])]:
    run(['clang-18', '-O3', '-fsanitize=undefined', '-fno-sanitize-recover=all',
         '-fno-sanitize-link-runtime', '-mno-red-zone',
         '-I' + str(ROOT / 'vendor/libbpf/src'),
         '-I' + str(ROOT / 'vendor/libbpf/include/uapi'),
         '-DX86_SIM_STACK_VALUE_WORDS(M)=' + ' '.join(f'M({i})' for i in words),
         ROOT / 'kprog/results/sparse-stack-cache-20261119/oracle.c', '-lubsan',
         '-o', build / 'oracle'])
    observations[name] = json.loads(run([build / 'oracle']))
if observations['full'] != observations['sparse']:
    raise AssertionError(observations)
header = ROOT / 'kprog/x86/x86_sim_local_bpf.h'
(out / 'result.json').write_text(json.dumps(dict(
    observations=observations, header_sha256=hashlib.sha256(header.read_bytes()).hexdigest(),
    scope='Existing host C oracle only; B generation, stock acceptance and application coverage remain pending.'), indent=2) + '\n')
print(json.dumps(observations))
