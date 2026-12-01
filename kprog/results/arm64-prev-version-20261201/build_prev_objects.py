#!/usr/bin/env python3
"""Build the native P objects of the 2026-05/06 arm64 runs with the recipe of those runs.

Recipe: vendor/bpf at bd6fae74be (identical at f5aed4c468, the tree of the June AWS runs): Makefile, native_compat.h,
app sources, vmlinux headers. The compile step is that Makefile's own object targets; its proof step is not run
(the current loader derives the proof from the staged .native.o at load time). The staging step is the current
one (merge-text.ld, write_native_manifest.py with the current native-<app> arguments).
Optional 4th argument: flags appended to that Makefile's arm64 NATIVE_ARCH_CFLAGS (-mtune=neoverse-n1 -mgeneral-regs-only
-mno-outline-atomics), e.g. -ffixed-x26, which current native-link requires of P.
Usage: build_prev_objects.py SCRATCH RECEIPT_DIR STAGE_OUT [EXTRA_ARCH_FLAGS]
"""
import hashlib, json, os, shutil, subprocess, sys, tarfile
from pathlib import Path
OLD = 'bd6fae74be'
ROOT = Path('/workspaces/repository')
EXTRA = sys.argv[4] if len(sys.argv) > 4 else ''
SCR = Path(sys.argv[1]); RECEIPT = Path(sys.argv[2]); STAGE_OUT = Path(sys.argv[3])
for d in (SCR, RECEIPT, STAGE_OUT):
    d.mkdir(parents=True, exist_ok=False)
OVL = SCR / 'ovl'; BPF = OVL / 'vendor/bpf'; OVL.mkdir()
def sh(c, **k): return subprocess.run(c, check=True, text=True, **k)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
# 1. the tree of that commit: vendor/bpf only (build input, removed after the build)
arc = subprocess.Popen(['git', 'archive', OLD, 'vendor/bpf'], cwd=ROOT, stdout=subprocess.PIPE)
with tarfile.open(fileobj=arc.stdout, mode='r|') as t: t.extractall(OVL)
assert arc.wait() == 0
(OVL / 'vendor/repos').symlink_to(ROOT / 'vendor/repos')  # tracee vmlinux.h source, as in the checkout
(OVL / 'vendor/build').mkdir(); (OVL / 'vendor/build/arm64').symlink_to(ROOT / 'vendor/build/arm64')  # eBPF objects the tetragon manifest reads
# 2. stand-in for native-link's proof step, which is not part of P (outputs are discarded)
btf = SCR / 'btf-older-than-sources'; btf.write_text(''); os.utime(btf, (0, 0))  # the vmlinux.h files of that commit are used as committed
stub = SCR / 'no-proof-link'
stub.write_text('#!/bin/sh\nwhile [ $# -gt 0 ]; do [ "$1" = --output ] && : > "$2"; shift; done\n'); stub.chmod(0o755)
sysroot = ROOT / '.cache/aarch64-sysroot'
inc = f'-I/usr/aarch64-linux-gnu/include -I{sysroot}/usr/include -I{sysroot}/usr/include/aarch64-linux-gnu'
KR = '6.15.11-061511-generic'
make = ['taskset', '-c', '12-19', 'make', '-j6', '-C', str(BPF), f'ROOT={OVL}', 'ARCH=arm64', 'GOARCH=arm64',
        f'KERNEL_RELEASE={KR}', f'VMLINUX_BTF={btf}', f'NATIVE_LINK={stub}', *([f'NATIVE_ARCH_CFLAGS=-mtune=neoverse-n1 -mgeneral-regs-only -mno-outline-atomics {EXTRA}'] if EXTRA else []), f'NATIVE_SYS_INCLUDE_FLAGS={inc}']
