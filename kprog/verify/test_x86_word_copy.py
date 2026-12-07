"""Differential checks of the rendered native copy and its counted form."""
import ctypes
from dataclasses import replace
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'x86'))
import trusted_specializer as spec
from x86_word_copy import lower_word_copies


def example():
    rows = [('cmp', ('esi', '0x1000')), ('jb', ('10',)),
            ('mov', ('DWORD PTR [rsp+0x60]', '0xfff')),
            ('mov', ('esi', '0xfff')), ('mov', ('rdi', 'rbp')),
            ('xor', ('eax', 'eax')), ('cmp', ('esi', '0x8')),
            ('jb', ('3c',)), ('xor', ('eax', 'eax')),
            ('mov', ('rcx', 'QWORD PTR [rbp+rax*1]')),
            ('mov', ('QWORD PTR [rdi+rax*1]', 'rcx')),
            ('add', ('rax', '0x8')), ('lea', ('ecx', '[rax+0x8]')),
            ('cmp', ('ecx', 'esi')), ('jbe', ('24',)),
            ('test', ('sil', '0x4'))]
    return [spec.gen.NativeInsn(n*4, '', op, args) for n, (op, args) in enumerate(rows)]


def render(insns, incoming=None):
    lines = []
    for i in insns:
        lines.append(f'x86_l_{i.addr:x}:')
        if i.mnemonic == 'jmp':
            target = spec.gen.branch_target(i.operands[0])
            lines.append(f'\tgoto x86_l_{target:x};')
        elif i.mnemonic in {'jb', 'jbe', 'js'}:
            target = spec.gen.branch_target(i.operands[0])
            condition = {'jb': 'B', 'jbe': 'BE', 'js': 'S'}[i.mnemonic]
            lines.append(f'\tX86_SIM_X86_JCC(X86_CC_{condition}, 0x{i.addr:x}, 0x{target:x}, x86_l_{target:x});')
        else:
            spec.gen.append_step(lines, i)
    original = '\n'.join(lines) + '\n'
    if incoming is None:
        incoming = {0x10, 0x24, 0x3c}
    return original, lower_word_copies(original, [insns], isa=spec.gen, incoming=incoming)


