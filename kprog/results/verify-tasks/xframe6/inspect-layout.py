import sys, json
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-xframe6')
sys.path[:0]=[str(w/'kprog'),str(w/'kprog/x86')]
import trusted_specializer as t
row=Path('/workspaces/kprog-raw/xframe2/requests.tsv').read_text().splitlines()[0].split('\t')
meta=json.loads(Path(row[5]).read_text())
from trusted_service import normalize
meta=normalize(meta)
d=next(Path('/workspaces/kprog-raw/xframe2/gen').iterdir())
ins, funcs, exit_addr, rodata=t.gen.parse_native_linked_program('trusted_x86',d)
by_pc={i.addr:i for i in ins}
for f in funcs.values(): by_pc.update({i.addr:i for i in f})
check=t.gen.check_definedness
states={}
def inspect(*args,**kw):
    kw['incoming_states']=states; result=check(*args,**kw)
    states.update(kw.get('incoming_states',{}))
    return result
t.gen.check_definedness=inspect
real=t.gen.color_stack_words
def color(accesses,words):
    from collections import deque, Counter
    words=sorted(words); bits={w:1<<i for i,w in enumerate(words)}; full=(1<<len(words))-1
    def analysis(a):
        mask=lambda loc: full if None in loc else sum(bits.get(p,0) for p in loc)
        reads={pc:mask(n['reads']) for pc,n in a.items()}
        writes={pc:mask(n['writes']) for pc,n in a.items()}
        kills={pc:mask(n.get('kills',set())) for pc,n in a.items()}
        before=dict.fromkeys(a,0); after=dict(before); parents={pc:set() for pc in a}
        for pc,n in a.items():
            for target in n['successors']: parents[target].add(pc)
        queue=deque(a); queued=set(queue)
        while queue:
            pc=queue.popleft(); queued.remove(pc)
            live=0
            for target in a[pc]['successors']: live|=before[target]
            after[pc]=live; incoming=reads[pc]|(live&~kills[pc])
            if incoming != before[pc]:
                before[pc]=incoming
                for parent in parents[pc]-queued: queue.append(parent); queued.add(parent)
        cells=real(a,words)
        offsets=lambda mask:[w for w,b in bits.items() if mask&b]
        top=sorted(a,key=lambda pc:(-before[pc].bit_count(),pc))[:12]
        peak=max(v.bit_count() for v in before.values())
        def detail(pc):
            n=a[pc]
            return dict(pc=hex(pc),instruction=by_pc[pc].raw,helper=by_pc[pc].reloc_symbol,
                reads=sorted(n['reads'],key=str),writes=sorted(n['writes'],key=str),kills=sorted(n.get('kills',set()),key=str),
                live_before=offsets(before[pc]),live_after=offsets(after[pc]))
        return dict(cells=len(set(cells.values())),peak_live=peak,peak_sites=sum(v.bit_count()==peak for v in before.values()),
            unknown_reads=sum(None in n['reads'] for n in a.values()),unknown_writes=sum(None in n['writes'] for n in a.values()),
            kill_nodes=sum(bool(kills[pc]) for pc in a),peaks=[detail(pc) for pc in top]),before,after
    baseline,_,_=analysis(accesses)
    optimistic={pc:{**n,'reads':n['reads']-{None}} for pc,n in accesses.items()}
    best,before,after=analysis(optimistic)
    # A second diagnostic erases unknown writes as well, without changing production analysis.
    no_unknown={pc:{**n,'writes':n['writes']-{None}} for pc,n in optimistic.items()}
    lower,_,_=analysis(no_unknown)
    out=dict(post=row[2],logical_words=len(words),cfg_nodes=len(accesses),baseline=baseline,
             unknown_reads_omitted=best,all_unknown_effects_omitted=lower)
    Path('/workspaces/kprog-raw/xframe6/layout.json').write_text(json.dumps(out,indent=2)+'\n')
    # Keep exact access sets and native instructions for causal follow-up.
    dump=[]
    for pc,n in sorted(accesses.items()):
        dump.append(dict(pc=hex(pc),instruction=by_pc[pc].raw,helper=by_pc[pc].reloc_symbol,
            **{key:sorted(val,key=str) for key,val in n.items()},live_before=[w for w,b in bits.items() if before[pc]&b]))
    Path('/workspaces/kprog-raw/xframe6/accesses.json').write_text(json.dumps(dump,indent=2)+'\n')
    print(json.dumps({k:({j:v for j,v in val.items() if j!='peaks'} if isinstance(val,dict) else val) for k,val in out.items()},indent=2))
    return real(accesses,words)
t.gen.color_stack_words=color
t.gen.render_program('trusted_x86',ins,funcs,kind=t.context_kind(meta['prog_type']),exit_addr=exit_addr,rodata16=rodata,
                     program_section=meta['section'],trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),key_size=m['key_size'],value_size=m['value_size']) for m in meta['maps']], kernel_functions={})

import re
saves={}
for reg in ('rbx','r12','r13','r14','r15','rbp'):
    sites=[dict(pc=hex(i.addr),instruction=i.raw) for i in sorted(by_pc.values(),key=lambda i:i.addr)
           if i.operands and i.operands[0].strip().lower()==reg and i.mnemonic not in {'push','pop','cmp','test'}]
    saves[reg]=dict(writes=len(sites),examples=sites[:4])
Path('/workspaces/kprog-raw/xframe6/callee-saves.json').write_text(json.dumps(saves,indent=2)+'\n')
print('callee-save register writes:', {r:n['writes'] for r,n in saves.items()})
