#!/usr/bin/env python3
"""Build May/June arm64 application logic with root i's P recipe, in the sole source tree."""
import hashlib, json, os, shutil, subprocess
from pathlib import Path

REPO = Path('/workspaces/repository')
OUT = REPO / 'kprog/results/arm64-root-i-prev2-20261202'
SCR = Path('/var/tmp/kprog-tmp/rootiprev2')
OLD = 'bd6fae74be'
RECIPE = '5aac302f8b'
APPS = ['cilium', 'katran', 'otelcol-ebpf-profiler', 'tetragon']
HISTORICAL = ['otel/support/ebpf/tracemgmt.h', 'tetragon/bpf/process/generic_calls.h',
              'tetragon/bpf/process/regs.h']

def run(args, **kw):
    return subprocess.run(args, check=True, stdin=subprocess.DEVNULL, **kw)

def sha(p):
    with Path(p).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def main():
    # P sources in the checkout equal the root-i recipe, including its ABI headers.
    run(['git', 'diff', '--quiet', RECIPE, '--', 'vendor/bpf'], cwd=REPO)
    SCR.mkdir(parents=True, exist_ok=False)
    roots = []
    for n in HISTORICAL:
        p = SCR / Path(n).name
        p.write_bytes(subprocess.check_output(['git', 'show', f'{OLD}:vendor/bpf/{n}'], cwd=REPO))
        roots.append({'type': 'file', 'name': str(REPO / 'vendor/bpf' / n),
                      'external-contents': str(p)})
    overlay = SCR / 'historical.json'
    overlay.write_text(json.dumps({'version': 0, 'use-external-names': False, 'roots': roots}))
    arch = '-march=armv8-a+lse -mtune=neoverse-n1 -mgeneral-regs-only -mno-outline-atomics -ffixed-x26'
    cmd = ['taskset', '-c', '16-19', 'make', '-j2', '-C', str(REPO / 'vendor/bpf'),
           'ARCH=arm64', 'KERNEL_RELEASE=7.0.0-rc2+', f'BUILD={SCR}/build',
           f'NATIVE_ARCH_CFLAGS={arch} -ivfsoverlay {overlay}',
           'VMLINUX_BTF=/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux',
           '-o', 'targets/arm64/7.0.0-rc2+/vmlinux.h',
           '-o', 'tetragon/bpf/include/vmlinux_generated_arm64.h',
           'native-katran', 'native-cilium', 'native-otel', 'native-tetragon']
    (OUT / 'build-command.json').write_text(json.dumps(cmd, indent=2) + '\n')
    (OUT / 'source-inputs.json').write_text(json.dumps({
        'historical_commit': OLD, 'recipe_commit': RECIPE,
        'historical_headers': {n: sha(SCR / Path(n).name) for n in HISTORICAL},
        'recipe_tree': subprocess.check_output(['git', 'rev-parse', f'{RECIPE}:vendor/bpf'], cwd=REPO, text=True).strip(),
        'arm64_btf_sha256': sha('/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux'),
    }, indent=2) + '\n')
    with (OUT / 'build.log').open('w') as log:
        run(cmd, stdout=log, stderr=subprocess.STDOUT)
    stage = SCR / 'build/arm64/stage'
    hashes = {str(p.relative_to(stage)): sha(p) for app in APPS
              for p in sorted((stage / app).iterdir()) if p.is_file()}
    (OUT / 'built.sha256').write_text(''.join(f'{h}  {n}\n' for n, h in hashes.items()))
    print('Built', len(hashes), 'files', flush=True)

if __name__ == '__main__':
    main()
