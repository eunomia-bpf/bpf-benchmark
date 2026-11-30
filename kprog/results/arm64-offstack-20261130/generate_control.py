"""Generate ARM B for the bounded stack fixture, using the canonical ARM BTF."""
import json
import os
from pathlib import Path
import subprocess
import sys
root = Path('/workspaces/repository')
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=False)
sys.path.insert(0, str(root / 'kprog'))
from trusted_service import adapter
os.environ['CLANG'] = str(root / 'kprog/stock-path/bin/clang')
os.environ['KPROG_ARM64_SYSROOT'] = str(root / '.cache/qemu-arm64-root')
os.environ['KPROG_KERNEL_BTF'] = '/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux'
native = Path('/workspaces/.agent-state/kprog-ck/verified-compiler/arm64/stack-control.native.o')
artifacts = adapter(2).specialize(native.read_bytes(), 'trusted_entry',
    dict(prog_type=6, section='xdp', maps=[]), out / 'generated',
    root / 'kprog/x86/native_lab/native_link/target/release/native-link')
for name, command in [
    ('sections', ['llvm-readelf-18', '-SW', artifacts['simulator_object']]),
    ('disassembly', ['llvm-objdump-18', '-d', artifacts['simulator_object']])]:
    result = subprocess.run(command, capture_output=True, text=True)
    (out / (name + '.stdout')).write_text(result.stdout)
    (out / (name + '.stderr')).write_text(result.stderr)
    result.check_returncode()
(out / 'result.json').write_text(json.dumps(dict(artifacts=artifacts,
    scope='Offline ARM B generation only; Spark KVM stock verdict and native execution remain separate.'), indent=2)+'\n')
