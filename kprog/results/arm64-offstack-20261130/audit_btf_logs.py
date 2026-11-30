"""Search retained guest/entry log surfaces; absent console capture stays unknown."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

raw = Path('/workspaces/kprog-raw')
boot = raw/'perf/arm64-offstack-20261130/spark-boot-20261130'
output = Path(sys.argv[1])
output.mkdir(parents=True, exist_ok=True)
sha = lambda data: hashlib.sha256(data).hexdigest()
inputs, mismatches = [], []
for row in (boot/'SHA256SUMS').read_text().splitlines():
    expected, name = row.split(None, 1)
    path = boot/name
    assert path.resolve().is_relative_to(boot.resolve())
    actual = sha(path.read_bytes())
    inputs.append(dict(path=name, expected=expected, actual=actual, equal=actual==expected))
    if actual != expected:
        mismatches.append(name)
assert not set(mismatches)-{'./SHA256SUMS'}

def scan(paths):
    result = []
    for path in sorted(set(paths)):
        data = path.read_bytes()
        lines = data.decode(errors='replace').splitlines()
        matches = [dict(line=i+1, text=line) for i,line in enumerate(lines)
                   if 'Invalid name' in line or 'BPF: [126272]' in line]
        result.append(dict(path=str(path), bytes=len(data), sha256=sha(data),
            matches=matches, console_discard_mentioned=b'console,path=/dev/null' in data))
    return result
x86_paths = list((raw/'one-image-runs').rglob('*.log'))
x86_paths += list((raw/'perf/verification-queue-20261130').glob('*.log'))
x86 = scan(x86_paths)
arm = {}
for number in range(5,13):
    root = raw/f'arm64-spark-run{number}'
    paths = [*root.glob('*/logs/*.log'), *root.glob('*/progress.log')]
    arm[str(number)] = dict(root=str(root), root_exists=root.exists(), files=scan(paths))
spark0520 = scan((raw/'perf/arm64-offstack-20261130/spark-0520').glob('*/logs/*.log'))
qemu_console = []
for path in Path('/proc').glob('[0-9]*/cmdline'):
    try:
        args = path.read_bytes().split(b'\0')
    except (FileNotFoundError, ProcessLookupError, PermissionError):
        continue
    if args and b'qemu-system-x86' in args[0]:
        qemu_console += [dict(pid=int(path.parent.name),console=arg.decode(errors='replace'))
                         for arg in args if b'id=console' in arg]
report = dict(at=datetime.now(timezone.utc).isoformat(), order='COORDINATOR2026-11-30T09:18Z',
    spark_inventory=dict(manifest_sha256=sha((boot/'SHA256SUMS').read_bytes()),
        entries=len(inputs), matched=sum(r['equal'] for r in inputs),
        mismatches=mismatches, inputs=inputs,
        note='SHA256SUMS includes a self-entry from before its final write; all non-self content hashes must match.'),
    x86_logs=x86, arm_runs=arm, spark0520_logs=spark0520, running_x86_console=qemu_console,
    limits=['No Invalid name in retained stdout does not prove absence from uncaptured kernel console.',
        'Current x86 frozen entry discards kernel serial console to /dev/null; only retained log surfaces can be searched.',
        'No run12 raw directory provided locally; run5-11 output absence cannot establish run12 or identical Image.run12 boot identity.'])
(output/'btf-log-and-input-audit.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(dict(inventory_entries=len(inputs),inventory_mismatches=mismatches,
    x86_files=len(x86), x86_match_files=sum(bool(r['matches']) for r in x86),
    spark0520_matches=[r for r in spark0520 if r['matches']],
    arm_runs={n:dict(files=len(r['files']),matches=sum(bool(f['matches']) for f in r['files']),
                    root_exists=r['root_exists']) for n,r in arm.items()},
    running_x86_console=qemu_console),indent=2))
