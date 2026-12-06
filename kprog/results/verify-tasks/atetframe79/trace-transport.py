from pathlib import Path
import json,sys
exec(Path('/workspaces/kprog-raw/atetframe79/inspect-intervals.py').read_text().split('facts=obj.')[0])
from arm64_map_value_provenance import map_value_intervals
contexts={}
facts=map_value_intervals(g,insns,bindings,context_states=contexts)
records=[]
for (ctx,pc),state in contexts.items():
    if pc in {0x150,0x1ac,0x2dc,0x42c,0x4a4,0x2fc0,0x2fd8,0x2fdc,0x2fe4}:
        records.append(dict(pc=hex(pc),calls=[dict(return_pc=hex(r),target=hex(t)) for r,t in ctx],
            registers={k:v for k,v in state.items() if isinstance(k,str) and k in {'ARM64_SP','ARM64_X0','ARM64_X1','ARM64_X2','ARM64_X8','ARM64_X19','ARM64_X20','ARM64_X30','flags'}},
            cells=[dict(offset=k[1],width=k[2],value=v) for k,v in state.items() if isinstance(k,tuple)]))
r=dict(instruction_count=len(insns),context_states=len(contexts),target_contexts=sum(x['pc']=='0x2fdc' for x in records),records=records)
Path('/workspaces/kprog-raw/atetframe79/receipt/call-spill-transport.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps({k:v for k,v in r.items() if k!='records'}))
