import runpy,random,json
n=runpy.run_path('/workspaces/kprog-raw/xlsframe78/check_cfg.py');document=n['document'];execute=n['execute'];layout=n['layout_scalar_payloads'];blocks=n['machine_blocks'];effects=n['register_effects']
cases={}
for right,expected in [('MOV_ri 8',1),('COPY $r7',0)]:
 cases['diamond-'+str(expected)]=('''  bb.0:
    successors: %bb.1, %bb.2
    JEQ_ri $r6, 0, %bb.1
    JMP %bb.2
  bb.1:
    successors: %bb.3
    $r1 = MOV_ri 42
    JMP %bb.3
  bb.2:
    successors: %bb.3
    $r1 = '''+right+'''
    JMP %bb.3
  bb.3:
    STD $r1, %stack.0, 0
    $r0 = LDD %stack.0, 0
    RET''',expected)
cases['loop-numeric']=('''  bb.0:
    successors: %bb.1
    $r1 = MOV_ri 42
    JMP %bb.1
  bb.1:
    successors: %bb.1, %bb.2
    $r1 = ADD_ri $r1, 1
    JEQ_ri $r1, 45, %bb.2
    JMP %bb.1
  bb.2:
    STD $r1, %stack.0, 0
    $r0 = LDD %stack.0, 0
    RET''',1)
cases['loop-unknown-entry']=('''  bb.0:
    successors: %bb.1
    JMP %bb.1
  bb.1:
    successors: %bb.1, %bb.2
    JEQ_ri $r6, 0, %bb.2
    JMP %bb.1
  bb.2:
    STD $r1, %stack.0, 0
    $r0 = LDD %stack.0, 0
    RET''',0)
rng=random.Random(78);rows=[]
for name,(body,expected) in cases.items():
 original=document(body);docs,report=layout(original.split('\n---\n'),blocks,effects);changed='\n---\n'.join(docs)
 assert sum(x['full_scalar_components'] for x in report)==expected,(name,report)
 for i in range(2048):
  initial=[rng.getrandbits(64) for _ in range(11)];initial[6]=i%2 if name.startswith('diamond') else 0
  assert execute(original,initial)==execute(changed,initial),name
 rows.append(dict(case=name,executions=2048))
for call in ['JAL 1','JALX $r5','CALL @callee']:
 d=document('''  bb.0:
    successors: %bb.1
    $r1 = MOV_ri 42
    '''+call+'''
    JMP %bb.1
  bb.1:
    STD $r1, %stack.0, 0
    $r0 = LDD %stack.0, 0
    RET''')
 _,report=layout(d.split('\n---\n'),blocks,effects)
 assert not sum(x['full_scalar_components'] for x in report),call
print(json.dumps(dict(edge_cases=rows,edge_executions=8192,predecessor_call_checks=3,status='passed')))
