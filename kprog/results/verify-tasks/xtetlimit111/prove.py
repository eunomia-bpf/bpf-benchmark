import bisect,collections,gzip,hashlib,importlib.util,json,pathlib,re,struct,sys
from elftools.elf.elffile import ELFFile
stop=int(sys.argv[1]);processed=int(sys.argv[2]);frame=int(sys.argv[3])
W=pathlib.Path('/var/tmp/kprog-worktrees/kprog-xtetlimit111'); R=pathlib.Path('/workspaces/kprog-raw/xtetlimit110'); OUT=pathlib.Path('/workspaces/kprog-raw/xtetlimit111')
spec=importlib.util.spec_from_file_location('mapping_adapter',W/'kprog/x86/trusted_specializer.py');a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
d=R/'gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX';art=json.loads((d/'artifacts.json').read_text())
ins,funcs,end,ro=a.gen.parse_native_linked_program('trusted_x86',d)
captured_states={}
original_fold=a.gen.boolean_result_fold
def capture_fold(insns, states, *args, **kwargs):
 captured_states.update(states)
 fact=original_fold(insns, states, *args, **kwargs)
 print("FOLD",fact)
 return fact
a.gen.boolean_result_fold=capture_fold
text=a.gen.render_program('trusted_x86',ins,funcs,kind='raw',exit_addr=end,rodata16=ro,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in art['maps']],kernel_functions={})

OUT.joinpath("native.json").write_text(json.dumps([dict(pc=i.addr,op=i.mnemonic,args=i.operands,effects=dict(reads=i.effects.reads,writes=i.effects.writes)) for i in ins],indent=2))
pathlib.Path("/var/tmp/kprog-tmp/xtetlimit111/render.c").write_text(text)

for i in ins:
 if i.addr in (0x2446,0x28e7):
  print("TAILCALL",i.reloc_symbol,i.reloc_target,"prototype tracked")
  regs=(*dict.fromkeys(r[0] for r in a.gen.REGS.values()), "X86_XMM0")
  print("ARGS",[(pc,{reg:(st.aliases[regs.index(reg)],st.tags[regs.index(reg)]) for reg in ("X86_RAX","X86_RDI","X86_RSI","X86_RDX","X86_RCX","X86_R8","X86_R9")}) for (_,pc),st in captured_states.items() if pc==i.addr])
