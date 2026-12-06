import bisect,collections,gzip,hashlib,importlib.util,json,pathlib,re,struct,sys
from elftools.elf.elffile import ELFFile
stop=int(sys.argv[1]);processed=int(sys.argv[2]);frame=int(sys.argv[3])
W=pathlib.Path('/var/tmp/kprog-worktrees/kprog-xtetlimit107'); R=pathlib.Path('/workspaces/kprog-raw/xtetlimit105'); OUT=pathlib.Path('/workspaces/kprog-raw/xtetlimit107')
spec=importlib.util.spec_from_file_location('mapping_adapter',W/'kprog/x86/trusted_specializer.py');a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
d=R/'gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX';art=json.loads((d/'artifacts.json').read_text())
ins,funcs,end,ro=a.gen.parse_native_linked_program('trusted_x86',d)
captured_states={}
original_fold=a.gen.boolean_result_fold
def capture_fold(insns, states, *args, **kwargs):
 captured_states.update(states)
 return original_fold(insns, states, *args, **kwargs)
a.gen.boolean_result_fold=capture_fold
text=a.gen.render_program('trusted_x86',ins,funcs,kind='raw',exit_addr=end,rodata16=ro,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in art['maps']],kernel_functions={})
text=a.x86_affine_ranges(text,[ins,*funcs.values()],isa=a.gen)
text=text.replace('#include "../x86_sim_local_bpf.h"','#include '+json.dumps(str(W/'kprog/x86/x86_sim_local_bpf.h')))
text=text.replace('\nx86_l_','\n'+'\n'.join(a.x86_range_identity_declarations())+'x86_l_',1)
selected=a.gen.scalar_register_comparisons([*ins,*(q for v in funcs.values() for q in v)],captured_states,isa=a.gen)
word=[pc for pc,v in selected.items() if v[2]==32]
assert 0x22ab in word
actual=text.count('__x86_zf = x86_sim_bpf_zero_flag32((__u32)(__lhs - __rhs));')
emitted=[]; folded=[]
for pc in word:
 marker=f'/* 0x{pc:x}:'
 pos=text.find(marker)
 if pos<0 or 'scalar operands in every context.' not in text[pos:text.find('*/',pos)]:
  folded.append(hex(pc));continue
 body=text[pos:text.index('}',pos)+1]
 assert 'x86_sim_bpf_zero_flag32((__u32)(__lhs - __rhs))' in body,hex(pc)
 emitted.append(pc)
assert actual==len(emitted),(actual,len(emitted))
start=text.index('/* 0x22ab:');block=text[start:text.index('}',start)+1]
assert 'X86_SIM_L_SET_SUB_FLAGS' in block and 'x86_sim_bpf_zero_flag32((__u32)(__lhs - __rhs))' in block
(OUT/'selection-tests.json').write_text(json.dumps(dict(selected_word_comparisons=len(word),emitted_word_comparisons=len(emitted),folded_elsewhere=folded,actual_zero_flag_sites=actual,measured_PC='0x22ab',all_other_flags_retained=True),indent=2)+'\n')
print('source selection checks passed')
