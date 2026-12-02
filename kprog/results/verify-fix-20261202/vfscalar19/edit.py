from pathlib import Path
import runpy
runpy.run_path('kprog/results/verify-fix-20261202/vfscalar16/context-edit.py')
p=Path('kprog/x86/micro-prog/x86_abi.py');s=p.read_text()
a='            if stack_value_offsets is not None and size == 8 and push_tags & ~TAG_SCALAR:\n'
b='            if stack_value_offsets is not None and size == 8:\n'
assert s.count(a)==1;s=s.replace(a,b)
s=s.replace('            push_tags = loaded_tags(args[0]) if decode.is_mem(args[0]) else tag_of(args[0])\n','')
p.write_text(s)
