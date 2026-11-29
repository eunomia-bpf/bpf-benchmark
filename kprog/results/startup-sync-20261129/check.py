"""Check the common load-scope repair while preserving the active image/base."""
from pathlib import Path
import datetime
import json
import os
import subprocess

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent


def main():
    os.sched_setaffinity(0, {16, 18})
    product = ROOT / 'bpfopt/shim/libbpfrejit_shim.so'
    original = product.read_bytes() if product.exists() else None
    common = ['make', '-C', str(ROOT / 'bpfopt/shim'), '-B', '/dev/null',
              'SHIM_SO=/dev/null', 'CC=gcc -fsyntax-only']
    record = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'],
                                                    cwd=ROOT, text=True).strip(),
                  scope='Component syntax check; existing Make recipe, syntax-only compiler and /dev/null target. Canonical image/base products stay in place.',
                  commands=[])
    status = 0
    for name, command in [('dry-run', [*common, '-n']), ('syntax', common)]:
        with (HERE / (name+'.stdout')).open('w') as out, (HERE / (name+'.stderr')).open('w') as err:
            result = subprocess.run(command, cwd=ROOT, stdout=out, stderr=err)
        record['commands'].append(dict(name=name, command=command, returncode=result.returncode))
        if result.returncode:
            status = result.returncode
            break
    current = product.read_bytes() if product.exists() else None
    record['canonical_shim_present'] = original is not None
    record['canonical_shim_byte_equal'] = current == original
    record['canonical_shim_bytes'] = len(current) if current is not None else 0
    if current != original:
        status = 1
    record['status'] = status
    record['functional_validation'] = 'Tetragon policy capture on the refreshed image remains next after coordinator rotate; syntax evidence establishes compilation only.'
    (HERE / 'check.json').write_text(json.dumps(record, indent=2)+'\n')
    print(json.dumps(record, indent=2))
    raise SystemExit(status)


if __name__ == '__main__':
    main()
