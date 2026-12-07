import json, sys, time
from pathlib import Path
sys.path.insert(0, '/var/tmp/kprog-worktrees/kprog-xtetlimit197/kprog/x86/micro-prog')
from x86_cell_equality import Cell, BoundedEquality, PendingPublication, CellEqualities
fact = BoundedEquality(Cell(-168,8), Cell(-200,8), Cell(-160,4), 0,4095)
state = CellEqualities(pending=frozenset({PendingPublication(fact,'X86_RSI',0x9cf)}))
rows=[]
for n in range(1,13):
    start=time.monotonic()
    state=state.branch(n,True).join(state.branch(n,False))
    rows.append({'branches':n,'paths':len(state.leaves()),'distinct_leaf_domains':len(set(leaf for _,leaf in state.leaves())),'seconds':round(time.monotonic()-start,6)})
forgotten=state.forget_memory()
result={'source_commit':'xtetlimit197 candidate before commit','input':'identical pending fact on both outcomes of twelve distinct native branches','rows':rows,'after_forget_memory':{'paths':len(forgotten.leaves()),'distinct_leaf_domains':len(set(leaf for _,leaf in forgotten.leaves())),'stable':len(forgotten.stable),'pending':len(forgotten.pending)}}
Path('/workspaces/kprog-raw/xtetlimit197/partition-growth.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'first':rows[0],'last':rows[-1],'after_forget_memory':result['after_forget_memory']}))
