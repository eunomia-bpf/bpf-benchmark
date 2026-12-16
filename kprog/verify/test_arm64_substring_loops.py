import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'kprog'))
sys.path.insert(0, str(ROOT / 'kprog/arm64/micro-prog'))

import generate_micro_sim_proofs as gen
from verifier_shaping import arm64_counted_region_plan


class Arm64SubstringLoopsTest(unittest.TestCase):
    def test_recognizes_nested_guarded_and_rotated_u32_loops(self):
        disasm = """
0000000000003620 <filter_char_substring>:
    3640: 2a0203f8     \tmov\tw24, w2
    3648: 34000c62     \tcbz\tw2, 0x37d4 <filter_char_substring+0x1b4>
    3670: 94000000     \tbl\t0x3670 <filter_char_substring+0x50>
    3674: b4000f20     \tcbz\tx0, 0x3858 <filter_char_substring+0x238>
    3678: aa1f03e8     \tmov\tx8, xzr
    367c: aa1403e9     \tmov\tx9, x20
    3680: aa1803ea     \tmov\tx10, x24
    3684: 14000006     \tb\t0x369c <filter_char_substring+0x7c>
    3688: 91000508     \tadd\tx8, x8, #0x1
    368c: d100054a     \tsub\tx10, x10, #0x1
    3690: 91000529     \tadd\tx9, x9, #0x1
    3694: eb18011f     \tcmp\tx8, x24
    3698: 540002c0     \tb.eq\t0x36f0 <filter_char_substring+0xd0>
    369c: aa1f03eb     \tmov\tx11, xzr
    36a0: eb0b015f     \tcmp\tx10, x11
    36a4: 54ffff20     \tb.eq\t0x3688 <filter_char_substring+0x68>
    36a8: 386b680c     \tldrb\tw12, [x0, x11]
    36ac: 3400020c     \tcbz\tw12, 0x36ec <filter_char_substring+0xcc>
    36b0: 386b692d     \tldrb\tw13, [x9, x11]
    36d4: f101897f     \tcmp\tx11, #0x62
    36d8: 54fffd88     \tb.hi\t0x3688 <filter_char_substring+0x68>
    36dc: 9100056b     \tadd\tx11, x11, #0x1
    36e0: 6b0c01bf     \tcmp\tw13, w12
    36e4: 54fffde0     \tb.eq\t0x36a0 <filter_char_substring+0x80>
    36e8: 17ffffe8     \tb\t0x3688 <filter_char_substring+0x68>
    36ec: 36f80b88     \ttbz\tw8, #0x1f, 0x385c <filter_char_substring+0x23c>
    36f0: d65f03c0     \tret
"""
        insns = gen.parse_flat_instructions(disasm)
        incoming, preds = set(), {}
        for n, i in enumerate(insns):
            if i.mnemonic not in {'b', 'ret'} and n + 1 < len(insns):
                preds.setdefault(insns[n + 1].addr, set()).add(i.addr)
            if not i.reloc_symbol and (i.mnemonic == 'b' or i.mnemonic.startswith('b.') or i.mnemonic in {'cbz', 'cbnz', 'tbz', 'tbnz'}):
                t = gen.branch_target(i.operands[-1])
                incoming.add(t)
                preds.setdefault(t, set()).add(i.addr)
        plan = arm64_counted_region_plan(insns, isa=gen, incoming=incoming, predecessors=preds)
        bf = [x for x in plan if isinstance(x, str) and 'bpf_for(' in x]
        self.assertEqual(len(bf), 3)
        self.assertTrue(any('__a64_mid_hi_369c, 0, 65536' in x for x in bf))
        self.assertTrue(any('__a64_mid_lo_369c, 0, 65536' in x for x in bf))
        self.assertTrue(any('__a64_gloop_iter_36a0, 0, 100' in x for x in bf))


    def test_rendered_c_does_not_fuse_guarded_loop_latch(self):
        disasm = """
0000000000003620 <filter_char_substring>:
    3640: 2a0203f8     \tmov\tw24, w2
    3648: 34000c62     \tcbz\tw2, 0x37d4 <filter_char_substring+0x1b4>
    3670: 94000000     \tbl\t0x3670 <filter_char_substring+0x50>
    3674: b4000f20     \tcbz\tx0, 0x3858 <filter_char_substring+0x238>
    3678: aa1f03e8     \tmov\tx8, xzr
    367c: aa1403e9     \tmov\tx9, x20
    3680: aa1803ea     \tmov\tx10, x24
    3684: 14000006     \tb\t0x369c <filter_char_substring+0x7c>
    3688: 91000508     \tadd\tx8, x8, #0x1
    368c: d100054a     \tsub\tx10, x10, #0x1
    3690: 91000529     \tadd\tx9, x9, #0x1
    3694: eb18011f     \tcmp\tx8, x24
    3698: 540002c0     \tb.eq\t0x36f0 <filter_char_substring+0xd0>
    369c: aa1f03eb     \tmov\tx11, xzr
    36a0: eb0b015f     \tcmp\tx10, x11
    36a4: 54ffff20     \tb.eq\t0x3688 <filter_char_substring+0x68>
    36a8: 386b680c     \tldrb\tw12, [x0, x11]
    36ac: 3400020c     \tcbz\tw12, 0x36ec <filter_char_substring+0xcc>
    36b0: 386b692d     \tldrb\tw13, [x9, x11]
    36d4: f101897f     \tcmp\tx11, #0x62
    36d8: 54fffd88     \tb.hi\t0x3688 <filter_char_substring+0x68>
    36dc: 9100056b     \tadd\tx11, x11, #0x1
    36e0: 6b0c01bf     \tcmp\tw13, w12
    36e4: 54fffde0     \tb.eq\t0x36a0 <filter_char_substring+0x80>
    36e8: 17ffffe8     \tb\t0x3688 <filter_char_substring+0x68>
    36ec: 36f80b88     \ttbz\tw8, #0x1f, 0x385c <filter_char_substring+0x23c>
    36f0: d65f03c0     \tret
    37d4: d65f03c0     \tret
    3858: d65f03c0     \tret
    385c: d65f03c0     \tret
"""
        insns = gen.parse_flat_instructions(disasm)
        c = gen.render_program('test_sub', 'filter_char_substring', {'filter_char_substring': insns}, 'xdp')
        # Isolate the BPF branch of the guarded inner loop (between bpf_for(__a64_gloop_iter_36a0 and #else)
        start = c.index('bpf_for(__a64_gloop_iter_36a0, 0, 100)')
        end = c.index('#else', start)
        bpf_body = c[start:end]
        self.assertIn('goto __a64_gloop_next_36a0;', bpf_body)
        self.assertNotIn('arm64_l_36a0)', bpf_body)
        self.assertNotIn('goto arm64_l_36a0;', bpf_body)


    def test_csel_clamped_qword_copy_and_beq_guarded_postfix_loop(self):
        from collections import OrderedDict
        disasm = """
00000000000013d0 <filter_char_buf_postfix>:
    13d0: 7101febf     	cmp	w21, #0x7f
    13d4: 52800fe9     	mov	w9, #0x7f
    13d8: aa0003e1     	mov	x1, x0
    13dc: aa1f03e8     	mov	x8, xzr
    13e0: 510006aa     	sub	w10, w21, #0x1
    13e4: 1a8932a9     	csel	w9, w21, w9, cc
    13e8: 531d7129     	lsl	w9, w9, #3
    13ec: b9000009     	str	w9, [x0]
    13f0: 2a1503e9     	mov	w9, w21
    13f4: d503201f     	nop
    13f8: d503201f     	nop
    13fc: d503201f     	nop
    1400: d503201f     	nop
    1404: f101fd1f     	cmp	x8, #0x7f
    1408: 54000120     	b.eq	142c <filter_char_buf_postfix+0xa8>
    140c: 92402d4b     	and	x11, x10, #0xfff
    1410: 8b08002c     	add	x12, x1, x8
    1414: 91000508     	add	x8, x8, #0x1
    1418: 386b6a6b     	ldrb	w11, [x19, x11]
    141c: 5100054a     	sub	w10, w10, #0x1
    1420: eb08013f     	cmp	x9, x8
    1424: 3900118b     	strb	w11, [x12, #4]
    1428: 54fffee1     	b.ne	1404 <filter_char_buf_postfix+0x80>
    142c: d65f03c0     	ret
    149c: 7103febf     	cmp	w21, #0xff
    14a0: 52801fe8     	mov	w8, #0xff
    14a4: aa0003f4     	mov	x20, x0
    14a8: 1a8832a2     	csel	w2, w21, w8, cc
    14ac: 531d7048     	lsl	w8, w2, #3
    14b0: b8004408     	str	w8, [x0], #4
    14bc: 710022bf     	cmp	w21, #0x8
    14c0: aa1603e8     	mov	x8, x22
    14c4: 54000262     	b.cs	1510 <filter_char_buf_prefix+0xc4>
    14c8: d65f03c0     	ret
    1510: aa1f03e9     	mov	x9, xzr
    1514: f8696a6a     	ldr	x10, [x19, x9]
    1518: f829680a     	str	x10, [x0, x9]
    151c: 9100412a     	add	x10, x9, #0x10
    1520: 91002129     	add	x9, x9, #0x8
    1524: eb02015f     	cmp	x10, x2
    1528: 54ffff69     	b.ls	1514 <filter_char_buf_prefix+0xc8>
    152c: d65f03c0     	ret
"""
        insns = gen.parse_flat_instructions(disasm)
        text = gen.render_program('prefix_postfix', 'entry', OrderedDict(entry=insns),
                                  'raw', program_section='kprobe/test', linked_exit=True)
        self.assertIn('bpf_for(__a64_gloop_iter_1404, 0, 128)', text)
        self.assertIn('bpf_for(__a64_qword_iter, 0, 31)', text)
        # Ensure neither wrapped loop backedge jumps back to its loop header in the BPF branch.
        bpf_section = text.split('#if defined(__bpf__) || defined(__BPF__)')
        for chunk in bpf_section[1:]:
            bpf_only = chunk.split('#else')[0]
            self.assertNotIn('goto arm64_l_1404;', bpf_only)
            self.assertNotIn('goto arm64_l_1514;', bpf_only)
            self.assertNotIn(', arm64_l_1404);', bpf_only)
            self.assertNotIn(', arm64_l_1514);', bpf_only)


    def test_indexed_qword_loop_subs_csel_across_memset_and_prior_loop(self):
        disasm = """
0000000000000000 <f>:
    0: 7101ff08     \tsubs\tw8, w24, #0x7f
    4: 52800fe9     \tmov\tw9, #0x7f
    8: 1a893315     \tcsel\tw21, w24, w9, cc
    c: 94000000     \tbl\t0 <memset>
    10: aa1f03ea    \tmov\tx10, xzr
    14: f86a690b    \tldr\tx11, [x8, x10]
    18: f82a6acb    \tstr\tx11, [x22, x10]
    1c: 9100414b    \tadd\tx11, x10, #0x10
    20: 9100214a    \tadd\tx10, x10, #0x8
    24: eb02017f    \tcmp\tx11, x2
    28: 54ffff69    \tb.ls\t14 <f+0x14>
    2c: aa1f03e8    \tmov\tx8, xzr
    30: f8686849    \tldr\tx9, [x2, x8]
    34: f8286809    \tstr\tx9, [x0, x8]
    38: 91004109    \tadd\tx9, x8, #0x10
    3c: 91002108    \tadd\tx8, x8, #0x8
    40: eb15013f    \tcmp\tx9, x21
    44: 54ffff69    \tb.ls\t30 <f+0x30>
    48: d65f03c0    \tret
"""
        import dataclasses
        insns = [
            dataclasses.replace(i, reloc_symbol='memset') if i.mnemonic == 'bl' else i
            for i in gen.parse_flat_instructions(disasm)
        ]
        by_addr = {i.addr: idx for idx, i in enumerate(insns)}
        incoming = set()
        preds = {i.addr: set() for i in insns}
        for idx, i in enumerate(insns):
            if i.mnemonic in {'b', 'cbz', 'cbnz', 'tbz', 'tbnz'} or i.mnemonic.startswith('b.'):
                t = gen.branch_target(i.operands[-1])
                if t in by_addr:
                    incoming.add(t)
                    preds[t].add(i.addr)
            if i.mnemonic not in {'b', 'br', 'ret'} and idx + 1 < len(insns):
                preds[insns[idx + 1].addr].add(i.addr)
        plan = arm64_counted_region_plan(insns, isa=gen, incoming=incoming, predecessors=preds)
        joined = "\n".join(x for x in plan if isinstance(x, str))
        self.assertIn("bpf_for(__a64_qword_iter, 0, 15)", joined)

    def test_indexed_qword_loop_rejects_modifying_cycle(self):
        disasm = """
0000000000000000 <f>:
    0: 52800fe9     \tmov\tw21, #0x7f
    4: 910022b5     \tadd\tx21, x21, #0x8
    8: 54ffffe1     \tb.ne\t4 <f+0x4>
    c: aa1f03e8     \tmov\tx8, xzr
    10: f8686849    \tldr\tx9, [x2, x8]
    14: f8286809    \tstr\tx9, [x0, x8]
    18: 91004109    \tadd\tx9, x8, #0x10
    1c: 91002108    \tadd\tx8, x8, #0x8
    20: eb15013f    \tcmp\tx9, x21
    24: 54ffff69    \tb.ls\t10 <f+0x10>
    28: d65f03c0    \tret
"""
        insns = gen.parse_flat_instructions(disasm)
        by_addr = {i.addr: idx for idx, i in enumerate(insns)}
        incoming = set()
        preds = {i.addr: set() for i in insns}
        for idx, i in enumerate(insns):
            if i.mnemonic in {'b', 'cbz', 'cbnz', 'tbz', 'tbnz'} or i.mnemonic.startswith('b.'):
                t = gen.branch_target(i.operands[-1])
                if t in by_addr:
                    incoming.add(t)
                    preds[t].add(i.addr)
            if i.mnemonic not in {'b', 'br', 'ret'} and idx + 1 < len(insns):
                preds[insns[idx + 1].addr].add(i.addr)
        plan = arm64_counted_region_plan(insns, isa=gen, incoming=incoming, predecessors=preds)
        joined = "\n".join(x for x in plan if isinstance(x, str))
        self.assertNotIn("bpf_for(__a64_qword_iter", joined)


if __name__ == '__main__':
    unittest.main()
