import json,sys
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-cxa-argindex');sys.path[:0]=[str(w/'kprog'),str(w/'kprog/arm64/micro-prog')]
from arm64.trusted_specializer import gen
from verifier_shaping import arm64_counted_region_plan
p=Path('/workspaces/kprog-raw/cxa-ret66/gen/arm64_qemu_corpus_19700101_000003_665543-post-fSeJSO')
functions,rodata=gen.parse_native_linked_program(gen.Bench('trusted_arm64','generic_retkprobe_event','raw'),p)
result=[]
for name,insns in functions.items():
 incoming=set();pred={}
 for i in insns:
  if not i.reloc_symbol and (i.mnemonic in {'b','bl','cbz','cbnz','tbz','tbnz'} or i.mnemonic.startswith('b.')):
   target=gen.branch_target(i.operands[-1]);incoming.add(target);pred.setdefault(target,set()).add(i.addr)
 plan=arm64_counted_region_plan(insns,isa=gen,incoming=incoming,predecessors=pred)
 headers=[dict(pc=hex(insns[x[1]].addr),source=x[2],window=[dict(pc=hex(y.addr),mnemonic=y.mnemonic,operands=y.operands) for y in insns[x[1]:x[1]+10]]) for x in plan if isinstance(x,tuple) and x[0]=='header']
 result.append(dict(function=name,headers=headers))
Path('/workspaces/kprog-raw/cxa-retinterval/candidate-plans.json').write_text(json.dumps(result,indent=2)+'\n')
for row in result:
 print(row['function'],len(row['headers']),[(x['pc'],x['source']) for x in row['headers']])

import csv
from trusted_service import normalize
from arm64.trusted_specializer import context_kind,arm64_section_map_relocations,arm64_masked_ranges
row=next(x for x in csv.reader(Path('/workspaces/kprog-raw/verify-arm64-20261202/requests.tsv').open(),delimiter='\t') if x[2]=='post-fSeJSO')
metadata=normalize(json.loads(Path(row[5]).read_text()))
functions=arm64_section_map_relocations(functions,Path(row[4]),metadata['maps'],isa=gen)
text=gen.render_program('trusted_arm64',row[3],functions,context_kind(metadata['prog_type']),rodata16=rodata,linked_exit=True,program_section=metadata['section'],trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m['map_type'],value_size=m['value_size']) for m in metadata['maps']])
text=arm64_masked_ranges(text,functions,isa=gen)
needle='ARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_LOAD, ARM64_X9, ARM64_X2, ARM64_X8, ARM64_REG_NONE, ARM64_WIDTH_8, ARM64_AUX_MEM(ARM64_X8, ARM64_MOD_UXTW, 0, 0), 0ULL);'
lines=text.splitlines();hits=[]
for n,line in enumerate(lines):
 if line.strip()==needle:hits.append(dict(line=n+1,window=lines[max(0,n-4):n+3]))
Path('/workspaces/kprog-raw/cxa-retinterval/byte-tail-windows.json').write_text(json.dumps(hits,indent=2)+'\n')
print('byte-tail source locations',[(h['line'],h['window'][-3:]) for h in hits])

from verifier_shaping import _arm64_indexed_qword_loops
insns=next(iter(functions.values()));incoming=set();pred={}
for i in insns:
 if not i.reloc_symbol and (i.mnemonic in {'b','bl','cbz','cbnz','tbz','tbnz'} or i.mnemonic.startswith('b.')):
  target=gen.branch_target(i.operands[-1]);incoming.add(target);pred.setdefault(target,set()).add(i.addr)
plan=_arm64_indexed_qword_loops(list(range(len(insns))),insns,isa=gen,incoming=incoming,predecessors=pred)
for n,item in enumerate(plan):
 if isinstance(item,tuple) and item[0]=='header' and insns[item[1]].addr==0x375c:
  selected=dict(header='0x375c',declined_byte_tail='0x3784',replacement=[str(x) for x in plan[n-4:n+15]],native=[dict(pc=hex(i.addr),mnemonic=i.mnemonic,operands=i.operands) for i in insns[item[1]-7:item[1]+12]])
  Path('/workspaces/kprog-raw/cxa-retinterval/selected-copy.json').write_text(json.dumps(selected,indent=2)+'\n')
  print('selected copy header',selected['header'],selected['replacement'][:5])
