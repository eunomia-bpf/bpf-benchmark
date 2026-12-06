import json,sys
from pathlib import Path
from dataclasses import replace
W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit89');R=Path('/workspaces/kprog-raw/xtetlimit89')
sys.path[:0]=[str(W/'kprog'),str(W/'kprog/x86/micro-prog')]
import generate_micro_sim_proofs as g
D=Path('/workspaces/kprog-raw/xtetlimit87/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
ins,func,end,ro=g.parse_native_linked_program('trusted_x86',D)
a=json.loads((D/'artifacts.json').read_text());captured=[];original=g.incoming_scalar_restore
regs=(*dict.fromkeys(r[0] for r in g.REGS.values()),'X86_XMM0')
def watch(i,states,rr,storage,words):
 result=original(i,states,rr,storage,words)
 if i.addr==0x210e:captured.append((i,states,rr,storage,words,result))
 return result
g.incoming_scalar_restore=watch
source=g.render_program('trusted_x86',ins,func,kind='raw',exit_addr=end,rodata16=ro,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in a['maps']],kernel_functions={})
i,states,rr,storage,words,result=captured[0];print({'operands':i.operands,'width':g.operand_width(i.operands[1]),'dest':g.reg_info(i.operands[0]),'mem':g.parse_mem_terms(i.operands[1]),'states':[(st.aliases[rr.index('X86_RSP')],st.tags[rr.index('X86_RSP')],st.cell_tags.get(-224),st.pointers.get(-224)) for st in states],'storage':storage,'words':words,'result':result},flush=True);assert result
checks=[]
for what in ['unknown_frame','external_frame','inconsistent_frame','pointer_cell','mixed_cell','unknown_cell','unknown_pointer','mixed_base','below_frame']:
 st=states[0];aliases=list(st.aliases);tags=list(st.tags);cells=dict(st.cell_tags);ptrs=dict(st.pointers)
 if what=='unknown_frame':aliases[rr.index('X86_RSP')]=None
 if what=='external_frame':aliases[rr.index('X86_RSP')]=False
 if what=='inconsistent_frame':aliases[rr.index('X86_RSP')]=-272
 if what=='pointer_cell':cells[-224]=1<<6;ptrs[-224]=None
 if what=='mixed_cell':cells[-224]=1|(1<<6)
 if what=='unknown_cell':cells.pop(-224)
 if what=='unknown_pointer':ptrs.pop(-224)
 if what=='mixed_base':tags[rr.index('X86_RSP')]|=2
 if what=='below_frame':aliases[rr.index('X86_RSP')]=-32
 altered=replace(st,aliases=tuple(aliases),tags=tuple(tags),cell_tags=cells,pointers=ptrs)
 assert not original(i,([st,altered] if what=='inconsistent_frame' else [altered]),rr,storage,words),what
 checks.append(what)
for what,changed in [('rsp_destination',replace(i,operands=('rsp',i.operands[1]))),('narrow_memory',replace(i,operands=(i.operands[0],i.operands[1].replace('QWORD','DWORD')))),('relocation',replace(i,reloc_symbol='other'))]:
 assert not original(changed,states,rr,storage,words),what;checks.append(what)
assert not original(i,states,rr,storage,set());checks.append('absent_saved_cell')
block=source.split('x86_l_210e:\n',1)[1].split('x86_l_',1)[0]
assert '__x86_inline_bindings.scalar_word_known=1U;' in block
out=dict(P='0x210e',storage=storage,states=len(states),source_tag=states[0].cell_tags[-224],pointer_alias=states[0].pointers[-224],RSP_alias=states[0].aliases[rr.index('X86_RSP')],RSP_tag=states[0].tags[rr.index('X86_RSP')],changed_premise_rejections=checks)
(R/'restore-premises.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
