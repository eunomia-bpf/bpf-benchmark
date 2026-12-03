from pathlib import Path
import json,hashlib,subprocess
R=Path('/workspaces/kprog-raw/atetcopy23');M=Path('/workspaces/repository');W=Path('/var/tmp/kprog-worktrees/kprog-atetcopy23')
d=json.loads((R/'parsed.json').read_text());by={i['address']:i for i in d}
# The native function starts here; calls preserve x19 under AAPCS64.
entry=0x148;end=max(by)+4
nodes={a:i for a,i in by.items() if entry<=a<end}
def dest(s):return int(s.split()[0],16)
succ={}
for a,i in nodes.items():
 op,args=i['op'],i['args']
 if op=='ret':v=[]
 elif op=='b':v=[dest(args[-1])] if not i['reloc'] else []
 elif op.startswith('b.') or op in ('cbz','cbnz','tbz','tbnz'):v=[dest(args[-1]),a+4]
 elif op in ('br','blr'):raise RuntimeError(f'indirect edge at {a:x}')
 else:v=[a+4]
 succ[a]=v
reach=set();q=[entry]
while q:
 a=q.pop()
 if a in reach:continue
 assert all(b in nodes for b in succ[a]), hex(a)
 reach.add(a);q+=succ[a]
pred={a:set() for a in reach}
for a in reach:
 for b in succ[a]:
  if b in reach:pred[b].add(a)
dom={a:({entry} if a==entry else set(reach)) for a in reach}
changed=True
while changed:
 changed=False
 for a in sorted(reach-{entry}):
  n={a}|set.intersection(*(dom[b] for b in pred[a]))
  if n!=dom[a]:dom[a]=n;changed=True
# Reaching native x19 writes, accounting for both LDP destinations.
def writes19(i):
 op,args=i['op'],i['args']
 if op.startswith(('st','b')) or op in ('cmp','cmn','tst','ret','nop'):return False
 return any(r in ('x19','w19') for r in (args[:2] if op=='ldp' else args[:1]))
defs={a:set() for a in reach};changed=True
while changed:
 changed=False
 for a in sorted(reach):
  before=set().union(*(defs[b] for b in pred[a]))
  n={a} if writes19(nodes[a]) else before
  if n!=defs[a]:defs[a]=n;changed=True
assert defs[0xb0c]=={0x198}
assert {0x190,0x194,0x198,0xb08}<=dom[0xb0c]
assert pred[0x198]=={0x194}
assert pred[0xb10]=={0xb0c} and pred[0xb18]=={0xb14} and pred[0xb1c]=={0xb18}
calls=[dict(address=hex(a),kind='lookup' if a==0x190 else 'helper' if i['reloc'].startswith('bpf_') else 'external') for a,i in nodes.items() if a in reach and i['op']=='bl']
assert all(i['reloc'] for a,i in nodes.items() if a in reach and i['op']=='bl')
old=json.loads((M/'kprog/results/verify-tasks/atetcopy/continuation19-artifacts.json').read_text())
row=(M/'kprog/results/verify-tasks/atetcopy/continuation22-requests.tsv').read_text().strip().split('	')
proof=Path('/workspaces/kprog-raw/atetcopy19/gen')/(row[0]+'-'+row[2])/'trusted_arm64.proof.o'
assert hashlib.sha256(proof.read_bytes()).hexdigest()==old['P_sha256']
assert hashlib.sha256(Path(row[4]).read_bytes()).hexdigest()==old['native_sha256']
before=json.loads((M/'kprog/results/verify-tasks/atetcopy/before.json').read_text())
cohort=[]
for x in before:
 rowpath=Path('/workspaces/repository/corpus/results')/x['run']/'details/shim-logs/kprog-verdicts'/x['request']/'metadata.json'
 assert hashlib.sha256(rowpath.read_bytes()).hexdigest()==x['metadata_sha256']
 meta=json.loads(rowpath.read_text())
 matches=[m for m in meta['maps'] if m['name']==by[0x170]['reloc']]
 assert len(matches)==1
 m=matches[0]
 cohort.append(dict(request=x['request'],baseline=x['before'],P_sha256=x['proof_sha256'],metadata_sha256=hashlib.sha256(rowpath.read_bytes()).hexdigest(),map_shape={k:m[k] for k in ('map_type','key_size','value_size','max_entries')},new_generation=False,new_load=False))
rec=dict(task='atetcopy24',inherited_worktree='atetcopy23',request='post-3zovZd',
 worktree_base=subprocess.check_output(['git','rev-parse','HEAD'],cwd=W,text=True).strip(),
 verification_tool_commit=subprocess.check_output(['git','log','-1','--format=%H','--','kprog/verify'],cwd=W,text=True).strip(),
 proof_sha256=old['P_sha256'],native_sha256=old['native_sha256'],metadata_sha256=old['metadata_sha256'],function_entry=hex(entry),reachable_instruction_count=len(reach),
 x19_reaching_definition_at_copy=[hex(a) for a in defs[0xb0c]],
 dominating_instructions_at_copy=[hex(a) for a in (0x170,0x17c,0x190,0x194,0x198,0xb08) if a in dom[0xb0c]],
 mask_predecessors=[hex(a) for a in sorted(pred[0xb08])],
 pointer_add_predecessors=[hex(a) for a in sorted(pred[0xb0c])],
 adds_predecessors=[hex(a) for a in sorted(pred[0xb10])],
 pl_predecessors=[hex(a) for a in sorted(pred[0xb18])],
 tbz_predecessors=[hex(a) for a in sorted(pred[0xb1c])],
 native_call_summary=calls,call_contract='AAPCS64 callee-saved x19; all reached calls have relocation, no local or indirect call in this function',
 cohort=cohort,classification='compiler provenance implementation pending; no P-side classification',
 new_generations=0,new_loads=0)
(R/'receipt/path-audit.json').write_text(json.dumps(rec,indent=2)+'\n')
print(json.dumps({k:rec[k] for k in ('x19_reaching_definition_at_copy','dominating_instructions_at_copy','pointer_add_predecessors','reachable_instruction_count','new_generations','new_loads')},indent=2))
print('cohort',len(cohort),'native_variants',len({x['P_sha256'] for x in cohort}),'map_shapes',list({json.dumps(x['map_shape'],sort_keys=True) for x in cohort}))
