from pathlib import Path

p = Path('kprog/x86/micro-prog/x86_abi.py')
s = p.read_text()
old = '            pointers[at] = pointer\n'
new = old + '            push_tags = loaded_tags(args[0]) if decode.is_mem(args[0]) else tag_of(args[0])\n            if stack_value_offsets is not None and size == 8 and push_tags & ~TAG_SCALAR:\n                stack_value_offsets.add(at if type(alias[rsp]) is int else None)\n'
assert s.count(old) == 1
p.write_text(s.replace(old, new))

p = Path('kprog/x86/x86_sim_local_bpf.h')
s = p.read_text()
start = s.index('#define X86_SIM_L_EXEC_PUSH_POP_STEP(')
end = s.index('#define X86_SIM_L_EXEC_PUSH(', start)
old = s[start:end]
body = old
def block(lines):
    return ''.join('            ' + line + ' ' + chr(92) + '\n' for line in lines)
push = next(line for line in body.splitlines(True) if '__x86_l_pp_width, __x86_l_pp_value);' in line)
body = body.replace(push, push + block([
    'X86_SIM_L_STACK_VALUES_SAVE(',
    '    X86_SIM_L_STACK_INDEX((__s64)(long)__x86_rsp.ptr), __x86_l_pp_width,',
    '    (SRC)==X86_RSP ? X86_SIM_L_STACK_PTR((__s64)(__x86_l_pp_value-__x86_native_stack_base)) : X86_SIM_L_READ_REG_PTR(SRC),',
    '    (SRC)==X86_RSP ? X86_SIM_TAG_STACK : X86_SIM_L_REG_TAG(SRC));',
]))
read = next(line for line in body.splitlines(True) if line.strip().startswith('__x86_l_pp_width);'))
body = body.replace(read, read + block([
    'struct x86_sim_stack_value __x86_pp_saved=X86_SIM_L_STACK_VALUES_READ(',
    '    X86_SIM_L_STACK_INDEX((__s64)(long)__x86_rsp.ptr), __x86_l_pp_width);',
]))
write = next(line for line in body.splitlines(True) if '__x86_l_pp_value, __x86_l_pp_width);' in line)
body = body.replace(write, write + block([
    'if (__x86_l_pp_width==X86_WIDTH_64 && (DST)!=X86_RSP && __x86_pp_saved.tag!=X86_SIM_TAG_SCALAR)',
    '    X86_SIM_L_WRITE_REG_PTR_TAG((DST), __x86_pp_saved.pointer,',
    '        __x86_pp_saved.tag==X86_SIM_TAG_SPILLED_SCALAR ? X86_SIM_TAG_SCALAR : __x86_pp_saved.tag);',
]))
p.write_text(s[:start] + body + s[end:])
