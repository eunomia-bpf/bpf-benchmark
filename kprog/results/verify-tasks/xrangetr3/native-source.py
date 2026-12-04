exec(open('/workspaces/kprog-raw/xrangetr3/analyze.py').read().split("scope={'deque':deque}")[0])
for post,lo,hi in [('post-nQ2pqw',0xd18,0xd50),('post-6ZvgvX',0xc9f,0xcb9),('post-6ZvgvX',0xdd0,0xe10)]:
 insns,_,_,_=a.gen.parse_native_linked_program('trusted_x86',Path('/workspaces/kprog-raw/xrangetr2/current')/('x86_kvm_corpus_20261201_143829_608812-'+post))
 print(post)
 for i in insns:
  if lo<=i.addr<hi:print(hex(i.addr),i.mnemonic,','.join(i.operands))