out = OVL / f'vendor/build/native-bpf/arm64/{KR}/native'
objs = [f'{out}/katran/{n}.native.o' for n in ('balancer', 'healthchecking_ipip', 'healthchecking', 'xdp_root')]
objs += [f'{out}/bcc/{n}.native.o' for n in ('capable', 'biosnoop', 'vfsstat', 'opensnoop', 'syscount', 'tcpconnect', 'tcplife', 'runqlat')]
objs += [f'{out}/cilium/{n}.native.o' for n in ('bpf_lxc', 'bpf_overlay', 'bpf_sock', 'bpf_host', 'bpf_wireguard', 'bpf_xdp', 'bpf_alignchecker', 'cilium_placeholders')]
objs += [f'{out}/otel/otelcol-ebpf-profiler.native.o', f'{out}/tracee/tracee.native.o']
objs += [f'{out}/tracee/lsm_support/{n}.native.o' for n in ('kprobe_check', 'lsm_check')]
with (RECEIPT / 'make-objects.log').open('w') as log:
    sh(make + objs, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
with (RECEIPT / 'make-tetragon.log').open('w') as log:
    sh(make + ['native-tetragon'], stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
# 3. staging (current layout)
nm = 'llvm-nm-18'; mt = ROOT / 'vendor/bpf/merge-text.ld'
stage = SCR / 'stage'
def put(app, files):
    d = stage / app; d.mkdir(parents=True, exist_ok=True)
    for f in files: shutil.copyfile(f, d / Path(f).name)
    for o in sorted(d.glob('*.native.o')):
        sh(['aarch64-linux-gnu-ld', '-r', '-T', str(mt), str(o), '-o', str(o) + '.merged']); os.replace(str(o) + '.merged', o)
    return d
def manifest(app, d, args, extra=()):
    sh(['python3', str(ROOT / 'vendor/bpf/write_native_manifest.py'), '--app', app, '--llvm-nm', nm, *extra, '--output', str(d / 'manifest.json'), *args])
k = put('katran', [o for o in objs if '/katran/' in o])
manifest('katran', k, sum((['--object', str(k / f'{n}.native.o')] for n in ('balancer', 'healthchecking_ipip', 'xdp_root')), []), ['--skip-prefix', 'jhash'])
b = put('bcc', [o for o in objs if '/bcc/' in o])
manifest('bcc', b, sum((['--object', str(b / f'{n}.native.o')] for n in ('capable', 'biosnoop', 'vfsstat', 'opensnoop', 'syscount', 'tcpconnect', 'tcplife', 'runqlat')), []))
c = put('cilium', [o for o in objs if '/cilium/' in o]); P = lambda n: str(c / f'{n}.native.o')
manifest('cilium', c, ['--object', P('bpf_lxc') + ',source_map_prefix=cilium_calls_0', '--object', P('bpf_overlay') + ',source_map_prefix=cilium_calls_ov',
    '--object', P('bpf_sock'), '--object', P('bpf_host') + ',source_map_prefix=cilium_calls_ho,source_map_prefix=cilium_calls_ne',
    '--object', P('bpf_host') + ',symbol=tail_drop_notify,source_xlated_len=752', '--object', P('bpf_lxc') + ',symbol=tail_drop_notify,source_xlated_len=696',
    '--object', P('bpf_wireguard') + ',source_map_prefix=cilium_calls_wi', '--object', P('bpf_xdp') + ',prog_type=6', '--object', P('cilium_placeholders')])
o = put('otelcol-ebpf-profiler', [out / 'otel/otelcol-ebpf-profiler.native.o'])
manifest('otelcol-ebpf-profiler', o, ['--object', str(o / 'otelcol-ebpf-profiler.native.o')])
t = put('tracee', [out / 'tracee/tracee.native.o', out / 'tracee/lsm_support/kprobe_check.native.o', out / 'tracee/lsm_support/lsm_check.native.o'])
manifest('tracee', t, ['--object', str(t / 'tracee.native.o'), '--object', str(t / 'kprobe_check.native.o'), '--object', str(t / 'lsm_check.native.o')])
tg = put('tetragon', sorted((out / 'tetragon').glob('*.native.o')))
manifest('tetragon', tg, sum((['--object', str(f)] for f in sorted(tg.glob('*.native.o'))), []),
         ['--dedupe-program', 'last', '--source-object-root', str(ROOT / 'vendor/build/arm64/tetragon'), '--helper-disambiguate', '174'])
# 4. deliver
rec = {'recipe_commit': OLD, 'extra_arch_flags': EXTRA, 'objects': {}}
for app in sorted(p.name for p in stage.iterdir()):
    shutil.copytree(stage / app, STAGE_OUT / app)
    for f in sorted((STAGE_OUT / app).iterdir()): rec['objects'][f'{app}/{f.name}'] = sha(f)
(RECEIPT / 'result.json').write_text(json.dumps(rec, indent=1) + '\n')
shutil.rmtree(OVL)  # the source tree extracted for the build
print(len(rec['objects']), 'files staged')
