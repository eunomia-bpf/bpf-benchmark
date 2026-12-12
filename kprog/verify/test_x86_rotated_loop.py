"""Rotated counted loops lower to bpf_for only when every round advances the counter by the same stride."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'x86'))
import trusted_specializer as spec
from verifier_shaping import _x86_collect_branch_sources, _x86_rotated_stride_counted_loops
G = spec.gen


def ins(addr, mnemonic, *operands):
    return G.NativeInsn(addr, f'{mnemonic} {",".join(operands)}', mnemonic, tuple(operands))


def br(addr, mnemonic, target):
    return ins(addr, mnemonic, f'{target:x} <f+0x{target:x}>')


def program(skip_inc=False, second_entry=False, bound=0x14):
    # xor; jmp hdr; latch: mov; inc: inc; cmp $bound; je exit; hdr: inc; test; je inc; jmp latch
    body = [
        ins(0x0, 'xor', 'r15d', 'r15d'),
        br(0x3, 'jmp', 0x20),
        ins(0x5, 'mov', 'eax', '0x1'),
        ins(0x10, 'inc', 'r15d'),
        ins(0x13, 'cmp', 'r15d', hex(bound)),
        br(0x17, 'je', 0x40),
        ins(0x20, 'test', 'eax', 'eax'),
        br(0x22, 'je', 0x26 if skip_inc else 0x24),
        ins(0x24, 'inc', 'r15d'),
        ins(0x26, 'test', 'eax', 'eax'),
        br(0x28, 'je', 0x10),
        br(0x2a, 'jmp', 0x5),
        br(0x2c, 'jmp', 0x24) if second_entry else ins(0x2c, 'mov', 'eax', '0x2'),
        ins(0x40, 'ret'),
    ]
    lines = []
    for i in body:
        lines.append(f'x86_l_{i.addr:x}:')
        if i.mnemonic == 'jmp':
            t = G.branch_target(i.operands[0])
            lines.append(f'\tX86_SIM_X86_JMP(0x{i.addr:x}, 0x{t:x}, x86_l_{t:x});')
        elif i.mnemonic == 'je':
            t = G.branch_target(i.operands[0])
            lines.append(f'\tX86_SIM_X86_JCC(X86_CC_E, 0x{i.addr:x}, 0x{t:x}, x86_l_{t:x});')
        else:
            lines.append(f'\t/* {i.raw} */')
    text = '\n'.join(lines) + '\n'
    return text, _x86_rotated_stride_counted_loops(text, [body], isa=G,
                                                   branch_sources=_x86_collect_branch_sources([body], isa=G))


class RotatedStride(unittest.TestCase):
    def test_uniform_stride_rounds(self):
        # One body inc plus the latch inc: stride 2, 0x14 / 2 = 10 rounds, counter 2 * it at hdr.
        text, out = program()
        self.assertIn('bpf_for(__x86_rs_iter_20, 0, 10)', out)
        self.assertIn('(__u32)__x86_rs_iter_20 * 2U', out)
        self.assertIn('X86_SIM_L_WRITE_REG_WIDTH_SHIFT(X86_R15, 20U', out)
        self.assertIn('goto x86_l_40;', out)
        # The non-BPF arm keeps the native latch.
        self.assertIn('X86_SIM_X86_JCC(X86_CC_E, 0x17, 0x40, x86_l_40);', out)

    def test_refusals(self):
        # A path that skips the body inc, a second entry into the body, a bound not divisible by the stride.
        for kw in (dict(skip_inc=True), dict(second_entry=True), dict(bound=0x15)):
            text, out = program(**kw)
            self.assertEqual(out, text, kw)


if __name__ == '__main__':
    unittest.main()
