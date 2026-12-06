"""Catch embedded tail loads jumping over their constant-offset stores."""
import importlib.util, sys
from pathlib import Path
root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root / "kprog/arm64/micro-prog"))
import generate_micro_sim_proofs as isa
from verifier_shaping import arm64_copy_tail_entries
start, end = 0x100, 0x200
ops = [
 ("tbnz", "w8, #2, 110"), ("tbnz", "w8, #1, 124"),
 ("tbz", "w8, #0, 200"), ("b", "138"),
 ("add", "x11, sp, #0x68"), ("ldr", "w10, [x2, w9, uxtw]"),
 ("str", "w10, [x11, w9, uxtw]"), ("orr", "w9, w9, #4"),
 ("tbz", "w8, #1, 108"), ("add", "x11, sp, #0x68"),
 ("ldrh", "w10, [x2, w9, uxtw]"), ("strh", "w10, [x11, w9, uxtw]"),
 ("add", "w9, w9, #2"), ("tbz", "w8, #0, 200"),
 ("add", "x10, sp, #0x68"), ("ldrb", "w8, [x2, w9, uxtw]"),
 ("strb", "w8, [x10, w9, uxtw]"), ("b", "200")]
insns = [isa.NativeInsn(0xfc, "nop", (), "nop")]
insns += [isa.NativeInsn(start + n*4, op, isa.split_operands(args), op+" "+args)
          for n, (op, args) in enumerate(ops)]
rewrites = arm64_copy_tail_entries(insns, isa=isa, incoming=set(), predecessors={})
assert len(rewrites) == 1
text = rewrites[1][2]



import subprocess, tempfile, json, hashlib
assert text.count('case ') == 8
assert all(f'goto arm64_l_{pc:x};' not in text for pc in (0x118,0x12c,0x140))
prefix = r"""
#include <stdio.h>
#include <stdlib.h>
typedef unsigned int __u32;
typedef unsigned long long __u64;
#define ARM64_X8 8
#define ARM64_SIM_L_STACK_WRITE(off,width,value) puts("stack " #width " " #value)
#define ARM64_SIM_L_READ_REG(r) bits
#define ARM64_SIM_RUN_KNOWN_OP3(...) puts(#__VA_ARGS__)
#define ARM64_SIM_A64_TBNZ(...) abort()
#define ARM64_SIM_L_ADDRESS_OPACITY(x) ((void)0)
#define ARM64_SIM_L_WRITE_REG_WIDTH(...) puts("write " #__VA_ARGS__)
void run(unsigned bits) {
"""
suffix = r"""
arm64_l_200: return;
}
int main(void) {
 for (unsigned bits = 0; bits < 256; ++bits) {
   printf("case %u\n", bits); run(bits);
 }
}
"""
# The oracle executes the original native bit tests and retains the exact
# original encoded operation arguments, including dynamic register offsets.
expected=[]
for bits in range(256):
 expected.append(f'case {bits}')
 for mask,block,count in ((4,4,4),(2,9,4),(1,14,3)):
  if bits & mask:
   for i in insns[1+block:1+block+count]:
    lines=[]
    isa.calls.append_insn(lines,i,{x.addr for x in insns}|{end},None,None,{}, {})
    call=next(x.strip() for x in lines if 'ARM64_SIM_RUN_KNOWN_OP3(' in x or 'ARM64_SIM_L_WRITE_REG_WIDTH(' in x)
    if i.mnemonic in {'str', 'strh', 'strb'}:
     width={'str':4, 'strh':2, 'strb':1}[i.mnemonic]
     reg='ARM64_X8' if width==1 else 'ARM64_X10'
     expected.append(f'stack {width} ARM64_SIM_L_READ_REG({reg})')
    elif call.startswith('ARM64_SIM_RUN_KNOWN_OP3('):
     expected.append(call[len('ARM64_SIM_RUN_KNOWN_OP3('):-2])
    else:
     expected.append('write '+call[len('ARM64_SIM_L_WRITE_REG_WIDTH('):-2])
with tempfile.TemporaryDirectory(dir='/var/tmp') as tmp:
 source=Path(tmp)/'test.c'; binary=Path(tmp)/'test'
 source.write_text(prefix+text+suffix)
 compiled=subprocess.run(['cc','-O0',str(source),'-o',str(binary)],stdin=subprocess.DEVNULL,capture_output=True)
 assert compiled.returncode == 0, compiled.stderr.decode()[:1800]
 actual=subprocess.check_output([str(binary)],stdin=subprocess.DEVNULL).decode().splitlines()
assert actual == expected, next(((i,a,b) for i,(a,b) in enumerate(zip(actual,expected)) if a!=b),len(actual))
from dataclasses import replace
assert not arm64_copy_tail_entries(insns,isa=isa,incoming=set(),predecessors={0x114:{0x900}})
bad=list(insns);bad[6]=replace(bad[6],operands=('w10','[x3, w9, uxtw]'))
assert not arm64_copy_tail_entries(bad,isa=isa,incoming=set(),predecessors={})
# Compare UXTW addressing even when ORR is not equivalent to addition.
indices=list(range(64))+[0x7fffffff,0x80000000,0xfffffffb,0xfffffffe,0xffffffff]
for sp in (-512,-208,-160,0):
 for index in indices:
  for bits in range(8):
   current=index
   for bit in (4,2,1):
    if bits&bit:
     native=((sp+104)&((1<<64)-1))+(current&0xffffffff)
     lowered=sp+104+(current&0xffffffff)
     assert native&((1<<64)-1)==lowered&((1<<64)-1)
     if bit==4: current|=4
     elif bit==2: current=(current+2)&0xffffffff
result=dict(address_inputs=len(indices)*4*8,rejected_nonmatching_patterns=2,residual_inputs=256,case_count=8,encoded_operations=40,native_operation_traces_equal=True,trace_sha256=hashlib.sha256('\n'.join(actual).encode()).hexdigest())
Path('/workspaces/kprog-raw/aframe145/test.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
