import importlib.util, json, subprocess, sys
from pathlib import Path

W = Path('/var/tmp/kprog-worktrees/kprog-sweeprest3')
sys.path[:0] = [str(W / 'kprog'), str(W / 'kprog/arm64/micro-prog')]
import generate_micro_sim_proofs as isa
from verifier_shaping import Arm64RangeProvenance

D = Path('/var/tmp/kprog-tmp/sweeprest3/fixture')
D.mkdir(parents=True, exist_ok=True)
results = []
for condition in ('lo', 'hs', 'cc', 'cs'):
    insns = [isa.NativeInsn(0, 'subs', ('w8', 'w24', '#0x7f'), ''),
             isa.NativeInsn(4, 'mov', ('w9', '#0x7f'), ''),
             isa.NativeInsn(8, 'csel', ('w22', 'w24', 'w9', condition), ''),
             isa.NativeInsn(12, 'csel', ('w25', 'wzr', 'w8', condition), '')]
    shape = Arm64RangeProvenance.__new__(Arm64RangeProvenance)
    shape.isa, shape.insns, shape.incoming = isa, insns, set()
    shape.rodata_u32_tables = {}
    lines = []
    emitted = [shape.append_access_range(lines, i, set()) for i in (2, 3)]
    constants = '\n'.join(f'#define ARM64_X{i} {i}' for i in range(31))
    constants += '\n#define ARM64_XZR 31\n#define ARM64_REG_NONE 31\n#define ARM64_WIDTH_32 4\n'
    source = '#include <stdint.h>\n#include <stdio.h>\ntypedef uint32_t __u32; typedef uint64_t __u64;\n'
    source += constants
    source += '#define ARM64_SIM_L_READ_REG(r) regs[r]\n#define ARM64_SIM_L_WRITE_REG_WIDTH(r,v,w) (regs[r]=(__u32)(v))\n'
    source += 'int main(void) { uint32_t inputs[]={0,1,9,126,127,128,255,0x7fffffff,0x80000000,0xffffffff}; int errors=0; for(unsigned i=0;i<10;i++){uint64_t regs[32]={0}; uint32_t x=inputs[i];regs[24]=x;regs[8]=x-127U;regs[9]=127;\n'
    source += '\n'.join(lines)
    predicate = '(x<127U)' if condition in ('lo', 'cc') else '(x>=127U)'
    source += f'if(regs[22]!=({predicate}?x:127U)||regs[25]!=({predicate}?0U:(uint32_t)(x-127U))) errors++;}} printf("errors=%d\\n", errors);return errors;}}'
    c = D / (condition + '.c')
    c.write_text(source)
    binary = D / condition
    compile_result = subprocess.run(['clang-18', '-O2', str(c), '-o', str(binary)], stdin=subprocess.DEVNULL, capture_output=True, text=True)
    run = subprocess.run([str(binary)], stdin=subprocess.DEVNULL, capture_output=True, text=True) if compile_result.returncode == 0 else compile_result
    results.append(dict(condition=condition, emitted=emitted, rc=run.returncode, output=run.stdout, error=run.stderr))
Path('/workspaces/kprog-raw/sweeprest3/select-check.json').write_text(json.dumps(results, indent=2))
print(json.dumps(results))
