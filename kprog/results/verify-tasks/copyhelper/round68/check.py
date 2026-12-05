exec(open('/workspaces/kprog-raw/copyhelper68/probe.py').read().split('start=time.time()')[0])
from dataclasses import replace
rows=[]
def check(name,b,fn,want):
 got=v.x86_stack_reload_bounds(b,states,isa=g,subfunctions=fn).get(0x4762)
 assert got==want,(name,got,want)
 rows.append(dict(case=name,target_mask=got,passed=True))
check('source-guard',body,functions,4095)
for name,op,want in [('overlap','QWORD PTR [rsp+0x20]',None),('partial-overlap','QWORD PTR [rsp+0x1c]',None),('disjoint-store','QWORD PTR [rsp+0x30]',4095)]:
 b=[replace(i,operands=(op,i.operands[1])) if i.addr==0x4758 else i for i in body]
 check(name,b,functions,want)
check('unresolved-callback',body,{},None)
modified={name:[replace(i,operands=(i.operands[0],'rsp')) if i.addr==0x4be8 else i for i in b] for name,b in functions.items()}
check('mutable-context-root',body,modified,None)
ins,fn,exit_addr,ro=g.parse_native_linked_program('trusted_x86',Path('/workspaces/kprog-raw/copyhelper62/gen-x86/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp'))
meta=json.loads(Path('/workspaces/repository/corpus/results/x86_kvm_corpus_20261201_164031_677736/details/shim-logs/kprog-verdicts/post-fg2gAp/metadata.json').read_text())
args=dict(kind='raw',exit_addr=exit_addr,rodata16=ro,program_section='kprobe/generic_retkprobe_event',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in meta['maps']])
text=g.render_program('trusted_x86',ins,fn,**args)
original=g.x86_stack_reload_bounds;g.x86_stack_reload_bounds=lambda *a,**kw:{}
baseline=g.render_program('trusted_x86',ins,fn,**args);g.x86_stack_reload_bounds=original
assert text!=baseline,'generated C unchanged'
rows.append(dict(case='changed-generated-C',passed=True,masked_compares=text.count('__x86_l_rhs &= 4095ULL;')))
Path('/workspaces/kprog-raw/copyhelper68/check.json').write_text(json.dumps(rows,indent=2))
print(json.dumps(rows))
