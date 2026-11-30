"""Invoke the frozen corpus from the registered-service supervisor's guest.

The guest preloads the selected transport; the one image supplies applications,
shim, loader and linker. Existing Make variables carry the runtime selection.
"""
import argparse
import os
import platform
import sys
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('app')
parser.add_argument('samples', type=int)
parser.add_argument('duration', type=int)
parser.add_argument('stats', choices=('0', '1'))
args = parser.parse_args()
arm64 = os.environ.get("RUN_TARGET_ARCH", platform.machine()) in {"arm64", "aarch64"}
arch = "arm64" if arm64 else "x86_64"
capture_dir = tempfile.mkdtemp(prefix='verified-captures-', dir=ROOT/'corpus/results')
print(f'Verified raw capture directory: {capture_dir}', flush=True)
# Verification may compile every P before startup completes. The longest
# retained controller took 17,737 s; allow six hours plus lifecycle teardown.
environment = dict(os.environ,
    BPFREJIT_CORPUS_REJIT_TIMEOUT=os.environ.get('BPFREJIT_CORPUS_REJIT_TIMEOUT', '').strip() or '21600',
    BPFREJIT_CORPUS_APP_TIMEOUT=os.environ.get('BPFREJIT_CORPUS_APP_TIMEOUT', '').strip() or '23400',
    BPFREJIT_SHIM_DIR=capture_dir,
    BPFREJIT_CORPUS_APPS=args.app,
    BPFREJIT_CORPUS_BPF_STATS=args.stats,
    BPFREJIT_SHIM_NATIVE_LOADER='post',
    BPFREJIT_NATIVE_LOADER_REQUIRE_BOUND_PROOF='1',
    BPFREJIT_SHIM_NATIVE_MANIFEST=os.environ.get('BPFREJIT_SHIM_NATIVE_MANIFEST',
        '/opt/bpf-benchmark/native-bpf/' + arch + '/' + args.app.split('/')[0] + '/manifest.json'),
    BPFREJIT_NATIVE_LINK_BINARY='/usr/local/bin/native-link',
    BPFREJIT_NATIVE_LOADER_SO='/usr/local/lib/bpfrejit/libnative_loader.so',
    KEEP_WORKDIRS='all', BPFREJIT_KEEP_ALL_WORKDIRS='1', SKIP_REJIT='norejit')
# Preserve the frozen Makefile's nine base names and forward the existing
# verified-path selector and raw capture settings through that API.
names = ('TARGET RUN_TARGET_NAME RUN_TOKEN RUN_TARGET_ARCH RUN_EXECUTOR '
    'RUN_REMOTE_PYTHON_BIN RUN_RUNTIME_PYTHON_BIN RUN_BPFTOOL_BIN RUN_NATIVE_REPOS_CSV '
    'BPFREJIT_NATIVE_LOADER_REQUIRE_BOUND_PROOF BPFREJIT_KEEP_ALL_WORKDIRS BPFREJIT_SHIM_DIR')
if arm64:
    environment.update(
        BPFREJIT_NATIVE_LINK_BINARY=str(ROOT/'kprog/x86/native_lab/native_link/target/aarch64-unknown-linux-gnu/release/native-link'),
        BPFREJIT_NATIVE_LOADER_SO=str(ROOT/'runner/build-arm64-llvmbpf/native_loader/libnative_loader.so'))
    # The enclosing Make target owns guest boot and runtime identity, as in
    # one-image-arm64; this runtime root carries neither make nor Docker.
    environment.update(SAMPLES=str(args.samples), WORKLOAD_DURATION=str(args.duration))
    command = [sys.executable, '-m', 'corpus.driver']
else:
    command = ['make', '-C', str(ROOT), '__runtime-vm-corpus',
        'PLATFORM=kvm', 'ARCH=x86', 'X86_RUNNER_RUNTIME_IMAGE=bpf-benchmark/kprog:current',
        'X86_RUNNER_RUNTIME_IMAGE_TAR=' + str(ROOT/'.cache/container-images/x86_64-runner-runtime.image.tar'),
        'RUNTIME_ENV_BASE_NAMES=' + names,
        'SAMPLES=' + str(args.samples), 'WORKLOAD_DURATION=' + str(args.duration)]
raise SystemExit(subprocess.run(command, env=environment).returncode)
