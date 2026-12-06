import importlib.util,json,sys
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit137'); R=Path('/workspaces/kprog-raw/xtetlimit137');d=Path('/workspaces/kprog-raw/xtetlimit135/candidate-gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
spec=importlib.util.spec_from_file_location('adapter',W/'kprog/x86/trusted_specializer.py');a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
ins,funcs,end,ro=a.gen.parse_native_linked_program('trusted_x86',d);art=json.loads((d/'artifacts.json').read_text());states={}
old=a.gen.boolean_result_fold
def capture(ii,ss,*args,**kw):
 states.update(ss);fact=old(ii,ss,*args,**kw)
 if fact:(R/('fold-'+str(kw.get('unrolled',False))+'.json')).write_text(json.dumps(fact,indent=2)+'\n')
 return fact
a.gen.boolean_result_fold=capture
captured={}
proof=a.gen.dead_upper_byte_lanes
def capture_lanes(ii,edges,ss,end):
 out=proof(ii,edges,ss,end);captured.update(selected={hex(k):v for k,v in out.items()},conditions=[hex(i.addr) for i in ii if i.addr in out and i.mnemonic.startswith('set')]);return out
a.gen.dead_upper_byte_lanes=capture_lanes
text=a.gen.render_program('trusted_x86',ins,funcs,kind='raw',exit_addr=end,rodata16=ro,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in art['maps']],kernel_functions={})
route=text.split('x86_l_1d30:')[1].split('x86_l_',1)[0]
assert 'packed Boolean publication' in route
assert '__mask = 1U << __lane' in route and '__delta' not in route
assert '__value << __lane' in route
assert '%0 &= 1\"' not in route
Path('/var/tmp/kprog-tmp/xtetlimit137/render.c').write_text(text)
assert '0x1d22' in captured['conditions'] and '0x1f4a' in captured['conditions']
assert '0xb38' not in captured['conditions']
for pc in (0x1d22,0x1f4a):
 route=text.split('x86_l_%x:'%pc)[1].split('x86_l_',1)[0]
 assert 'condition with dead upper lanes' in route and 'X86_WIDTH_64' in route
captured['retained_wide_result']='0xb38'
(R/'native-proof.json').write_text(json.dumps(captured,indent=2)+'\n')
print('native condition sites selected',len(captured['conditions']),'measured region and terminal selected; wider result retained')
