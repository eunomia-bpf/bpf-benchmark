from pathlib import Path
import sys,json
sys.path.insert(0,str(Path.cwd()/'kprog/x86'))
import trusted_specializer as t
G=t.gen;O=Path('/workspaces/kprog-raw/xlsframe112/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v')
ins,fn,end,ro=G.parse_native_linked_program('trusted_x86',O)
by={i.addr:i for i in ins};nxt={a.addr:b.addr for a,b in zip(ins,ins[1:])}
reg='X86_R14';mask=0xffffffff00000000;q=[(0x34a4,mask)];seen=set();kills=[];uses=[];edges=[]
while q:
 pc,bits=q.pop()
 if (pc,bits) in seen:continue
 seen.add((pc,bits));i=by[pc];e=i.effects
 assert e is not None
 read=dict(e.reads).get(reg,0)&bits
 if read:uses.append(dict(P=hex(pc),instruction=i.raw,bits=hex(read)))
 rem=bits&~dict(e.writes).get(reg,0)
 if rem!=bits:kills.append(dict(P=hex(pc),instruction=i.raw,killed_bits=hex(bits^rem)))
 if not rem:continue
 if i.mnemonic in ['call','ret']:edges.append(dict(P=hex(pc),instruction=i.raw));continue
 children=[nxt.get(pc,end)]
 if i.mnemonic.startswith('j'):
  target=i.reloc_target if i.reloc_target is not None else G.branch_target(i.operands[0]);children=[target]+([] if i.mnemonic=='jmp' else children)
 for c in children:
  if c in by:q.append((c,rem))
  else:edges.append(dict(P=hex(pc),target=hex(c)))
x=dict(native_register=reg,loaded_at='0x349f',loaded_from='[rsp+0x10]',bits=hex(mask),visited_instructions=len(seen),reads_before_overwrite=uses,observable_boundaries_before_overwrite=edges,overwrites=kills,native_slice=[dict(P=hex(i.addr),instruction=i.raw) for i in ins if 0x1b37<=i.addr<0x1b7f or 0x3497<=i.addr<0x34a9 or 0x350b<=i.addr<=0x3529])
assert not uses and not edges
Path('/workspaces/kprog-raw/xlsframe114/native-upper-bits.json').write_text(json.dumps(x,indent=2)+'\n')
print('Upper 32 bits: 17 native instructions, zero reads or observable boundaries before overwrite')
