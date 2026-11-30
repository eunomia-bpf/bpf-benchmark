"""Catch installing I(P) after B passes instead of installing the submitted P.

Use the real service, specializer, verifier, native loader and TEST_RUN client.
The enclosing Make target selects the canonical kernel and runtime fixture.
"""
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile

ROOT = Path('/workspaces/repository')
BASE = Path('/workspaces/.agent-state/kprog-ck')
out = Path(sys.argv[1])
native = Path(sys.argv[2]) if len(sys.argv) > 2 else BASE / 'verified-loader/trusted-native.o'
if len(sys.argv) > 2:
    # Embedded frontend IR uses the linker's established packaged compiler path.
    # The fixture guest overlays /opt and references the one existing compiler.
    compiler = Path('/opt/bpf-benchmark/native-bpf/x86_64/kprog-perf-context-lto')
    compiler.parent.mkdir(parents=True, exist_ok=True)
    compiler.symlink_to(ROOT / 'vendor/build/native-bpf/x86/stage/kprog-perf-context-lto')
cases = []
for kind in ('xdp', 'tc'):
    case = out / kind
    case.mkdir()
    command = [sys.executable, str(ROOT / 'kprog/trusted_service.py'), '--arch', '1',
               '--endpoint', '/sys/kernel/debug/bpf_x86_native_lab/specializer',
               '--module', str(BASE / 'verified-module/bpf_x86_native_lab.ko'),
               '--state', str(case / 'state'), '--results', str(case / 'service.tar.gz'),
               '--native-link', str(ROOT / 'kprog/x86/native_lab/native_link/target/release/native-link'),
               '--loader', str(BASE / 'verified-loader/trusted-native-loader'),
               '--execution-mode', 'checked-sim-c', '--run',
               str(BASE / 'verified-loader/trusted-service-client'),
               str(native), kind]
    result = subprocess.run(command, text=True, capture_output=True,
                            env=dict(os.environ, CLANG=str(ROOT / 'kprog/stock-path/bin/clang'),
                                     BPFREJIT_NATIVE_LINK_BINARY=str(ROOT / 'kprog/x86/native_lab/native_link/target/release/native-link')))
    (case / 'stdout').write_text(result.stdout)
    (case / 'stderr').write_text(result.stderr)
    row = dict(kind=kind, command=command, returncode=result.returncode)
    cases.append(row)
    (out / 'cases.json').write_text(json.dumps(cases, indent=2) + '\n')
    result.check_returncode()
    with tarfile.open(case / 'service.tar.gz') as service:
        receipts = [json.loads(line) for line in service.extractfile(
            'service/requests/requests.jsonl').read().decode().splitlines()]
        if len(receipts) != 1:
            raise AssertionError(('Expected one actual kernel submission', receipts))
        receipt = receipts[0]
        if receipt['status'] != 0 or not receipt['b_generated'] or not receipt['b_stock_passed']:
            raise AssertionError(('B must actually pass the stock verifier', receipt))
        if receipt['phase'] != 'load-direct':
            raise AssertionError(('Install submitted P after verification, not I(P)', receipt))
        member = f"service/requests/{receipt['request_id']}.success.tar.gz"
        with tarfile.open(fileobj=io.BytesIO(service.extractfile(member).read())) as request:
            names = request.getnames()
            if any('checked-simulator.native' in name for name in names):
                raise AssertionError('The service must not compile a native simulator for execution')
            verdict = json.load(request.extractfile('request/checked-simulator-verification.json'))
            if verdict['phase'] != 'verify' or verdict['status'] != 0:
                raise AssertionError(('Missing real verifier verdict', verdict))
            if request.extractfile('request/kernel.entry').read().decode() != 'trusted_entry':
                raise AssertionError('The request entry must remain original P')
    row.update(receipt=receipt, verifier_verdict=verdict,
               assertion='Client executed native P with BPF_PROG_TEST_RUN and required retval=2')
    (out / 'cases.json').write_text(json.dumps(cases, indent=2) + '\n')
    print(json.dumps(row), flush=True)
