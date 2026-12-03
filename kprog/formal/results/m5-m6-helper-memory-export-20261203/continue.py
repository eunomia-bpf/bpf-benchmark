from pathlib import Path
f=Path('/workspaces/repository/kprog/formal');d=Path('/workspaces/kprog-raw/formal73')
p=f/'c/X86Memory.c';text=p.read_text();(d/'X86Memory-before.c').write_text(text)
a=(f/'c/X86Helpers.c').read_text();block=a[a.index('/* Share the production pointer'):a.index('\n#define KPROG_X86_HELPER')]
old='#define X86_SIM_L_REG_TAG(REG) tag_of(state,REG)\n'
assert text.count(old)==1
p.write_text(text.replace(old,old+block+'\n'))
