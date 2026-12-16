"""Detect changed iteration counts, callee-saved values, flags and exit effects."""
from dataclasses import replace
import importlib.util
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'arm64/micro-prog')]
spec = importlib.util.spec_from_file_location('multi_latch_isa', ROOT / 'arm64/micro-prog/generate_micro_sim_proofs.py')
G = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = G
spec.loader.exec_module(G)
from verifier_shaping import _arm64_multi_latch_counted_loops


def fixture():
    rows = [
        ('mov', ('w23', 'wzr')), ('b', ('0x18',)),
        ('bl', ('0x0',)), ('add', ('w23', 'w23', '#0x1')),
        ('cmp', ('w23', '#0x7')), ('b.eq', ('0x38',)),
        ('tbz', ('w23', '#0', '0x8')), ('cbz', ('x1', '0x38')),
        ('mov', ('w2', '#0x55')), ('add', ('w23', 'w23', '#0x1')),
        ('cmp', ('w23', '#0x7')), ('b.ne', ('0x18',)),
        ('b', ('0x38',)), ('nop', ()), ('mov', ('w0', 'w23')),
        ('ret', ())]
    return [G.NativeInsn(n * 4, op, args, '', 'bpf_probe_read_user' if n == 2 else None)
            for n, (op, args) in enumerate(rows)]


def lower(insns, predecessors=None):
    return _arm64_multi_latch_counted_loops(list(range(len(insns))), insns,
        isa=G, incoming=set(), predecessors=predecessors or {})


def test_two_latches_keep_native_tests_helpers_and_exit():
    insns = fixture()
    plan = lower(insns)
    assert 'bpf_for(__a64_counted_iter_18, 0, 7) {' in plan
    assert 2 in plan and 3 in plan and 9 in plan
    assert '#define arm64_l_38 __a64_counted_exit_18_38' in plan
    assert '#undef arm64_l_38' in plan
    assert '__a64_counted_exit_18_38: goto arm64_l_38;' in plan
    assert any(isinstance(i, tuple) and i[0] == 'header' and i[1] == 6 for i in plan)
    assert any(isinstance(i, tuple) and i[1] == 5 and 'ARM64_COND_EQ' in i[2] for i in plan)
    assert plan[plan.index('#else') + 1:plan.index('#endif')] == list(range(1, 12))


def test_unsafe_induction_shapes_keep_the_original_instructions():
    insns = fixture()
    for n, changes in [
            (0, dict(operands=('w23', '#0x1'))),
            (3, dict(operands=('w23', 'w23', '#0x2'))),
            (4, dict(operands=('w23', '#0x8'))),
            (2, dict(reloc_symbol=None)),
            (7, dict(mnemonic='mov', operands=('w23', '#0x1'))),
            (6, dict(mnemonic='cbz', operands=('x0', '0x10'))),
            (10, dict(operands=('w23', '#0x0'))),
            (7, dict(mnemonic='str', operands=('x0', '[x23]', '#0x8'))),
            (7, dict(mnemonic='str', operands=('x0', '[x23, #8]!')))]:
        changed = insns.copy()
        changed[n] = replace(changed[n], **changes)
        assert lower(changed) == list(range(len(changed)))
    assert lower(insns, {0x24: {0}}) == list(range(len(insns)))
    caller_saved = [replace(i, operands=tuple(a.replace('23', '8') for a in i.operands)) for i in insns]
    assert lower(caller_saved) == list(range(len(insns)))


def render(plan, insns):
    lines = []
    for item in plan:
        if isinstance(item, str):
            lines.append(item)
            continue
        kind, n, code = item if isinstance(item, tuple) else ('native', item, '')
        i = insns[n]
        lines.append(f'arm64_l_{i.addr:x}:;')
        if kind == 'branch':
            lines.append(code)
            continue
        if kind == 'header':
            lines.append(code)
        op, args = i.mnemonic, i.operands
        if op == 'mov':
            value = '0' if args[1] == 'wzr' else args[1][1:] if args[1].startswith('#') else f'r[{args[1][1:]}]'
            lines.append(f'r[{args[0][1:]}] = (unsigned)({value});')
        elif op == 'add':
            lines.append('r[23] = (unsigned)(r[23] + 1);')
        elif op == 'cmp':
            lines.append('flags = nzcv((unsigned)r[23], 7);')
        elif op == 'bl':
            lines.append('trace = trace * 31 + r[23] + 1; flags = 0xa;')
        elif op == 'tbz':
            lines.append(f'if (!(r[23] & 1)) goto arm64_l_{int(args[-1], 16):x};')
        elif op == 'cbz':
            lines.append(f'if (!r[1]) goto arm64_l_{int(args[-1], 16):x};')
        elif op == 'b':
            lines.append(f'goto arm64_l_{int(args[0], 16):x};')
        elif op.startswith('b.'):
            test = 'flags & 4' if op == 'b.eq' else '!(flags & 4)'
            lines.append(f'if ({test}) goto arm64_l_{int(args[0], 16):x};')
        elif op == 'ret':
            lines.append('return trace ^ (r[0] << 32) ^ (r[2] << 16) ^ flags;')
        else:
            assert op == 'nop'
    return '\n'.join(lines)


