"""Catch lost word-index updates, comparison flags, and unsound guard facts."""
import ctypes
from dataclasses import replace
import importlib.util
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'arm64/micro-prog')]
spec = importlib.util.spec_from_file_location('word_index_isa', ROOT / 'arm64/micro-prog/generate_micro_sim_proofs.py')
G = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = G
spec.loader.exec_module(G)
from verifier_shaping import _arm64_indexed_qword_loops


def sequence(guard=False):
    prefix = [('and', ('w1', 'w3', '#0xfff'))]
    if guard:
        prefix = [('cmp', ('w3', '#0x1', 'lsl #12')),
                  ('str', ('wzr', '[sp]')), ('b.hi', ('0x34',)),
                  ('mov', ('w1', 'w3'))]
    rows = prefix + [('mov', ('w9', 'wzr'))]
    header = len(rows) * 4
    rows += [('ldr', ('x8', '[x2, w9, uxtw]')), ('str', ('x8', '[x0, w9, uxtw]')),
             ('add', ('w8', 'w9', '#0x8')), ('add', ('w9', 'w9', '#0x10')),
             ('cmp', ('w9', 'w1')), ('mov', ('w9', 'w8')),
             ('b.ls', (hex(header),)), ('ret', ()), ('ret', ())]
    return [G.NativeInsn(n * 4, op, args, '') for n, (op, args) in enumerate(rows)]


def lower(insns, incoming=()):
    return _arm64_indexed_qword_loops(list(range(len(insns))), insns,
                                     isa=G, incoming=set(incoming), predecessors={})


def test_word_copy_retains_move_after_cmp_and_full_native_alternative():
    insns = sequence()
    plan = lower(insns)
    assert 'bpf_for(__a64_word_qword_iter, 0, 511) {' in plan
    assert ('header', 2, 'ARM64_SIM_L_WRITE_REG_WIDTH(ARM64_X9, (__u32)__a64_word_qword_iter * 8U, ARM64_WIDTH_32);') in plan
    assert plan[plan.index('#else') + 1:plan.index('#endif')] == list(range(2, 9))
    cmp = next(n for n, x in enumerate(plan) if isinstance(x, tuple) and x[0] == 'branch' and x[1] == 6)
    assert plan[cmp + 1] == 7


def test_word_copy_materializes_bounded_native_exit_registers():
    plan = lower(sequence())
    end = plan.index('}')
    postlude = '\n'.join(x for x in plan[end + 1:plan.index('#else')] if isinstance(x, str))
    assert 'ARM64_SIM_L_WRITE_REG_WIDTH(ARM64_X8,' in postlude
    assert 'ARM64_SIM_L_WRITE_REG_WIDTH(ARM64_X9,' in postlude
    assert '__a64_word_last + 1U' in postlude
    assert 'if (!ARM64_SIM_L_EVAL_COND(ARM64_COND_LS)) break;' in str(plan)


def test_word_guard_crosses_only_unchanged_flags_and_operand():
    original = sequence(True)
    assert 'bpf_for(__a64_word_qword_iter, 0, 512) {' in lower(original)
    for index, mnemonic, operands in [
        (1, 'adds', ('w8', 'w8', '#1')),
        (1, 'mov', ('w3', 'w8')),
        (1, 'bl', ('0x100',)),
        (2, 'b.ls', ('0x34',)),
        (2, 'b.hi', ('0xc',)),
    ]:
        bad = list(original)
        bad[index] = replace(bad[index], mnemonic=mnemonic, operands=operands)
        assert not any(isinstance(x, str) and x.startswith('bpf_for(') for x in lower(bad))
    assert not any(isinstance(x, str) and x.startswith('bpf_for(') for x in lower(original, (8,)))


def test_word_copy_rejects_missing_bound_stride_and_alias_changes():
    original = sequence()
    for index, mnemonic, operands in [
        (0, 'ldr', ('w1', '[x3]')), (1, 'mov', ('w9', 'w3')),
        (5, 'add', ('w9', 'w9', '#0x18')), (7, 'mov', ('w9', 'w1')),
        (2, 'ldr', ('x8', '[x9, w9, uxtw]')),
    ]:
        bad = list(original)
        bad[index] = replace(bad[index], mnemonic=mnemonic, operands=operands)
        assert not any(isinstance(x, str) and x.startswith('bpf_for(') for x in lower(bad))
    called = original + [G.NativeInsn(0x100, 'bl', ('0x10',), '')]
    assert not any(isinstance(x, str) and x.startswith('bpf_for(') for x in lower(called))