class WordCopy(unittest.TestCase):
    def test_clamp_across_unrelated_branch_arm(self):
        insns = example()
        moved = [replace(i, addr=i.addr+20) for i in insns[5:]]
        moved[2] = replace(moved[2], operands=('50',))
        moved[9] = replace(moved[9], operands=('38',))
        gap = [spec.gen.NativeInsn(addr, '', op, args) for addr, op, args in [
            (0x14, 'test', ('rdi', 'rdi')), (0x18, 'js', ('24',)),
            (0x1c, 'xor', ('esi', 'esi')), (0x20, 'jmp', ('50',)),
            (0x24, 'mov', ('rdi', 'rbp'))]]
        cfg = insns[:5] + gap + moved
        incoming = {0x10, 0x24, 0x38, 0x50}
        old, new = render(cfg, incoming)
        self.assertEqual(new.count('bpf_for('), 1)
        for line in old.splitlines():
            if 'X86_SIM_RUN_OP' in line:
                self.assertIn(line, new)
        # A write on any path that actually reaches the loop defeats the proof.
        reachable_write = list(cfg)
        reachable_write[8] = replace(reachable_write[8], operands=('24',))
        old, new = render(reachable_write, incoming)
        self.assertEqual(old, new)
        bypass = list(cfg)
        bypass[1] = replace(bypass[1], operands=('24',))
        old, new = render(bypass, incoming)
        self.assertEqual(old, new)
        external = [spec.gen.NativeInsn(0x100, '', 'jmp', ('24',))]
        old, _ = render(cfg, incoming)
        self.assertEqual(old, lower_word_copies(old, [cfg, external],
            isa=spec.gen, incoming=incoming))

    def test_match_and_preserved_operations(self):
        old, new = render(example())
        self.assertEqual(new.count('bpf_for('), 1)
        self.assertIn('__x86_word_iter & 511U', new)
        for line in old.splitlines():
            if 'X86_SIM_RUN_OP' in line:
                self.assertIn(line, new)

    def test_counted_index_mask_is_identity(self):
        # All admitted clamp bounds, including non-powers of two, preserve
        # every possible iteration index. No source access is removed.
        for top in range(8, 4097):
            maximum = top - 1
            mask = ((1 << maximum.bit_length()) - 1) // 8
            for index in range(maximum // 8):
                self.assertEqual(index & mask, index, (top, index))

    def test_unproved_entries_and_bounds(self):
        insns = example()
        for n, operands in [(0, ('esi', '0x10000')), (3, ('esi', '0xffe')),
                            (11, ('rax', '0x10')), (12, ('ecx', '[rax+0x10]')),
                            (9, ('rcx', 'QWORD PTR [rbp+rax*2]'))]:
            changed = list(insns)
            changed[n] = replace(changed[n], operands=operands)
            old, new = render(changed)
            self.assertEqual(old, new, n)
        for address in (0x14, 0x18, 0x20, 0x28, 0x30):
            old, new = render(insns, {0x10, 0x24, 0x3c, address})
            self.assertEqual(old, new, hex(address))

    def test_rendered_execution(self):
        old, new = render(example())
        # Compile the actual rendered operations twice. The host operation
        # adapter records reads, writes, overlap and recovered load faults.
        prelude = r'''
#include <stdint.h>
#include <string.h>
typedef uint64_t __u64;
typedef uint32_t __u32;
enum {X86_RAX,X86_RCX,X86_RSI,X86_RDI,X86_RBP,X86_RSP,X86_REG_NONE};
enum {X86_OP_MOV_LOAD,X86_OP_MOV_STORE_REG,X86_OP_ALU_IMM,X86_OP_LEA,X86_OP_CMP_REG,
 X86_OP_MOV_STORE_IMM,X86_OP_MOV_IMM,X86_OP_MOV_REG,X86_OP_XOR_REG,X86_OP_CMP_IMM,X86_OP_TEST_IMM};
#define X86_WIDTH_64 64
#define X86_WIDTH_32 32
#define X86_WIDTH_8 8
#define X86_ALU_ADD 0
#define X86_CC_B 1
#define X86_CC_BE 2
#define X86_MEM_AUX(r,s) (r)
#define bpf_for(i,a,b) for ((i)=(a); (i)<(int)(b); ++(i))
#define X86_SIM_L_READ_REG(r) regs[r]
#define X86_SIM_L_WRITE_REG_WIDTH(r,v,w) (regs[r]=(v))
#define x86_sim_inline_fault_load(bind,d,s,w,dw,ext,sign,aux,imm) \
 ((fault>=0 && (int)(regs[X86_RAX]/8)==fault) ? \
 (hash=hash*131+(regs[s]+regs[aux])*2+1,regs[d]=0,1) : 0)
#define X86_SIM_X86_JCC(cc,a,b,l) if ((cc)==X86_CC_B ? left<right : left<=right) goto l
struct state {uint64_t regs[7], flags, hash; unsigned char mem[4200];};
#define X86_SIM_RUN_OP(op,d,s,w,aux,imm) do { \
 uint64_t v=0, at=0, mask=(w)==64?UINT64_MAX:((1ULL<<(w))-1); \
 switch(op) { \
 case X86_OP_MOV_LOAD: at=regs[s]+regs[aux]; \
   hash=hash*131+at*2+1; \
   if (fault>=0 && (int)(regs[X86_RAX]/8)==fault) v=0; \
   else memcpy(&v,mem+at,8); regs[d]=v; break; \
 case X86_OP_MOV_STORE_REG: at=regs[d]+regs[aux]; \
   hash=hash*131+at*2+2; memcpy(mem+at,&regs[s],8); break; \
 case X86_OP_ALU_IMM: regs[d]=(regs[d]+(imm))&mask; break; \
 case X86_OP_LEA: regs[d]=(regs[s]+(imm))&mask; break; \
 case X86_OP_CMP_REG: left=regs[d]&mask;right=regs[s]&mask; \
   flags=((left-right)&mask) ^ ((uint64_t)(left<right)<<40) ^ ((uint64_t)(left==right)<<41);break; \
 } } while(0)
'''
        def function(name, text):
            start = text.index('x86_l_24:')
            if name == 'counted':
                start = text.rfind('{', 0, text.index('__u32 __x86_word_limit'))
            code = text[start:text.index('x86_l_3c:')]
            return f'''void {name}(unsigned length,int overlap,int fault,struct state *out) {{
uint64_t regs[7]={{0}},left=0,right=0,flags=123,hash=0;
unsigned char mem[4200]; for(unsigned n=0;n<4200;n++) mem[n]=(n*17+31)%251;
regs[X86_RSI]=length;regs[X86_RDI]=overlap;regs[X86_RBP]=0;
if(length>=8) {{ {code} }}
memcpy(out->regs,regs,sizeof(regs));out->flags=flags;out->hash=hash;memcpy(out->mem,mem,sizeof(mem));
}}'''
        class State(ctypes.Structure):
            _fields_ = [('regs', ctypes.c_uint64 * 7), ('flags', ctypes.c_uint64),
                        ('hash', ctypes.c_uint64), ('mem', ctypes.c_ubyte * 4200)]
        with tempfile.TemporaryDirectory() as d:
            c = Path(d) / 'copy.c'
            c.write_text(prelude + function('native', old) + function('counted', new))
            compiled = subprocess.run(['cc', '-shared', '-fPIC', '-O2', str(c), '-o', str(c.with_suffix('.so'))],
                                      stdin=subprocess.DEVNULL, capture_output=True)
            self.assertEqual(compiled.returncode, 0, compiled.stderr.decode())
            lib = ctypes.CDLL(str(c.with_suffix('.so')))
            for length in range(4096):
                for overlap in (0, 1, 7, 16):
                    a, b = State(), State()
                    for f, state in ((lib.native, a), (lib.counted, b)):
                        f(length, overlap, -1, ctypes.byref(state))
                    self.assertEqual(bytes(a), bytes(b), (length, overlap))
            for length in (0, 1, 7, 8, 9, 15, 16, 17, 4095):
                for fault in range(length//8):
                    a, b = State(), State()
                    lib.native(length, 1, fault, ctypes.byref(a))
                    lib.counted(length, 1, fault, ctypes.byref(b))
                    self.assertEqual(bytes(a), bytes(b), (length, fault))


if __name__ == '__main__':
    unittest.main()
