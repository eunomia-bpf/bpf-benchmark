"""Type-check diagnostics through existing headers/dependencies, preserving products."""
from pathlib import Path
import datetime
import json
import os
import subprocess

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
LINKER = ROOT / 'kprog/x86/native_lab/native_link'


def main():
    os.sched_setaffinity(0, {16, 18})
    products = [LINKER / 'target/release/native-link',
                ROOT / 'kprog/libnativeloader/build/libnative_loader.so']
    original = {p: p.read_bytes() for p in products}
    dependencies = LINKER / 'target/release/deps'
    rust = ['rustc', '--edition=2021', '--crate-name', 'native_link', '--crate-type', 'bin',
            '--emit=metadata', '-o', '/dev/null', '-L', 'dependency='+str(dependencies)]
    for name in ('anyhow', 'clap', 'iced_x86', 'object', 'serde', 'serde_json'):
        matches = list(dependencies.glob('lib'+name+'-*.rlib'))
        if len(matches) != 1:
            raise ValueError(('Ambiguous canonical Rust dependency', name, matches))
        rust += ['--extern', name+'='+str(matches[0])]
    rust.append(str(LINKER / 'src/main.rs'))
    make = ['make', '-f', str(HERE / 'Makefile'), 'cxx-syntax']
    env = dict(os.environ, CARGO_MANIFEST_DIR=str(LINKER))
    record = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'],
                                                    cwd=ROOT, text=True).strip(),
                  scope='C++ syntax-only with existing CMake flags; Rust metadata-only to /dev/null with existing release dependencies. Images and canonical products retained.',
                  commands=[])
    status = 0
    for name, command in [('cxx-dry-run', [*make, '-n']), ('cxx', make), ('rust', rust)]:
        with (HERE / (name+'.stdout')).open('w') as out, (HERE / (name+'.stderr')).open('w') as err:
            completed = subprocess.run(command, cwd=ROOT, env=env, stdout=out, stderr=err)
        record['commands'].append(dict(name=name, command=command, returncode=completed.returncode))
        if completed.returncode:
            status = completed.returncode
            break
    record['products'] = [dict(path=str(p), bytes=p.stat().st_size,
                               byte_equal=p.read_bytes()==before)
                          for p, before in original.items()]
    if any(not p['byte_equal'] for p in record['products']):
        status = 1
    record['status'] = status
    record['runtime_validation'] = 'Compiler/linker stage records and ordinary C-entry output require the post-rotate component/image rebuild and ARM Cilium diagnostic capture.'
    (HERE / 'check.json').write_text(json.dumps(record, indent=2)+'\n')
    print(json.dumps(record, indent=2))
    raise SystemExit(status)


if __name__ == '__main__':
    main()
