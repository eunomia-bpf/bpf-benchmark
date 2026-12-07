import importlib.util,sys,subprocess,struct,json
from pathlib import Path
from elftools.elf.elffile import ELFFile
W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper181');sys.path.insert(0,str(W/'kprog'))
s=importlib.util.spec_from_file_location('shaping',W/'kprog/verifier_shaping.py');g=importlib.util.module_from_spec(s);s.loader.exec_module(g)
h=Path('/workspaces/repository/vendor/libbpf/src/bpf_helpers.h').read_text();start=h.index('#define bpf_for(');old=h[start:h.index('#endif',start)]
c='struct bpf_iter_num { long long opaque; };\nextern int bpf_iter_num_new(struct bpf_iter_num *,int,int);\nextern int *bpf_iter_num_next(struct bpf_iter_num *);\nextern void bpf_iter_num_destroy(struct bpf_iter_num *);\n'+old
for name,header in [('original','bpf_for(position,0,bound) {'),('changed',g.x86_masked_copy_iterator('position','bound'))]:
 c+='int '+name+'(unsigned bound) { unsigned sum=0; int position; bound &= 511; '+header+'sum += ((unsigned)position & 511U); } return sum; }\n'
P=Path('/var/tmp/kprog-tmp/copyhelper182');(P/'iterator-lowering.c').write_text(c)
subprocess.run(['clang-18','-target','bpf','-O2','-g','-c',str(P/'iterator-lowering.c'),'-o',str(P/'iterator-lowering.o')],check=True,stdin=subprocess.DEVNULL)
with (P/'iterator-lowering.o').open('rb') as f:
 e=ELFFile(f);sy=e.get_section_by_name('.symtab');code=e.get_section_by_name('.text').data();out={}
 for name in ['original','changed']:
  sym=sy.get_symbol_by_name(name)[0];data=code[sym['st_value']:sym['st_value']+sym['st_size']]
  ops=[struct.unpack_from('<BBhi',data,i)[0] for i in range(0,len(data),8)]
  out[name]=dict(instructions=len(ops),conditional_branches=sum(op&7 in (5,6) and op&0xf0 not in (0,0x80,0x90) for op in ops))
assert out['changed']['conditional_branches']<out['original']['conditional_branches'],out
print(json.dumps(out))
