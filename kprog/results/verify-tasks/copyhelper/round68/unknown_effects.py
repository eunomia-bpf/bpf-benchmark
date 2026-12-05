exec(open('/workspaces/kprog-raw/copyhelper68/probe.py').read().split('start=time.time()')[0])
from dataclasses import replace
changed={name:[replace(i,effects=None) if i.addr==0x4be8 else i for i in b] for name,b in functions.items()}
value=v.x86_stack_reload_bounds(body,states,isa=g,subfunctions=changed).get(0x4762)
assert value is None,value
Path('/workspaces/kprog-raw/copyhelper68/unknown-effects.json').write_text(json.dumps(dict(case='unknown-callback-effects',target_mask=value,passed=True)))
print('unknown callback effects: conservative result passed')
