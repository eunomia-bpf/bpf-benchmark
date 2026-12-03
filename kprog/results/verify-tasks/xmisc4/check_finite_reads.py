"""Check that finite packet choices select one fixed-offset read."""
from pathlib import Path
import json, subprocess, sys
root = Path(__file__).resolve().parents[4]
tool = root / 'runner/build-llvmbpf/native_loader/packet-bounds'
scratch = Path(sys.argv[1]); scratch.mkdir(parents=True, exist_ok=True)
results = {}
for name, expr, field, expected in [
    ('bool', 'shl i64 %bit, 2', 76, 1),
    ('nonzero_low', 'or i64 %bit, 4', 76, 1),
    ('barrier_bool', 'shl i64 %wide, 2', 76, 1),
    ('truncation', 'shl i64 %wide, 2', 76, 0),
    ('freeze_unknown', 'freeze i64 %input', 76, 0),
    ('two_bits', 'and i64 %input, 3', 76, 0),
    ('foreign_field', 'shl i64 %bit, 2', 80, 0),
]:
    prologue = ''
    if name in ('barrier_bool', 'truncation'):
        initial = '%bit' if name == 'barrier_bool' else '%input'
        prologue = f'''
 %narrow = trunc i64 {initial} to i32
 %tied = call i32 asm "", "=r,0"(i32 %narrow)
 %alu32 = call i32 asm sideeffect "$0 = $0", "=w,0"(i32 %tied)
 %wide = zext i32 %alu32 to i64
'''
    text = f'''target triple = "bpfel"
define i64 @f(ptr %ctx, i64 %input) section "classifier" {{
 %data = call i64 asm sideeffect "$0 = *(u32 *)($1 + $2)", "=r,r,i,~{{memory}}"(ptr %ctx, i64 {field})
 %bit = and i64 %input, 1
 {prologue}
 %choice = {expr}
 %offset = add i64 %choice, 26
 %addr = add i64 %data, %offset
 %pointer = inttoptr i64 %addr to ptr
 %value = call i64 asm sideeffect "$0 = *(u32 *)($1 + 0)", "=r,r,~{{memory}}"(ptr %pointer)
 ret i64 %value
}}
'''
    src = scratch / (name + '.ll'); src.write_text(text)
    out = scratch / (name + '.bc')
    run = subprocess.run([str(tool), str(src), '-o', str(out)], capture_output=True, text=True, stdin=subprocess.DEVNULL)
    assert run.returncode == 0, run.stderr
    assert f'finite packet reads split={expected}' in run.stderr, run.stderr
    ir = subprocess.check_output(['llvm-dis-18', str(out), '-o', '-'], text=True, stdin=subprocess.DEVNULL)
    if expected:
        assert 'if $2 == $3 goto +2' in ir and 'goto +1' in ir
        assert '=&r,r,r,i,i,i,~{memory}' in ir
    subprocess.run(['llc-18', '-march=bpf', '-mcpu=v4', '-filetype=obj', str(out), '-o', str(scratch / (name + '.o'))], check=True, stdin=subprocess.DEVNULL)
    results[name] = expected
print(json.dumps(results, sort_keys=True))
