from pathlib import Path
import sys,json,dataclasses,collections
W=Path(sys.argv[1]);R=Path('/workspaces/kprog-raw/xlsframe104')
sys.path.insert(0,str(W/'kprog/x86'))
import trusted_specializer as t
G=t.gen
O=Path('/workspaces/kprog-raw/xlsframe101/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v')
ins,functions,end,ro=G.parse_native_linked_program('trusted_x86',O)
regs=(*dict.fromkeys(r[0] for r in G.REGS.values()),'X86_XMM0');ri={r:n for n,r in enumerate(regs)}
watch={0x74d6,0x74da};edges={};states={};captured={}
def encode(v):
 if dataclasses.is_dataclass(v):return dict(type=type(v).__name__,**{k:encode(x) for k,x in dataclasses.asdict(v).items()})
 if isinstance(v,dict):return {str(k):encode(x) for k,x in v.items()}
 if isinstance(v,(set,frozenset,tuple,list)):return [encode(x) for x in v]
 return v
def selected(s):
 sp=s.aliases[ri['X86_RSP']]
 return dict(rsp=encode(sp),rsp_tags=s.tags[ri['X86_RSP']],slots={str(sp+d):dict(alias=encode(s.pointers.get(sp+d,'absent')),cell_tags=s.cell_tags.get(sp+d,'absent'),defined_mask=hex(sum(s.opaque.get(sp+d+j,255)<<(8*j) for j in range(8)))) for d in (0,8)} if type(sp)is int else {},regs={r:dict(alias=encode(s.aliases[ri[r]]),constant=s.constants[ri[r]],tags=s.tags[ri[r]]) for r in ('X86_RAX','X86_R13')})
def profile(f,event,arg):
 if event=='call' and f.f_code.co_name=='push' and f.f_code.co_filename.endswith('/x86_abi.py'):
  v=f.f_locals
  if v['addr'] in watch:
   key=(tuple(v['context']),v['current_pc'],v['addr']);edges[key]=selected(v['state'])
original=G.check_definedness
def check(*a,**kw):
 captured['ins']=a[0];captured['targets']=a[1];captured['exit']=a[2]
 sys.setprofile(profile)
 try:result=original(*a,**kw)
 finally:sys.setprofile(None)
 states.update(kw['incoming_states']);captured['extent']=result
 return result
G.check_definedness=check
text=G.render_program('trusted_x86',ins,functions,kind='raw',exit_addr=end,rodata16=ro,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in json.loads((O/'artifacts.json').read_text())['maps']])
# Rendered C is a build product only.
Path('/var/tmp/kprog-tmp/xlsframe104/retained.c').write_text(text)
rows=[dict(context=encode(c),predecessor=hex(p),target=hex(q),state=s) for (c,p,q),s in sorted(edges.items())]
result=dict(source_commit='86633ed65f288a98bda0aaf0977b61cc07244315',stack_extent=captured['extent'],native_instructions=len(ins),edges=rows,incoming=[dict(context=encode(c),pc=hex(p),state=selected(s)) for (c,p),s in states.items() if p in watch])
(R/'stack-evidence.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(extent=result['stack_extent'],edge_states=len(rows),incoming_states=len(result['incoming']))))
# Compact proof inputs for further reaching-store analysis.
(R/'native-facts.json').write_text(json.dumps([dict(P=i.addr,op=i.mnemonic,args=i.operands,raw=i.raw,reloc=i.reloc_symbol,states=[encode(s) for (c,p),s in states.items() if p==i.addr]) for i in captured['ins']],indent=2)+'\n')
