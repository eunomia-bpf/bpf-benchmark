exec(open('/workspaces/kprog-raw/xrangetr3/analyze.py').read().split("scope={'deque':deque}")[0])
R=Path('/workspaces/kprog-raw/xrangetr3');lines=[]
for post in ('post-1JRXvY','post-nQ2pqw'):
 insns,_,exit_,_=a.gen.parse_native_linked_program('trusted_x86',R/'baseline'/('x86_kvm_corpus_20261201_143829_608812-'+post));states={};a.gen.check_definedness(insns,{},exit_,a.gen,incoming_states=states,packet_abi=False)
 ri={r:n for n,r in enumerate(dict.fromkeys(r[0] for r in a.gen.REGS.values()))};lines.append(post)
 for idx,i in enumerate(insns):
  if i.mnemonic=='mov' and i.operands[0]=='QWORD PTR [rsp+0x10]':
   for j in insns[max(0,idx-2):idx+2]:lines.append(f'{j.addr:#x}: {j.mnemonic} '+', '.join(j.operands))
 for pc in ([0xc4c,0x140e,0x141c,0x14ad,0x1718] if post=='post-1JRXvY' else [0xf34,0xf42,0xfe5,0x1244]):
  s=next(v for (c,p),v in states.items() if p==pc);lines.append(f'{pc:#x} '+str({r:(s.aliases[ri[r]],s.tags[ri[r]]) for r in ('X86_RDI','X86_R13','X86_R14')}))
(R/'receipt/spill-evidence.txt').write_text('\n'.join(lines)+'\n');print('spill evidence',len(lines),'lines')
