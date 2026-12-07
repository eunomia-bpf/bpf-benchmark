import json,sys
from pathlib import Path
ROOT=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/var/tmp/kprog-worktrees/kprog-xtetlimit183');RAW=Path('/workspaces/kprog-raw/xtetlimit183')
sys.path.insert(0,str(ROOT/'kprog/x86'))
import trusted_specializer as sp
P=Path('/workspaces/kprog-raw/xtetlimit176/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
original=sp.gen.check_definedness
wanted={0x45b,0x50f,0x5fa,0x61f,0x62b,0x9d1,0xa40,0xa57,0xa72,0xab1,0xb53,0xb55,0xb70,0xccb,0x2928,0x2936,0x2b3f,0x2bb9,0x2c02,0x2c4d}
def snapshot(*args,**kwargs):
    result=original(*args,**kwargs)
    regs=(*dict.fromkeys(r[0] for r in sp.gen.REGS.values()),'X86_XMM0')
    records=[]
    for (context,pc),state in kwargs.get('incoming_states',{}).items():
        if pc not in wanted:continue
        records.append({'pc':hex(pc),'context':context,
           'aliases':{reg:repr(state.aliases[regs.index(reg)]) for reg in ('X86_RSP','X86_RBX','X86_RSI','X86_RDI','X86_RBP','X86_R13','X86_R14','X86_R15')},
           'constants':{reg:state.constants[regs.index(reg)] for reg in ('X86_RAX','X86_RBX','X86_RBP','X86_R12','X86_R13','X86_R15')},
           'stack_pointers':{str(k):repr(v) for k,v in state.pointers.items()}})
    (RAW/'source-aliases.json').write_text(json.dumps({'records':records,'wanted_missing':[hex(pc) for pc in wanted if not any(r['pc']==hex(pc) for r in records)]},indent=2)+'\n')
    print('recorded source states',len(records))
    return result
sp.gen.check_definedness=snapshot
art=json.loads((P/'artifacts.json').read_text());ins,subs,end,ro=sp.gen.parse_native_linked_program('trusted_x86',P)
text=sp.gen.render_program('trusted_x86',ins,subs,kind='raw',exit_addr=end,rodata16=ro,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m.get('map_type'),max_entries=m.get('max_entries'),value_size=m.get('value_size')) for m in art['maps']],kernel_functions={})
lines=text.splitlines();wanted_lines=[l for l in lines if '__x86_end_ccb' in l]
(RAW/'endpoint-render.json').write_text(json.dumps({'lines':wanted_lines,'rendered_bytes':len(text)},indent=2)+'\n')
print('endpoint lines',len(wanted_lines))

Path('/var/tmp/kprog-tmp/xtetlimit183/render.c').write_text(text)