def test_compiled_plan_preserves_helpers_registers_flags_and_early_exits(tmp_path):
    insns = fixture()
    prelude = '''
#include <stdint.h>
#include <assert.h>
#define __bpf__ 1
#define __u32 uint32_t
#define ARM64_X23 23
#define ARM64_WIDTH_32 4
#define ARM64_COND_EQ 0
#define ARM64_COND_NE 1
#define ARM64_SIM_L_WRITE_REG_WIDTH(R,V,W) (r[R]=(unsigned)(V))
#define ARM64_SIM_L_EVAL_COND(C) ((C)==0 ? (flags & 4) : !(flags & 4))
#define ARM64_SIM_RUN_KNOWN_OP3(OP,D,S,S2,S3,W,A,I) (flags=nzcv((unsigned)r[D],(unsigned)(I)))
#define bpf_for(I,L,H) for ((I)=(L); (I)<(H); ++(I))
static unsigned nzcv(unsigned a,unsigned b) {
 unsigned d=a-b;
 return ((d>>31)<<3) | ((d==0)<<2) | ((a>=b)<<1) | (((a^b)&(a^d))>>31);
}
'''
    functions = []
    for name, plan in [('native', list(range(len(insns)))), ('lowered', lower(insns))]:
        functions.append(f'static uint64_t {name}(uint64_t upper, uint64_t stop) {{\n'
            'uint64_t r[32]={0},trace=0;unsigned flags=0; r[23]=upper; r[1]=stop;\n' + render(plan, insns) + '\n}')
    program = prelude + '\n'.join(functions) + '''
int main(void) {
 for (uint64_t stop=0;stop<2;++stop)
  for (uint64_t upper=0;upper<0x10000000000ULL;upper+=0x100000001ULL)
   assert(native(upper,stop)==lowered(upper,stop));
}
'''
    source = tmp_path / 'contract.c'
    source.write_text(program)
    binary = tmp_path / 'contract'
    subprocess.run(['cc', '-O2', str(source), '-o', str(binary)], check=True, capture_output=True)
    subprocess.run([str(binary)], check=True, capture_output=True)


def test_native_asm_exit_stays_inside_iterator_cleanup_scope(tmp_path):
    insns = fixture()
    insns[7] = replace(insns[7], mnemonic='b.eq', operands=('0x38',))
    body = render(lower(insns), insns).replace(
        'if (flags & 4) goto arm64_l_38;', 'asm goto("" : : : : arm64_l_38);')
    source = tmp_path / 'cleanup.c'
    source.write_text('''
#include <stdint.h>
#define __bpf__ 1
#define __u32 uint32_t
#define ARM64_X23 23
#define ARM64_WIDTH_32 4
#define ARM64_COND_EQ 0
#define ARM64_COND_NE 1
#define ARM64_SIM_L_WRITE_REG_WIDTH(R,V,W) (r[R]=(unsigned)(V))
#define ARM64_SIM_L_EVAL_COND(C) ((C)==0 ? (flags & 4) : !(flags & 4))
#define ARM64_SIM_RUN_KNOWN_OP3(OP,D,S,S2,S3,W,A,I) (flags=nzcv((unsigned)r[D],(unsigned)(I)))
struct guard { int done; };
static void destroy(struct guard *g) { g->done=1; }
#define bpf_for(I,L,H) for(struct guard g __attribute__((cleanup(destroy)))={0};!g.done;g.done=1) for((I)=(L);(I)<(H);++(I))
static unsigned nzcv(unsigned a,unsigned b) { return (a==b)<<2; }
uint64_t program(void) {
 uint64_t r[32]={0},trace=0;unsigned flags=0;
''' + body + '\n}\n')
    subprocess.run(['clang-18', '-O2', '-c', str(source), '-o', str(tmp_path / 'cleanup.o')],
                   check=True, capture_output=True)
