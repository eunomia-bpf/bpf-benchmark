import json,sys,copy
from pathlib import Path
from collections import deque
w=Path('/var/tmp/kprog-worktrees/kprog-xframe5')
sys.path[:0]=[str(w/'kprog'),str(w/'kprog/x86/micro-prog')]
import generate_micro_sim_proofs as gen
p=Path('/workspaces/kprog-raw/xframe5'); rows=json.loads((p/'accesses.json').read_text())
a={int(n['pc'],16):{k:set(n.get(k, [])) for k in ['reads','writes','kills','successors']} for n in rows}
info={int(n['pc'],16):n for n in rows}; j=json.loads((p/'layout.json').read_text()); words=j['baseline']['peaks'][0]['live_before']
optimistic=copy.deepcopy(a)
for n in optimistic.values(): n['reads'].discard(None)
# Diagnostic variant of known unconditional MOV stores: every touched tag is invalidated before an optional new save.
partial=[]; with_kills=copy.deepcopy(optimistic)
for pc,n in with_kills.items():
    text=info[pc]['instruction']; op,_,operands=text.partition(' ')
    if op not in {'mov','movabs','movbe'}: continue
    dest=operands.strip().split(',')[0]
    if '[' not in dest: continue
    width=gen.operand_width(dest,0)
    if width and width<64 and len(n['writes'])==1 and None not in n['writes']:
        off=next(iter(n['writes'])); n['kills'].add(off)
        partial.append(dict(pc=hex(pc),instruction=text,word=off,width=width))
all_unknown=copy.deepcopy(with_kills)
for n in all_unknown.values(): n['writes'].discard(None)
print('partial MOV kills:',len(partial))
for label,access in [('baseline',a),('unknown_reads_omitted',optimistic),('partial_mov_kills_and_unknown_reads_omitted',with_kills),('partial_mov_kills_and_all_unknown_effects_omitted',all_unknown)]:
    cells=gen.color_stack_words(access,words)
    print(label,len(set(cells.values())))
start=int(j['unknown_reads_omitted']['peaks'][0]['pc'],16)
witnesses=[]
for word in j['unknown_reads_omitted']['peaks'][0]['live_before']:
    queue=deque([(start,[])]); seen=set(); hit=None
    while queue:
        pc,path=queue.popleft()
        if pc in seen: continue
        seen.add(pc); path=path+[hex(pc)]
        if word in optimistic[pc]['reads']:
            hit=dict(pc=hex(pc),instruction=info[pc]['instruction'],helper=info[pc]['helper'],path=path); break
        if word not in optimistic[pc]['kills']:
            for target in sorted(optimistic[pc]['successors']): queue.append((target,path))
    stores=[dict(pc=n['pc'],instruction=n['instruction']) for n in rows if word in n['writes']]
    witnesses.append(dict(word=word,read=hit,stores=stores))
(p/'live-witnesses.json').write_text(json.dumps(dict(peak=hex(start),partial_store_kills=partial,witnesses=witnesses),indent=2)+'\n')
for n in witnesses:
    h=n['read']; print(n['word'],h['pc'],h['instruction'],'path_nodes',len(h['path']))
# Diagnostic classification only: calls which return values through registers,
# helper raw destination writes and narrow register stores do not save an auxiliary representative.
erase_only=copy.deepcopy(with_kills); removed=[]
for pc,n in erase_only.items():
    if None not in n['writes']: continue
    source=info[pc]; text=source['instruction']; helper=source['helper']
    if helper in {'bpf_map_lookup_elem','bpf_probe_read_user_str','memset'} or ('BYTE PTR' in text and not text.rstrip().endswith(',0x0')):
        n['writes'].discard(None); removed.append(hex(pc))
print('erase_only_writes_omitted_and_partial_mov_kills_and_unknown_reads_omitted',len(set(gen.color_stack_words(erase_only,words).values())), 'removed',len(removed))
(p/'erase-only-sites.json').write_text(json.dumps(removed,indent=2)+'\n')
