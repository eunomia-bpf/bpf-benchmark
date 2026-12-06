import runpy,json,random
n=runpy.run_path('/workspaces/kprog-raw/xlsframe78/check_cfg.py');layout=n['layout_scalar_payloads'];blocks=n['machine_blocks'];effects=n['register_effects'];execute=n['execute']
def document(body):
 d=n['document'](body);a=d.index('  - { id: 0,');b=d.index('body:             |',a);decl=d[a:b]
 return d[:b]+decl.replace('id: 0,','id: 1,')+d[b:]
cases={
 'scalar-chain':('''  bb.0:
    $r1 = MOV_ri -42
    STD $r1, %stack.0, 0
    $r2 = LDD %stack.0, 0
    $r2 = ADD_ri $r2, 99
    STD $r2, %stack.1, 0
    $r0 = LDD %stack.1, 0
    RET''',2),
 'unknown-chain':('''  bb.0:
    STD $r1, %stack.0, 0
    $r2 = LDD %stack.0, 0
    $r2 = ADD_ri $r2, 99
    STD $r2, %stack.1, 0
    $r0 = LDD %stack.1, 0
    RET''',0),
 'mixed-reaching-stores':('''  bb.0:
    successors: %bb.1, %bb.2
    $r1 = MOV_ri 42
    STD $r1, %stack.0, 0
    JEQ_ri $r6, 0, %bb.2
    JMP %bb.1
  bb.1:
    successors: %bb.2
    STD $r7, %stack.0, 0
    JMP %bb.2
  bb.2:
    $r2 = LDD %stack.0, 0
    STD $r2, %stack.1, 0
    $r0 = LDD %stack.1, 0
    RET''',0),
 'partial-width-chain':('''  bb.0:
    $r1 = MOV_ri 42
    STD $r1, %stack.0, 0
    STW32 $w7, %stack.0, 0
    $r2 = LDD %stack.0, 0
    STD $r2, %stack.1, 0
    $r0 = LDD %stack.1, 0
    RET''',0),
 'uninitialized-cycle':('''  bb.0:
    $r1 = LDD %stack.0, 0
    STD $r1, %stack.1, 0
    $r2 = LDD %stack.1, 0
    STD $r2, %stack.0, 0
    $r0 = LDD %stack.0, 0
    RET''',0)}
rng=random.Random(780);rows=[]
for name,(body,expected) in cases.items():
 original=document(body);docs,report=layout(original.split('\n---\n'),blocks,effects);changed='\n---\n'.join(docs)
 assert sum(x['full_scalar_components'] for x in report)==expected,(name,report)
 for i in range(2048):
  initial=[rng.getrandbits(64) for _ in range(11)];initial[6]=i%2
  assert execute(original,initial)==execute(changed,initial),name
 rows.append(dict(case=name,executions=2048,full_scalar_components=expected))
print(json.dumps(dict(cases=rows,executions=10240,status='passed')))
