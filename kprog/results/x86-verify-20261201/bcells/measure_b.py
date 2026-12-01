import sys, json, shutil, subprocess, re
from pathlib import Path
sys.path.insert(0, '/workspaces/repository/kprog/x86')
import trusted_specializer as ts
req, out, compile_ = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3] == '1'
gen = ts.gen
art = json.loads((req/'generated/artifacts.json').read_text())
meta = json.loads((req/'metadata.json').read_text())
out.mkdir(parents=True, exist_ok=True)
shutil.copy(req/'generated/trusted_x86.proof.o', out/'trusted_x86.proof.o')
name = 'trusted_x86'
ins, fns, exit_addr, rodata = gen.parse_native_linked_program(name, out)
kind = ts.context_kind(meta['prog_type'])
fa = json.loads((req/'generated/kernel-functions.json').read_text())
text = gen.render_program(name, ins, fns, kind=kind, exit_addr=exit_addr, rodata16=rodata, program_section=re.search(r'SEC\("([^"]*)"\)',(req/'generated/trusted_x86.bpf.c').read_text()).group(1),
    trusted_map_bindings=[dict(native_symbol=m['name'], value_offset=m.get('value_offset')) for m in meta['maps']], kernel_functions=fa)
text = text.replace('#include "../x86_sim_local_bpf.h"', '#include "/workspaces/repository/kprog/x86/x86_sim_local_bpf.h"')
src = out/'trusted_x86.bpf.c'; src.write_text(text)
cells = re.search(r'#define X86_SIM_STACK_VALUE_WORDS\(M\) (.*)', text).group(1).count('M(')
old = re.search(r'#define X86_SIM_STACK_VALUE_WORDS\(M\) (.*)', (req/'generated/trusted_x86.bpf.c').read_text()).group(1).count('M(')
frame = ''
if compile_:
    def run(c):
        subprocess.run([str(x) for x in c], check=True, capture_output=True)
    ts.compile_simulator('/workspaces/repository/kprog/stock-path/bin/clang', src, out/'trusted_x86.bpf.o', run,
        bounds_compiler='/workspaces/.agent-state/kprog-ck/verified-compiler/packet-bounds')
    d = subprocess.run(['llvm-objdump-18','-d',str(out/'trusted_x86.bpf.o')],capture_output=True,text=True).stdout
    frame = max([int(x) for x in re.findall(r'r10 - (\d+)', d)] or [0])
    for f in out.glob('*.mir'): f.unlink()
    for f in out.glob('*.bc'): f.unlink()
    for f in out.glob('*.i'): f.unlink()
print(req.name, art['symbol'], kind, 'cells_before', old, 'cells_after', cells, 'frame', frame, flush=True)
