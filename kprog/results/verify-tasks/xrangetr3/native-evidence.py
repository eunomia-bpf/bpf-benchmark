exec(open('/workspaces/kprog-raw/xrangetr3/analyze.py').read().split("scope={'deque':deque}")[0])
R=Path('/workspaces/kprog-raw/xrangetr3');O=R/'receipt'
for post,centers in [('post-1JRXvY',[0xf58,0xff0,0x1071,0x10bf,0x11e4,0x1207,0x140e,0x141c,0x1432,0x14ad,0x14de,0x1525,0x1718]),('post-nQ2pqw',[0xd1e,0xd3c,0xf34,0xf42,0xf58,0xfe5,0x101f,0x1244]),('post-6ZvgvX',[0xcad,0xcb0,0xddb,0xdf8])]:
 root=R/'baseline'/('x86_kvm_corpus_20261201_143829_608812-'+post)
 insns,_,exit_,_=a.gen.parse_native_linked_program('trusted_x86',root);states={};a.gen.check_definedness(insns,{},exit_,a.gen,incoming_states=states,packet_abi=False)
 ri={r:n for n,r in enumerate(dict.fromkeys(r[0] for r in a.gen.REGS.values()))};lines=[];keep=set()
 for idx,i in enumerate(insns):
  if i.addr in centers:keep.update(range(max(0,idx-2),min(len(insns),idx+7)))
 for idx in sorted(keep):
  i=insns[idx];lines.append(f'{i.addr:#x}: {i.mnemonic} '+', '.join(i.operands))
  if i.addr in centers:
   s=states.get(((),i.addr)) or next((v for (c,p),v in states.items() if p==i.addr),None)
   if s:lines.append('  pointers '+str({r:(s.aliases[ri[r]],s.tags[ri[r]]) for r in ('X86_RSP','X86_RDI','X86_R13','X86_R14')}))
 (O/(post+'.native-evidence.txt')).write_text('\n'.join(lines)+'\n');print(post,len(lines),'native evidence lines')
