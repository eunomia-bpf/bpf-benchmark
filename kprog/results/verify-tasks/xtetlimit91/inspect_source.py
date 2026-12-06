import json,sys
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit91');R=Path('/workspaces/kprog-raw/xtetlimit91')
sys.path[:0]=[str(W/'kprog'),str(W/'kprog/x86/micro-prog')]
import generate_micro_sim_proofs as g
D=Path('/workspaces/kprog-raw/xtetlimit89/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
ins,func,end,ro=g.parse_native_linked_program('trusted_x86',D)
a=json.loads((D/'artifacts.json').read_text());capture={};original=g.check_definedness
def watch(*args,**kw):
 result=original(*args,**kw);capture.update(kw);capture['stack_bytes']=result;return result
g.check_definedness=watch
source=g.render_program('trusted_x86',ins,func,kind='raw',exit_addr=end,rodata16=ro,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in a['maps']],kernel_functions={})
regs=(*dict.fromkeys(r[0] for r in g.REGS.values()),'X86_XMM0');out=[];by_pc={i.addr:i for i in ins}
for (ctx,pc),st in capture['incoming_states'].items():
 i=by_pc.get(pc)
 if i is None or i.mnemonic!='mov' or len(i.operands)!=2:continue
 mem=next((o for o in i.operands if g.is_mem(o)),None)
 if not mem:continue
 base,index,scale,disp=g.parse_mem_terms(mem)
 if disp>=1<<63:disp-=1<<64
 if base!='X86_RSP' or index!='X86_REG_NONE':continue
 origin=st.aliases[regs.index(base)]
 if type(origin)!=int:continue
 at=origin+disp
 if at==-144:
  src=g.reg_info(i.operands[1]);out.append(dict(P=hex(pc),operands=i.operands,src_tag=st.tags[regs.index(src[0])] if src else None,cell_tag=st.cell_tags.get(at),cell_alias=str(st.pointers.get(at)),RSP=origin))
(R/'cell-accesses.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(dict(stack_bytes=capture['stack_bytes'],accesses=out)))

counts={}
for (ctx,pc),st in capture['incoming_states'].items():
 i=by_pc.get(pc)
 if i is None or i.mnemonic!='mov' or len(i.operands)!=2 or not g.is_mem(i.operands[0]) or g.operand_width(i.operands[0])!=64:continue
 src=g.reg_info(i.operands[1])
 if not src:continue
 tag=st.tags[regs.index(src[0])]
 if not tag&1 or tag==1:continue
 base,index,scale,disp=g.parse_mem_terms(i.operands[0])
 if disp>=1<<63:disp-=1<<64
 if base!='X86_RSP' or index!='X86_REG_NONE':continue
 origin=st.aliases[regs.index(base)]
 if type(origin)==int:counts[origin+disp]=counts.get(origin+disp,0)+1
print('mixed stores',counts)

reads={at:[] for at in counts}
for (ctx,pc),st in capture['incoming_states'].items():
 i=by_pc.get(pc)
 if i is None or i.mnemonic!='mov' or len(i.operands)!=2 or not g.is_mem(i.operands[1]) or g.operand_width(i.operands[1])!=64:continue
 base,index,scale,disp=g.parse_mem_terms(i.operands[1])
 if disp>=1<<63:disp-=1<<64
 if base!='X86_RSP' or index!='X86_REG_NONE':continue
 origin=st.aliases[regs.index(base)]
 if type(origin)==int and origin+disp in reads:reads[origin+disp].append(hex(pc))
print('mixed reads',{k:len(set(v)) for k,v in reads.items()})

hist={}
for (ctx,pc),st in capture['incoming_states'].items():
 i=by_pc.get(pc)
 if not i or i.mnemonic!='mov' or len(i.operands)!=2 or not g.is_mem(i.operands[1]):continue
 base,index,scale,disp=g.parse_mem_terms(i.operands[1])
 if disp>=1<<63:disp-=1<<64
 if base!='X86_RSP' or index!='X86_REG_NONE':continue
 origin=st.aliases[regs.index(base)]
 if type(origin)==int and origin+disp in reads:
  at=origin+disp;key=str(st.cell_tags.get(at));hist.setdefault(at,{})[key]=hist.setdefault(at,{}).get(key,0)+1
print('read tags',hist)

from dataclasses import replace
words=[int(x.split(')')[0]) for x in source.split('#define X86_SIM_STACK_VALUE_WORDS(M) ',1)[1].split('\n',1)[0].split('M(')[1:]]
chosen=g.split_saved_word(ins,capture['incoming_states'],regs,280,words)
assert chosen==17,chosen
checks=[]
assert g.split_saved_word(ins,capture['incoming_states'],regs,280,[]) is None;checks.append('absent_saved_cells')
assert g.split_saved_word([],capture['incoming_states'],regs,280,words) is None;checks.append('absent_instructions')
for name,alter in [('unknown_frame',None),('external_frame',False),('outside_frame',0)]:
 states={}
 for k,st in capture['incoming_states'].items():
  aa=list(st.aliases);aa[regs.index('X86_RSP')]=alter;states[k]=replace(st,aliases=tuple(aa))
 assert g.split_saved_word(ins,states,regs,280,words) is None,name
 checks.append(name)
for name,tag in [('only_scalar',1),('only_pointer',64)]:
 states={k:replace(st,tags=tuple(tag for _ in st.tags)) for k,st in capture['incoming_states'].items()}
 assert g.split_saved_word(ins,states,regs,280,words) is None,name
 checks.append(name)
out=dict(selected_word=chosen,native_offset=chosen*8-280,changed_premise_rejections=checks,source_define=[l for l in source.splitlines() if l.startswith('#define X86_SIM_STACK_SPLIT_WORD')])
(R/'selection-premises.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