@pytest.fixture(scope='module')
def compiled(tmp_path_factory):
    directory = tmp_path_factory.mktemp('word-copy')
    insns = sequence()
    plan = lower(insns)
    prefix = '''#include <stdint.h>
#include <string.h>
typedef uint8_t __u8; typedef uint32_t __u32; typedef uint64_t __u64;
#include "arm64/arm64_sim.h"
/* The loop-position variable has no promised value after loop exit. */
#define bpf_for(I,L,H) for (int active=1; active; active=0,(I)=-1) for ((I)=(L); (I)<(H); ++(I))
#define ARM64_SIM_L_WRITE_REG_WIDTH(R,V,W) (r[R]=(uint32_t)(V))
#define ARM64_SIM_L_EVAL_COND(C) ((!carry)||zero)
#define ARM64_SIM_RUN_KNOWN_OP3(OP,D,S,S2,S3,W,A,I) compare((uint32_t)r[D],(uint32_t)r[S],&flags,&carry,&zero)
static void compare(uint32_t a,uint32_t b,uint64_t *f,int *c,int *z) {
 uint32_t d=a-b; *c=a>=b; *z=a==b;
 *f=((uint64_t)(d>>31)<<3)|(*z<<2)|(*c<<1)|(((a^b)&(a^d))>>31);
}
'''
    def emit(index):
        i = insns[index]
        op, args = i.mnemonic, i.operands
        text = f'L{i.addr:x}:;'
        if op == 'and': text += 'r[1]=(uint32_t)r[3]&4095U;'
        elif op == 'mov': text += 'r[9]=0;' if args[1] == 'wzr' else 'r[9]=(uint32_t)r[8];'
        elif op == 'ldr': text += 'memcpy(&r[8],src+(uint32_t)r[9],8);'
        elif op == 'str': text += 'memcpy(dst+(uint32_t)r[9],&r[8],8);'
        elif op == 'add':
            dst = int(args[0][1:]); amount = G.parse_imm(args[2])
            text += f'r[{dst}]=(uint32_t)((uint32_t)r[9]+{amount}U);'
        elif op == 'cmp': text += 'compare((uint32_t)r[9],(uint32_t)r[1],&flags,&carry,&zero);'
        elif op == 'b.ls': text += f'if (!carry||zero) goto L{G.branch_target(args[0]):x};'
        elif op == 'ret': text += 'goto done;'
        else: raise ValueError(op)
        return text
    def function(name, selected):
        body = []
        for item in selected:
            if isinstance(item, int): body.append(emit(item))
            elif isinstance(item, tuple):
                body.append(f'L{insns[item[1]].addr:x}:;')
                body.append(item[2])
                if item[0] == 'header': body.append(emit(item[1]).split(';', 1)[1])
            else: body.append(item.replace('a64_pc_', 'L'))
        return f'''void {name}(uint64_t input,unsigned char *src,unsigned char *dst,uint64_t *out) {{
 uint64_t r[32]={{0}},flags=0; int carry=0,zero=0; r[3]=input;
 {''.join(body).replace('arm64_l_', 'L')}
 done: memcpy(out,r,32*sizeof(uint64_t)); out[32]=flags;
}}
'''
    # Emit the selected production plan, including its native CMP and MOV.
    selected = plan[:plan.index('#if defined(__bpf__) || defined(__BPF__)')]
    selected += plan[plan.index('#if defined(__bpf__) || defined(__BPF__)')+1:plan.index('#else')]
    selected += plan[plan.index('#endif')+1:]
    source = prefix + function('original', list(range(len(insns)))) + function('lowered', selected)
    path, library = directory/'copy.c', directory/'copy.so'
    path.write_text(source)
    subprocess.run(['cc','-std=gnu11','-O2','-shared','-fPIC','-I',str(ROOT),str(path),'-o',str(library)],check=True,capture_output=True)
    module = ctypes.CDLL(str(library))
    for fn in (module.original,module.lowered):
        fn.argtypes = [ctypes.c_uint64,ctypes.c_void_p,ctypes.c_void_p,ctypes.POINTER(ctypes.c_uint64)]
    return module.original,module.lowered


def test_word_copy_matches_native_bytes_registers_and_exit_flags(compiled):
    src = (ctypes.c_ubyte*4112)(*(n%251 for n in range(4112)))
    dst = (ctypes.c_ubyte*4112)()
    for length in list(range(33))+[63,127,128,255,511,1023,2047,4094,4095]:
        for high in (0,0xffffffff00000000):
            results=[]
            for fn in compiled:
                ctypes.memset(dst,0,4112)
                out=(ctypes.c_uint64*33)()
                fn(high|length,src,dst,out)
                results.append((bytes(dst),list(out)))
            assert results[0] == results[1]


def test_word_copy_overlap_keeps_load_before_store_and_exit_state(compiled):
    initial = bytes(n % 251 for n in range(8192))
    for length in (0, 1, 7, 8, 9, 15, 16, 23, 31, 63, 255, 4095):
        for displacement in (-8, 0, 1, 8):
            results = []
            for fn in compiled:
                memory = (ctypes.c_ubyte * len(initial)).from_buffer_copy(initial)
                out = (ctypes.c_uint64 * 33)()
                fn(length, ctypes.byref(memory, 2048),
                   ctypes.byref(memory, 2048 + displacement), out)
                results.append((bytes(memory), list(out)))
            assert results[0] == results[1], (length, displacement)
