"""CMP/TEST of a RIP-relative data operand reads the relocated address and sets the memory compare flags."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'x86'))
import trusted_specializer as spec
G = spec.gen


def rip(mnemonic, rhs, symbol='section:SectionIndex(318):.bss', offset=18, reloc='R_X86_64_PC32'):
    raw = f'{mnemonic}    BYTE PTR [rip+0x0],{rhs}'
    return G.NativeInsn(0x789, raw, mnemonic, ('BYTE PTR [rip+0x0]', rhs),
                        reloc_symbol=symbol, reloc_type=reloc, symbol_offset=offset)


def lowered(insn, idents=None):
    lines = []
    G.calls.append_branch_or_ret(lines, insn, set(), rodata_idents=idents or {})
    return '\n'.join(lines)


class RipCompare(unittest.TestCase):
    def test_cmp_reads_relocated_byte(self):
        # Before: encode() raised "unresolved PC-relative data instruction" and B generation failed.
        out = lowered(rip('cmp', '0x0'), {'section:SectionIndex(318):.bss': '__x86_bss'})
        self.assertIn('X86_SIM_L_READ_MEM_VALUE(X86_REG_NONE, X86_MEM_AUX(X86_REG_NONE, 0), '
                      '((__u64)(long)((__u8 *)(__x86_bss) + (18))), X86_WIDTH_8, 0)', out)
        self.assertIn('X86_SIM_L_SET_SUB_FLAGS(__rip_left, __rip_right, __rip_value, X86_WIDTH_8);', out)
        self.assertIn('__rip_left - __rip_right', out)
        # Signed-less-than relation of the memory CMP step.
        self.assertIn('__x86_of = __x86_sf ^ ((__s64)x86_sign_extend(__rip_left, X86_WIDTH_8)', out)

    def test_test_sets_logic_flags(self):
        out = lowered(rip('test', '0x4'))
        self.assertIn('__rip_left & __rip_right', out)
        self.assertIn('X86_SIM_L_SET_LOGIC_FLAGS(__rip_value, X86_WIDTH_8);', out)
        self.assertNotIn('__x86_of', out)

    def test_helper_and_got_forms_are_not_data_reads(self):
        # A helper symbol or a GOT slot is not a data operand; the generic path still decides.
        with self.assertRaises(ValueError):
            lowered(rip('cmp', '0x0', symbol='bpf_map_lookup_elem'))
        with self.assertRaises(ValueError):
            lowered(rip('cmp', '0x0', reloc='R_X86_64_REX_GOTPCRELX'))


    def test_store_targets_relocated_object(self):
        # Before: the store was encoded with displacement 0 and no relocation, so B wrote address 0.
        insn = G.NativeInsn(0x890, 'mov    BYTE PTR [rip+0x0],0x1', 'mov', ('BYTE PTR [rip+0x0]', '0x1'),
                            reloc_symbol='section:SectionIndex(318):.bss', reloc_type='R_X86_64_PC32', symbol_offset=18)
        out = lowered(insn, {'section:SectionIndex(318):.bss': '__x86_bss'})
        self.assertIn('asm volatile("*(u8 *)(%0 + 0) = %1" :: "r"((__u64)(((__u64)(long)((__u8 *)(__x86_bss) + (18))))), '
                      '"r"((__u64)(1ULL)) : "memory");', out)
        with self.assertRaisesRegex(ValueError, 'unresolved PC-relative data store'):
            G.encode(insn, {})


if __name__ == '__main__':
    unittest.main()
