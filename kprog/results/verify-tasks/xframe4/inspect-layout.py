import sys, json
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-xframe4')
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
    cells=real(accesses,words)
    unknown=[pc for pc,a in accesses.items() if None in a['reads']]
    from collections import Counter
    helpers=Counter(by_pc[pc].reloc_symbol or '<indirect>' for pc in unknown)
    out=dict(unknown_read_helpers=dict(helpers),post=row[2],logical_words=len(words),physical_cells=len(set(cells.values())),cfg_nodes=len(accesses),
             unknown_read_nodes=len(unknown), unknown_reads=[dict(pc=hex(pc),instruction=by_pc[pc].raw,helper=by_pc[pc].reloc_symbol) for pc in unknown[:12]])
    Path('/workspaces/kprog-raw/xframe4/layout.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))
    import dataclasses
    details=[]
    for pc in unknown:
        local=[(ctx,st) for (ctx,addr),st in states.items() if addr==pc]
        regs=tuple(dict.fromkeys(r[0] for r in t.gen.REGS.values()))+('X86_XMM0',)
        nearby=[i.raw for i in sorted(by_pc.values(),key=lambda i:i.addr) if pc-35 <= i.addr <= pc+5]
        details.append(dict(pc=hex(pc), helper=by_pc[pc].reloc_symbol, nearby=nearby,
                            aliases=[dict(context=list(ctx),regs={r:repr(a) for r,a in zip(regs,st.aliases) if r in {'X86_RDI','X86_RSI','X86_RDX','X86_RCX','X86_RBP','X86_RSP'}}) for ctx,st in local]))
    Path('/workspaces/kprog-raw/xframe4/details.json').write_text(json.dumps(details,indent=2)+'\n')
    return cells
t.gen.color_stack_words=color
t.gen.render_program('trusted_x86',ins,funcs,kind=t.context_kind(meta['prog_type']),exit_addr=exit_addr,rodata16=rodata,
                     program_section=meta['section'],trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),key_size=m['key_size'],value_size=m['value_size']) for m in meta['maps']], kernel_functions={})
