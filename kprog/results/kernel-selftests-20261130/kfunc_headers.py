"""Complete the one generated selftest header using registered-function BTF.

The stock kernel source has no bpf_kfunc declaration tags, while its bpftool
only emits prototypes for those tags. Preserve the stock test sources and
obtain each declaration's exact type from this kernel's BTF instead.
"""
import json
from pathlib import Path
import re
import subprocess
import sys

root = Path('/workspaces/repository')
base = Path('/workspaces/.agent-state/kprog-ck')
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
pattern = re.compile(r'BTF_ID_FLAGS\(\s*func\s*,\s*([A-Za-z_][A-Za-z_0-9]*)([^)]*)\)')
found = {}
implicit = set()
for directory in ('kernel', 'net', 'mm', 'fs', 'lib', 'drivers'):
    for path in sorted((root / 'vendor/linux-framework' / directory).rglob('*.c')):
        for name, flags in pattern.findall(path.read_text()):
            found.setdefault(name, []).append(str(path.relative_to(root)))
            if 'KF_IMPLICIT_ARGS' in flags:
                implicit.add(name)
command = [str(base / 'kernel-selftests-x86/kfunc-declarations'), str(base / 'build-x86/vmlinux')]
result = subprocess.run(command, input='\n'.join(name + ('\t1' if name in implicit else '\t0') for name in sorted(found)) + '\n', text=True, capture_output=True)
(out / 'kfunc-emitter.stderr').write_text(result.stderr)
result.check_returncode()
header = base / 'kernel-selftests-x86/tools/include/vmlinux.h'
original = header.read_text()
marker = '\n/* Registered kfunc declarations from this kernel BTF. */\n'
if marker in original:
    original = original.split(marker)[0] + '\n#endif /* __VMLINUX_H__ */\n'
tail = '\n#endif /* __VMLINUX_H__ */\n' if original.endswith('\n#endif /* __VMLINUX_H__ */\n') else '\n#endif /* __VMLINUX_H__ */'
# bpftool currently closes its root guard with an unlabeled #endif.
if not original.endswith(tail):
    tail = '\n#endif\n'
if not original.endswith(tail):
    raise ValueError('Unexpected generated vmlinux.h closing guard')
updated = original[:-len(tail)] + marker + '#ifndef BPF_NO_KFUNC_PROTOTYPES\n' + result.stdout + '#endif\n\n#endif /* __VMLINUX_H__ */\n'
header.write_text(updated)
record = dict(command=command, registrations=found, implicit_aux_functions=sorted(implicit),
    emitted_declarations=result.stdout.count(' __weak __ksym;'),
    header_bytes=len(updated.encode()),
    scope='Generated selftest header only; no kernel, bpftool or selftest source change. Missing declarations still fail compilation.')
(out / 'kfunc-header.json').write_text(json.dumps(record, indent=2) + '\n')
print(record['emitted_declarations'], 'registered-function BTF declarations')
