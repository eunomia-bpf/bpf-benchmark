import importlib.util,json,sys
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit127'); R=Path('/workspaces/kprog-raw/xtetlimit127');d=Path('/workspaces/kprog-raw/xtetlimit126/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
spec=importlib.util.spec_from_file_location('adapter',W/'kprog/x86/trusted_specializer.py');a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
ins,funcs,end,ro=a.gen.parse_native_linked_program('trusted_x86',d);art=json.loads((d/'artifacts.json').read_text());states={}
old=a.gen.boolean_result_fold
def capture(ii,ss,*args,**kw):
 states.update(ss);fact=old(ii,ss,*args,**kw)
 if fact:(R/('fold-'+str(kw.get('unrolled',False))+'.json')).write_text(json.dumps(fact,indent=2)+'\n')
 return fact
a.gen.boolean_result_fold=capture
text=a.gen.render_program('trusted_x86',ins,funcs,kind='raw',exit_addr=end,rodata16=ro,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in art['maps']],kernel_functions={})


Path('/var/tmp/kprog-tmp/xtetlimit127/render.c').write_text(text)
from dataclasses import replace
from x86_abi import TAG_SCALAR, TAG_MAP_VALUE, TAG_STACK, TAG_ABI
regs=(*dict.fromkeys(r[0] for r in a.gen.REGS.values()),'X86_XMM0')
contexts={}
for (_,pc),state in states.items(): contexts.setdefault(pc,[]).append(state)
selected={hex(i.addr):a.gen.external_word_read(i,contexts.get(i.addr,[]),regs) for i in ins}
selected={k:v for k,v in selected.items() if v}
assert '0x216d' in selected,selected
site=next(i for i in ins if i.addr==0x216d)
ss=contexts[site.addr]
assert a.gen.external_word_read(site,[],regs) is None
for tag in [0,TAG_STACK,TAG_ABI,TAG_SCALAR|TAG_STACK]:
 tags=list(ss[0].tags);tags[regs.index('X86_R9')]=tag
 assert a.gen.external_word_read(site,[replace(ss[0],tags=tuple(tags))],regs) is None
for tag in [TAG_SCALAR,TAG_MAP_VALUE,TAG_SCALAR|TAG_MAP_VALUE]:
 tags=list(ss[0].tags);tags[regs.index('X86_R9')]=tag
 assert a.gen.external_word_read(site,[replace(ss[0],tags=tuple(tags))],regs)
(R/'word-recognition.json').write_text(json.dumps(dict(selected=selected,excluded_tags=[0,TAG_STACK,TAG_ABI,TAG_SCALAR|TAG_STACK],missing_context_rejected=True),indent=2)+'\n')
print('indexed MOV32 recognition passed; selected sites',len(selected))

# An excluded source context keeps the common handler even if another context qualifies.
allowed=ss[0]
tags=list(allowed.tags);tags[regs.index('X86_R9')]=TAG_STACK
assert a.gen.external_word_read(site,[allowed,replace(allowed,tags=tuple(tags))],regs) is None
tags=list(allowed.tags);tags[regs.index('X86_R10')]=TAG_MAP_VALUE
assert a.gen.external_word_read(site,[replace(allowed,tags=tuple(tags))],regs) is None
assert a.gen.external_word_read(replace(site,operands=('rcx',site.operands[1])),ss,regs) is None
assert a.gen.external_word_read(replace(site,operands=('cl',site.operands[1])),ss,regs) is None
assert a.gen.external_word_read(replace(site,reloc_symbol='object'),ss,regs) is None
print('mixed-context, pointer-index, width and relocation exclusions passed')
