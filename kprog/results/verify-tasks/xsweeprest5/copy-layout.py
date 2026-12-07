import json
import pathlib
import shutil
import subprocess
import sys

root = pathlib.Path('/var/tmp/kprog-worktrees/kprog-xsweeprest4')
sys.path.insert(0, str(root / 'kprog'))
from x86 import trusted_specializer as xs
from trusted_generation import packet_bounds_compiler

scratch = pathlib.Path('/var/tmp/kprog-tmp/xsweeprest5')
raw = pathlib.Path('/workspaces/kprog-raw/xsweeprest5')
source = scratch / 'copy.c'
shutil.copyfile('/var/tmp/kprog-tmp/xsweeprest4/retained-intermediates/trusted_x86.bpf.c', source)

def run(args):
    subprocess.run(list(map(str, args)), stdin=subprocess.DEVNULL, check=True)

clang = shutil.which('clang-18')
expanded = xs.preprocess_simulator(clang, source, run, copy_tag_storage=True)
frontend = source.with_suffix('.bounds-input.bc')
run([clang, *xs.COMPILE_FLAGS, '-emit-llvm', '-c', expanded, '-o', frontend])
xs.compile_simulator_from_frontend(clang, source, source.with_suffix('.o'), run,
    frontend=frontend, bounds_compiler=packet_bounds_compiler())
run(['llc-18', '-O1', '-march=bpf', '-mcpu=v4', '-bpf-stack-size=4096',
     '-start-before=prologepilog', '-stop-after=prologepilog',
     source.with_suffix('.packed.mir'), '-o', scratch / 'copy-frame.mir'])
(raw / 'copy-layout-complete.json').write_text(json.dumps({'source_commit': '654d4e77e95e71cb901632a4107bbf3aec105ea7', 'state': 'complete'}))
