from pathlib import Path
import importlib.util,sys,types,json,hashlib
W=Path('/var/tmp/kprog-worktrees/kprog-atetcopy25');P=W/'kprog/arm64/micro-prog/generate_micro_sim_proofs.py'
sys.path.insert(0,str(P.parent));spec=importlib.util.spec_from_file_location('interval_test_generator',P);g=importlib.util.module_from_spec(spec);sys.modules[spec.name]=g;spec.loader.exec_module(g)
B=[dict(native_symbol='map_slot',map_type=6,value_size=25632,value_offset=None)]
def program(mask=16383,amount=144,test_target='2c',clobber=False):
 ops=[('adrp',('x0','0'), 'map_slot'),('ldr',('x0','[x0]'),'map_slot'),('bl',('0',),'bpf_map_lookup_elem'),('cbz',('x0',test_target),None),('mov',('x19','x0'),None),('bl',('0',),'memcpy'),('and',('x8','x8',f'#{mask}'),None),('add',('x8','x19','x8'),None),('adds',('x2','x8',f'#{amount}'),None),('tbz',('x2','#63','2c'),None),('ret',(),None),('ret',(),None)]
 if clobber:ops[5]=('mov',('x19','#0'),None)
 return [g.NativeInsn(n*4,op,args,'',reloc) for n,(op,args,reloc) in enumerate(ops)]
f=g.map_value_intervals(program(),B)
assert f[32]['ARM64_X8'][3:]==(0,16383,True)
assert f[36]['ARM64_X2'][3:]==(144,16527,True)
assert 'ARM64_X2' not in g.map_value_intervals(program(mask=25631,amount=1),B)[36]
assert 'ARM64_X2' not in g.map_value_intervals(program(clobber=True),B)[36]
assert 'ARM64_X2' not in g.map_value_intervals(program(test_target='10'),B)[36]
assert not g.map_value_intervals(program(),[dict(B[0],map_type=2)])
assert g.map_value_intervals(program(mask=25630,amount=1),B)[36]['ARM64_X2'][4]==25631
print('six interval boundaries passed: lookup/null, ABI preservation, object end, overwrite, duplicate edge, map class')
# Compare the tested probe's source before and after the duplicate-edge safeguard.
old=types.ModuleType('interval_test_original');sys.modules[old.__name__]=old;old.__file__=str(P)
s=P.read_text().replace('            if (op in {"cbz", "cbnz"} and a[0].startswith("x")\n                    and branch_target(a[-1]) != addr + 4):','            if op in {"cbz", "cbnz"} and a[0].startswith("x"):')
exec(compile(s,str(P),'exec'),old.__dict__)
row=Path('/workspaces/kprog-raw/atetcopy25/requests.tsv').read_text().strip().split('\t');m=json.loads(Path(row[5]).read_text());D=Path('/workspaces/kprog-raw/atetcopy25/gen3')/(row[0]+'-'+row[2])
funcs,ro=g.parse_native_linked_program(g.Bench('trusted_arm64',row[3],'raw'),D)
b=[dict(native_symbol=x['name'],value_offset=x.get('value_offset'),map_type=x['map_type'],value_size=x['value_size']) for x in m['maps']]
sys.path.insert(0,str(W/'kprog'));from trusted_service import normalize
m=normalize(m)
args=dict(rodata16=ro,linked_exit=True,program_section=m['section'],trusted_map_bindings=b)
a=g.render_program('trusted_arm64',row[3],funcs,'raw',**args);z=old.render_program('trusted_arm64',row[3],funcs,'raw',**args)
assert a==z
print('probe generated source unchanged after duplicate-edge safeguard:',hashlib.sha256(a.encode()).hexdigest())
