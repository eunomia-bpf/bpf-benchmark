"""Package the loader-owned service in the existing native component stage.

No runner, image definition or P compiler setting changes. The frozen image
already copies this component stage; these files are compiler/service inputs.
"""
import filecmp
import json
from pathlib import Path
import shutil
import sys
import elftools

root, stage = [Path(value) for value in sys.argv[1:3]]
arch = sys.argv[3]
bounds_compiler = Path(sys.argv[4])
paths = set()
for pattern in ('kprog/*.py','kprog/x86/*.py','kprog/x86/*.h','kprog/x86/micro-prog/*.py',
                'kprog/x86/micro-prog/*.h','kprog/arm64/*.py','kprog/arm64/*.h',
                'kprog/arm64/micro-prog/*.py','kprog/arm64/micro-prog/*.h',
                'kprog/formal/generated/*.h','kprog/formal/c/*.h',
                'vendor/libbpf/src/*.h','vendor/libbpf/include/**/*.h'):
    paths.update(p for p in root.glob(pattern) if p.is_file())
paths.update(root/p for p in ('kprog/stock-path/bin/clang',
    'kprog/stock-path/include/stock_native_input.h',
    'kprog/libnativeloader/src/native_loader.cpp','kprog/x86/packet_bounds_ir.cpp',
    'kinsn/module/include/native_lab_input.h','kinsn/module/include/native_lab_trusted_wire.h'))
crate = root/'kprog/x86/native_lab/native_link'
paths.update(p for p in crate.glob('src/**/*.rs') if p.is_file())
paths.update(crate/n for n in ('Cargo.toml','Cargo.lock'))
manifest = []
def copy(source, relative):
    target = stage/relative
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
    if not filecmp.cmp(source,target,shallow=False):
        raise RuntimeError('Service component copy differs: '+str(relative))
    manifest.append(str(relative))
for source in sorted(paths):
    copy(source, source.relative_to(root))
copy(bounds_compiler, Path('packet-bounds'))
# The frozen runtime installs Clang but not its separate MIR backend tool.
if arch == 'x86':
    copy(Path(shutil.which('llc-18')), Path('llc-18'))
package = Path(elftools.__file__).parent
for source in sorted(package.rglob('*.py')):
    copy(source, Path('elftools')/source.relative_to(package))
# Retire the superseded compiler bundle's redundant executable, if present.
# The canonical component loader products remain in their existing locations.
stale = stage/'trusted-native-loader'
if stale.exists():
    stale.unlink()
    with (stage/'cleanup.log').open('a') as log:
        log.write('Removed superseded capsule-worker executable: trusted-native-loader\n')
(stage/'files.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Native post service component:',stage,'files',len(manifest))
