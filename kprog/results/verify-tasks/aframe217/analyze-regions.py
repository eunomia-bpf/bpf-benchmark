from pathlib import Path
import sys, json, importlib.util, collections, time

root = Path('/var/tmp/kprog-worktrees/kprog-aframe217')
raw = Path('/workspaces/kprog-raw/aframe217')
sys.path[:0] = [str(root/'kprog/arm64/micro-prog'), str(root/'kprog')]
spec = importlib.util.spec_from_file_location('region_decode', root/'kprog/arm64/micro-prog/generate_micro_sim_proofs.py')
g = importlib.util.module_from_spec(spec); sys.modules[spec.name] = g; spec.loader.exec_module(g)
rows = json.loads(Path('/workspaces/kprog-raw/aframe216/native-instructions.json').read_text())
insns = [g.NativeInsn(x['addr'], x['mnemonic'], tuple(x['operands']), x['mnemonic']+' '+', '.join(x['operands']), x['reloc_symbol']) for x in rows]
access = {}; states = {}; reads = set()
start = time.monotonic()
layout = g.collect_layout(insns, g.calls.indirect_targets(insns), g, stack_reads=reads, stack_accesses=access, source_states=states)
edges = {pc: set(v['successors']) for pc,v in access.items()}
exit = -1
edges[exit] = set()
for pc in list(edges):
    if pc != exit and not edges[pc]: edges[pc].add(exit)
pred = {pc:set() for pc in edges}
for pc, ds in edges.items():
    for d in ds: pred[d].add(pc)

def dominators(graph, rev, entry):
    seen = {entry}; post = []; work = [(entry, iter(sorted(graph[entry])))]
    while work:
        pc, it = work[-1]
        d = next(it, None)
        if d is None: post.append(pc); work.pop()
        elif d not in seen: seen.add(d); work.append((d, iter(sorted(graph[d]))))
    order = list(reversed(post)); rank = {pc:i for i,pc in enumerate(order)}; dom = {entry:entry}
    def intersect(a,b):
        while a != b:
            while rank[a] > rank[b]: a = dom[a]
            while rank[b] > rank[a]: b = dom[b]
        return a
    changed = True
    while changed:
        changed = False
        for pc in order[1:]:
            incoming = [p for p in rev[pc] if p in dom]
            if not incoming: continue
            p = incoming[0]
            for q in incoming[1:]: p = intersect(p,q)
            if dom.get(pc) != p: dom[pc] = p; changed = True
    return dom

dom = dominators(edges, pred, 0); pdom = dominators(pred, edges, exit)
children = collections.defaultdict(list)
for pc,p in dom.items():
    if pc != p: children[p].append(pc)
tin = {}; tout = {}; tick = 0; work=[(0,False)]
while work:
    pc, done = work.pop()
    if done: tout[pc] = tick; continue
    tin[pc]=tick; tick+=1; work.append((pc,True)); work.extend((c,False) for c in children[pc])
def dominates(a,b): return tin[a] <= tin[b] < tout[a]

regions = []
for entry in edges:
    if entry in {exit,0} or entry not in pdom: continue
    out = pdom[entry]
    if out == entry: continue
    members=set(); todo=[entry]; valid=True
    while todo:
        pc=todo.pop()
        if pc == out or pc in members: continue
        if not dominates(entry, pc): valid=False;break
        members.add(pc); todo.extend(edges[pc])
    if not valid or len(members)<100: continue
    bad_in = [(p,pc) for pc in members if pc != entry for p in pred[pc] if p not in members]
    bad_out = [(pc,d) for pc in members for d in edges[pc] if d not in members and d != out]
    if bad_in or bad_out: continue
    stack_read=set().union(*(access[pc]['reads'] for pc in members))
    stack_write=set().union(*(access[pc]['writes'] for pc in members))
    regions.append(dict(entry=entry, exit=out, instructions=len(members),
                        minimum_optimizer_balance=max(len(members), len(access)-len(members)),
                        stack_reads=sorted(stack_read,key=str), stack_writes=sorted(stack_write,key=str),
                        member_ranges=[]))
    ordered=sorted(members); lo=hi=ordered[0]
    for pc in ordered[1:]:
        if pc == hi+4: hi=pc
        else: regions[-1]['member_ranges'].append([lo,hi]);lo=hi=pc
    regions[-1]['member_ranges'].append([lo,hi])
regions.sort(key=lambda x:(x['minimum_optimizer_balance'],len(x['member_ranges'])))
result=dict(request='post-5VMIVk',source_state='fd92be3c11',native_instructions=len(insns),reachable_instructions=len(access),
            edges=sum(map(len,edges.values())),layout=layout[:2],region_count=len(regions),best_regions=regions[:12],
            seconds=time.monotonic()-start,
            analysis='Native CFG regions; optimizer size balance counts native instructions, not LLVM instructions. Stack word sets are access sets, not boundary liveness or compiled frame sizes.')
(raw/'region-evidence.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='best_regions'}))
print(json.dumps(regions[0] if regions else {}))
