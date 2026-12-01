import json,sys
from pathlib import Path
from elftools.elf.elffile import ELFFile
old=Path('/var/tmp/kprog-tmp/armroot/old/build/arm64/stage');new=Path('/workspaces/repository/vendor/build/native-bpf/arm64/stage')
def code(p):
    with p.open('rb') as f:
        e=ELFFile(f);out={}
        for s in e.iter_sections():
            if s['sh_flags']&2 and s['sh_type']!=8: out[s.name]=s.data()
            elif s['sh_type'] in(4,9) and (s.name.startswith('.rela.') or s.name.startswith('.rel.')) and 'debug' not in s.name and 'llvm' not in s.name: out[s.name]=s.data()
        syms=e.get_section_by_name('.symtab');out['_syms']=sorted((s.name,s['st_size'],s['st_value']) for s in syms.iter_symbols())
        return out
eq=[];ne=[]
for p in sorted(old.rglob('*.native.o')):
    r=p.relative_to(old);n=new/r
    a,b=code(p),code(n)
    (eq if a==b else ne).append((str(r),[k for k in set(a)|set(b) if a.get(k)!=b.get(k)]))
print(len(eq),'code-equal;',len(ne),'differ');
for x in ne:print(x)
