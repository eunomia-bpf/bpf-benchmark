#!/usr/bin/env python3
"""Offline link check: run the guest root's native-link (arm64 binary under qemu-aarch64-static) in the loader's two steps
(--mode proof on the staged .native.o, then --mode kernel with a link plan) for every object of a manifest.
Link plan (stand-in for the guest companion): helpers = the loader's kSupportedHelpers names + canonical names + the arm64
offsets of native_loader_link_schema.hpp (fake addresses), __native_prog_type = 1; maps = every undefined non-helper symbol
of the proof object (fake addresses); no lookup/update sites, no const values.
Usage: link_check.py ROOT SCRATCH OUT.tsv APP...   (ROOT/artifacts/user/native-bpf/arm64/<app>/manifest.json)"""
import json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT, SCR, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]); APPS = sys.argv[4:]
SRC = Path('/workspaces/repository/kprog/libnativeloader/src/native_loader.cpp').read_text()
body = SRC[SRC.index('constexpr SupportedHelper kSupportedHelpers[]'):]
body = body[:body.index('};')]
HELPERS = re.findall(r'"(\w+)"\}', body)
OFFS = {'__native_prog_type': 1, '__native_arm64_thread_info_cpu_offset': 0x1000, '__native_arm64_bpf_map_max_entries_offset': 24,
        '__native_arm64_bpf_array_ptrs_offset': 0x110, '__native_arm64_bpf_prog_bpf_func_offset': 0x30, '__native_arm64_tail_call_offset': 28}
LINK = ROOT / 'usr/local/bin/native-link'
def run(argv):
    p = subprocess.run(['taskset', '-c', '12-19', 'qemu-aarch64-static', '-L', str(ROOT), str(LINK), *argv], capture_output=True, text=True)
    return p.returncode, p.stderr.strip().splitlines()
def one(job):
    app, o = job; d = SCR / app / o['native_object']; d.mkdir(parents=True, exist_ok=True)
    src = ROOT / 'artifacts/user/native-bpf/arm64' / app / o['native_object']; sym = o['symbol']
    rc, err = run(['--input', str(src), '--symbol', sym, '--output', str(d / 'p.proof.o'), '--mode', 'proof'])
    if rc: return (app, o['native_object'], sym, rc, '-', 0, err[-1] if err else '')
    und = [l.split()[-1] for l in subprocess.run(['llvm-readelf-18', '-sW', str(d / 'p.proof.o')], capture_output=True, text=True).stdout.splitlines() if ' UND ' in l and len(l.split()) >= 8]
    helpers = {h: 0xffff800010000000 + 0x40 * i for i, h in enumerate(HELPERS)}; helpers.update(OFFS)
    maps = {u: 0xffff000020000000 + 0x1000 * i for i, u in enumerate(u for u in und if u not in helpers)}
    plan = dict(version=1, helpers=[dict(name=k, addr=v) for k, v in helpers.items()], maps=[dict(name=k, addr=v) for k, v in maps.items()],
                lookup_sites=[], lookup_maps=[], update_sites=[], const_values=[])
    (d / 'plan.json').write_text(json.dumps(plan))
    rc, err = run(['--input', str(d / 'p.proof.o'), '--symbol', sym, '--mode', 'kernel', '--output', str(d / 'p.blob.bin'), '--output-relocs', str(d / 'p.relocs.bin'),
                   '--output-map-patches', str(d / 'p.map-patches.tsv'), '--output-abi', str(d / 'p.abi.tsv'), '--link-plan', str(d / 'plan.json')])
    size = (d / 'p.blob.bin').stat().st_size if rc == 0 else 0
    return (app, o['native_object'], sym, 0, rc, size, err[-1] if rc and err else '')
jobs = [(a, o) for a in APPS for o in json.loads((ROOT / 'artifacts/user/native-bpf/arm64' / a / 'manifest.json').read_text())['objects']]
with ThreadPoolExecutor(4) as ex: rows = list(ex.map(one, jobs))
OUT.write_text('app\tobject\tsymbol\tproof_rc\tkernel_rc\tblob_bytes\tlast_stderr_line\n' + ''.join('\t'.join(map(str, r)) + '\n' for r in rows))
print(sum(1 for r in rows if r[3] == 0 and r[4] == 0), 'of', len(rows), 'link in both modes')
