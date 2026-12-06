import sys,json,types,subprocess,os
from pathlib import Path
W=Path(os.environ.get('KPROG_SOURCE','/workspaces/repository'));R=Path('/workspaces/kprog-raw/aframe197')
sys.path[:0]=[str(W/'kprog'),str(W/'kprog/arm64')]
import trusted_specializer as a
from verifier_shaping import append_bounded_copy
r=(R/'requests.tsv').read_text().rstrip('\n').split('\t')
f,_=a.gen.parse_native_linked_program(a.gen.Bench('trusted_arm64',r[3],'raw'),Path('/workspaces/kprog-raw/aframe180/gen')/(r[0]+'-'+r[2]))
body=next(iter(f.values())); incoming=set();parents={}
for i in body:
 if i.mnemonic in {'b','bl','cbz','cbnz','tbz','tbnz'} or i.mnemonic.startswith('b.'):
  if not i.reloc_symbol:
   t=a.gen.branch_target(i.operands[-1]);incoming.add(t);parents.setdefault(t,set()).add(i.addr)
maximum=[None]*31;maximum[13]=4095
states={(0,0x3840):types.SimpleNamespace(maxima=maximum)}
lines=[];fused=set();assert append_bounded_copy(lines,next(n for n,i in enumerate(body) if i.addr==0x3844),fused,isa=a.gen,insns=body,incoming=incoming,headlen_incoming=parents,all_addrs={i.addr for i in body},source_states=states)
text='\n'.join(lines);(R/'lowering.c.txt').write_text(text+'\n')
assert text.index('ARM64_SIM_L_COPY_SCALAR8_INTO')<text.index('bpf_for')
assert 'ARM64_X25' not in text
(R/'matched.json').write_text(json.dumps(dict(request=r[2],fused=[hex(x) for x in sorted(fused)],maximum=4094),indent=2)+'\n')
print('matched native copy; proved-interval path attempts invariant-coordinate copy first; x25 untouched')
