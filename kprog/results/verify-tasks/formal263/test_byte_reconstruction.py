import sys
from pathlib import Path
from types import SimpleNamespace
from dataclasses import replace
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "x86"))
import trusted_specializer as ts
isa = ts.gen

def insn(addr, mnemonic, *operands):
    return isa.NativeInsn(addr, "", mnemonic, operands,
                          effects=SimpleNamespace(flags_written=False))

def emit(full=15, high=64, count=2, altered=None, incoming=False):
    body = [insn(1,'mov','edx','ecx'), insn(2,'and','dl',str(255 ^ full)),
            insn(3,'cmp','dl',str(high)), insn(4,'jne','0x90'),
            insn(5,'mov','edx','ecx'), insn(6,'and','dl',str(full ^ 1)),
            insn(7,'cmp','dl','2'), insn(8,'jb','0xa0'),
            insn(9,'shl','cl',str(count))]
    if altered:
        i, field, val = altered
        body[i] = replace(body[i], **{field: val})
    if incoming:
        body.append(insn(10,'jne','0x5'))
    text = ('\tX86_SIM_X86_JCC(X86_CC_NE, 0x4, 0x90, x86_l_90);\n'
            '\tX86_SIM_X86_JCC(X86_CC_B, 0x8, 0xa0, x86_l_a0);\n'
            'x86_l_9:\n'
            f'\tX86_SIM_RUN_OP(X86_OP_ALU_IMM, X86_RCX, X86_REG_NONE, '
            f'X86_WIDTH_8, X86_ALU_SHL, {count}ULL);\n')
    return ts.x86_affine_ranges(text, [body], isa=isa)

cases = matches = 0
for full in [3,7,15,31,63]:
    for count in range(1,8):
        if full << count > 255: continue
        for high in range(0,256,full+1):
            out = emit(full, high, count)
            assert f'{(high << count) & 255}U | (__x86_masked_8 << {count})' in out
            assert 'X86_CC_NE, 0x4, 0x90' in out
            matches += 1
            for byte in range(256):
                native_guard = byte & (255 ^ full) == high
                assert native_guard == (high <= byte <= high + full)
                assert ((byte & (full ^ 1)) < 2) == ((byte & full) < 2)
                if native_guard:
                    actual = ((high << count) & 255) | ((byte & full) << count)
                    assert actual == (byte << count) & 255
                cases += 1
# Alternate entry and mismatched masks/registers must retain general reconstruction.
for kwargs in [dict(incoming=True), dict(altered=(1,'operands',('dl','224'))),
               dict(altered=(0,'operands',('edx','eax'))),
               dict(altered=(3,'mnemonic','je')), dict(high=65),
               dict(altered=(2,'operands',('dh','64')))]:
    assert 'X86_SIM_L_READ_REG(X86_RCX) << 2' in emit(**kwargs)
print(f'PASS: {matches} lowering matches, {cases} byte cases, 6 fallback cases')
