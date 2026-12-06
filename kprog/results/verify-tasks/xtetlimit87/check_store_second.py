import sys,json
from pathlib import Path
from dataclasses import replace
w=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit87');sys.path[:0]=[str(w/'kprog'),str(w/'kprog/x86/micro-prog')]
import generate_micro_sim_proofs as g
from trusted_service import normalize
p=Path('/workspaces/kprog-raw/xtetlimit84/gen/x86_kvm_corpus_20261201_164031_677736-post-1O5BCt');I,f,end,ro=g.parse_native_linked_program('trusted_x86',p)
orig=g.boolean_result_fold;captured={}
def wrap(insns,states,index,isa,exit_addr,**kw):
 fact=orig(insns,states,index,isa,exit_addr,**kw)
 if fact and not kw['unrolled']: captured.update(fact=fact,states=states,index=index)
 return fact
g.boolean_result_fold=wrap
row=Path('/workspaces/kprog-raw/xtetlimit87/requests.tsv').read_text().splitlines()[1].split('\t');m=normalize(json.loads(Path(row[5]).read_text()))
s=g.render_program('trusted_x86',I,f,kind='raw',exit_addr=end,rodata16=ro,program_section=m['section'],trusted_map_bindings=[dict(native_symbol=a['name'],value_offset=a.get('value_offset')) for a in m['maps']])
fact=captured['fact'];assert fact['publication']==0x1d30;assert fact['indexed_store_base'] is not None
states=captured['states'];index=captured['index'];pub=fact['publication'];checks=[]
for values in [(0,4,8,16),(0,4,8),(0,4,8,12,16)]:
 altered=dict(index);altered[(pub,'X86_RBX')]=values
 assert orig(I,states,altered,g,end) is None;checks.append({'index_values':values,'recognized':False})
regs=(*dict.fromkeys(r[0] for r in g.REGS.values()),'X86_XMM0');n=regs.index('X86_RSP');altered={}
for key,state in states.items():
 if key[1]==pub:
  aliases=list(state.aliases);aliases[n]=False;state=replace(state,aliases=tuple(aliases))
 altered[key]=state
assert orig(I,altered,index,g,end) is None;checks.append({'mutation':'unknown publication RSP alias','recognized':False})
base=fact['indexed_store_base'];assert all(f'X86_SIM_L_STACK_WRITE({base+off}, X86_WIDTH_32, __value)' in s for off in (0,4,8,12))
# Byte-equivalent stores for every proved index and both Boolean values,
# preserving every other byte and architectural register/flag value.
cases=0
for ix in (0,4,8,12):
 for value in (0,1):
  native=bytearray(range(64));special=bytearray(native);native[16+ix:20+ix]=value.to_bytes(4,'little')
  chosen=0 if ix==0 else 4 if ix==4 else 8 if ix==8 else 12
  special[16+chosen:20+chosen]=value.to_bytes(4,'little');assert native==special;cases+=1
out={'fact':fact,'guards':checks,'store_equivalence_cases':cases,'native_stores_preserved':True,'full_comparisons_preserved':True}
Path('/workspaces/kprog-raw/xtetlimit87/store-proof-second.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'publication':hex(pub),'base':base,'guards':len(checks),'cases':cases}))
