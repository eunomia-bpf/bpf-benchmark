import sys,json,re
from pathlib import Path
from collections import deque
W=Path('/var/tmp/kprog-worktrees/kprog-xframe7')
OUT=Path('/workspaces/kprog-raw/xframe7')
sys.path[:0]=[str(W/'kprog'),str(W/'kprog/x86')]
import trusted_specializer as t
from trusted_service import normalize
row=Path('/workspaces/kprog-raw/xframe2/requests.tsv').read_text().splitlines()[0].split('\t')
meta=normalize(json.loads(Path(row[5]).read_text()))
d=next(Path('/workspaces/kprog-raw/xframe2/gen').iterdir())
ins,funcs,exit_addr,rodata=t.gen.parse_native_linked_program('trusted_x86',d)
by_pc={i.addr:i for i in ins}
for body in funcs.values(): by_pc.update({i.addr:i for i in body})
real=t.gen.color_stack_words

def inspect(accesses,words):
    words=sorted(words); bits={w:1<<i for i,w in enumerate(words)}; full=(1<<len(words))-1
    def mask(loc): return full if None in loc else sum(bits.get(w,0) for w in loc)
    reads={pc:mask(a['reads']) for pc,a in accesses.items()}
    writes={pc:mask(a['writes']) for pc,a in accesses.items()}
    kills={pc:mask(a.get('kills',set())) for pc,a in accesses.items()}
    before=dict.fromkeys(accesses,0); after=dict(before); parents={pc:set() for pc in accesses}
    for pc,a in accesses.items():
        for target in a['successors']: parents[target].add(pc)
    queue=deque(accesses); queued=set(queue)
    while queue:
        pc=queue.popleft(); queued.remove(pc)
        live=0
        for target in accesses[pc]['successors']: live|=before[target]
        after[pc]=live; incoming=reads[pc]|(live&~kills[pc])
        if incoming!=before[pc]:
            before[pc]=incoming
            for parent in parents[pc]-queued: queue.append(parent); queued.add(parent)
    neighbors=[0]*len(words)
    def connect(left,right):
        while left:
            bit=left&-left; left-=bit
            neighbors[bit.bit_length()-1]|=right&~bit
    for pc in accesses:
        connect(before[pc],before[pc])
        connect(writes[pc],after[pc]|reads[pc]); connect(after[pc]|reads[pc],writes[pc])
    cells=real(accesses,words)
    clique=all(n==(full&~(1<<i)) for i,n in enumerate(neighbors))
    assert clique
    assert len(set(cells.values()))==len(words)==29
    def offsets(mask): return [w for w,b in bits.items() if mask&b]
    def detail(pc):
        a=accesses[pc]
        return dict(pc=hex(pc),instruction=by_pc[pc].raw,
          reads=sorted(a['reads'],key=str),writes=sorted(a['writes'],key=str),kills=sorted(a.get('kills',set()),key=str),
          live_before=offsets(before[pc]),live_after=offsets(after[pc]))
    def reach(start):
        seen=set(); todo=[start]
        while todo:
            pc=todo.pop()
            if pc in seen: continue
            seen.add(pc); todo.extend(accesses[pc]['successors']-seen)
        return seen
    unknown_reads=[pc for pc,a in accesses.items() if None in a['reads']]
    narrow=[]
    for pc,a in accesses.items():
        if not a['writes'] or not re.search(r'\b(?:BYTE|WORD|DWORD) PTR',by_pc[pc].raw): continue
        site=detail(pc); successors=reach(pc)
        site['unknown_reads_reachable']=[hex(r) for r in unknown_reads if r in successors]
        if None in a['writes']:
            site['subsequent_read_sites']=[detail(r) for r in sorted(successors) if accesses[r]['reads']]
        narrow.append(site)
    result=dict(post=row[2],logical_words=words,actual_cells=len(set(cells.values())),
      peak_live=max(v.bit_count() for v in before.values()),peak_sites=sum(v==full for v in before.values()),
      vertices=len(words),edges=sum(x.bit_count() for x in neighbors)//2,complete_graph=clique,
      degrees=[n.bit_count() for n in neighbors],minimum_colors=len(words),
      unknown_read_witnesses=[detail(pc) for pc in unknown_reads],narrow_write_sites=narrow,
      cfg_nodes=len(accesses))
    (OUT/'allocator.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('unknown_read_witnesses','logical_words','degrees','narrow_write_sites')},indent=2))
    print('narrow representative writes:',len(narrow))
    for x in narrow: print(x['pc'],x['instruction'],x['writes'],'reaches unknown reads:',x['unknown_reads_reachable'])
    (OUT/'accesses.json').write_text(json.dumps([detail(pc)|dict(successors=sorted(a['successors'])) for pc,a in sorted(accesses.items())],indent=2)+'\n')
    return cells

t.gen.color_stack_words=inspect
t.gen.render_program('trusted_x86',ins,funcs,kind=t.context_kind(meta['prog_type']),exit_addr=exit_addr,rodata16=rodata,
    program_section=meta['section'],trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),key_size=m['key_size'],value_size=m['value_size']) for m in meta['maps']],kernel_functions={})
