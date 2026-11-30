"""Generate today's B for the same captured ARM P inputs, without executing it."""
import argparse
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import traceback

ROOT = Path('/workspaces/repository')
CAPTURE = ROOT / 'kprog/results/arm64-checked-corpus-20261127/guest-20261127T181144Z'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    sys.path.insert(0, str(ROOT / 'kprog'))
    from trusted_service import adapter
    worker = adapter(2)
    os.environ['CLANG'] = str(ROOT / 'kprog/stock-path/bin/clang')
    # Match the ARM compiler broker: host Python's MULTIARCH is x86_64.
    os.environ['KPROG_ARM64_SYSROOT'] = str(ROOT / '.cache/qemu-arm64-root')
    spec = importlib.util.spec_from_file_location('archived_service_reader',
        ROOT / 'kprog/results/verified-load-failures-20261129/review.py')
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    raw = reader.outer_files(CAPTURE)
    services = [data for name, data in raw.items() if name.endswith('/service.tar.gz')]
    if len(services) != 1:
        raise ValueError('Expected one captured service archive')
    rows = []
    revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    with tarfile.open(fileobj=io.BytesIO(services[0]), mode='r|gz') as service:
        for member in service:
            match = re.search(r'/requests/(4|13)\.(?:success|failure)\.tar\.gz$', member.name)
            if not match:
                continue
            request_id = int(match[1])
            with tarfile.open(fileobj=io.BytesIO(service.extractfile(member).read())) as request:
                native = request.extractfile('request/kernel.native.o').read()
                symbol = request.extractfile('request/kernel.entry').read().decode()
                metadata = json.load(request.extractfile('request/generation.metadata.json'))
            # Use the one ARM target's actual BTF, never the x86 host's BTF.
            metadata['kernel_btf'] = '/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux'
            case = args.output / str(request_id)
            case.mkdir()
            (case / 'input-metadata.json').write_text(json.dumps(metadata, indent=2)+'\n')
            row = dict(request_id=request_id, symbol=symbol, request_member=member.name,
                       capture=str(CAPTURE.relative_to(ROOT)), source_revision=revision,
                       scope='Current common B generation for captured P; no native-simulator compile, verifier verdict, guest or performance result')
            try:
                artifacts = worker.specialize(native, symbol, metadata, case / 'generated',
                    ROOT / 'kprog/x86/native_lab/native_link/target/release/native-link')
                row.update(status='generated', artifacts=artifacts)
            except Exception as error:
                row.update(status='failed', error=str(error), traceback=traceback.format_exc())
            rows.append(row)
            (args.output / 'outcomes.json').write_text(json.dumps(rows, indent=2)+'\n')
            print(json.dumps({k: row[k] for k in ('request_id', 'symbol', 'status')}), flush=True)
    if {r['request_id'] for r in rows} != {4, 13}:
        raise ValueError('A captured input was not replayed')
    if any(r['status'] != 'generated' for r in rows):
        raise RuntimeError('Current B generation failed; see retained outcomes and command logs')


if __name__ == '__main__':
    main()
