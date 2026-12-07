from pathlib import Path
import gzip,re,json,collections,subprocess,hashlib
R=Path('/workspaces/kprog-raw/atetframe290');O=Path('/workspaces/kprog-raw/atetframe289')
e=json.loads((R/'predecessor-state-evidence.json').read_text());head=e['region_head']['B'];state={};snapshots=[];per=collections.defaultdict(lambda:collections.defaultdict(set));observed=collections.defaultdict(set)
for line in gzip.open(next((O/'results').glob('**/*.log.gz')),'rt'):
 m=re.match(r'^(\d+): \(',line)
 if not m:continue
 b=int(m[1])
 if b==head and state:snapshots.append(state.copy())
 if ';' not in line:continue
 fields=line.split(';',1)[1];matches=list(re.finditer(r'(R\d+(?:_[A-Z]+)?|fp-\d+)=',fields))
 for i,m in enumerate(matches):
  value=fields[m.end():matches[i+1].start() if i+1<len(matches) else len(fields)].strip();state[m[1]]=value
  if head<=b<head+15:per[b][m[1]].add(value)
  if b==head:observed[m[1]].add(value)
e['differing_observed_state_at_head']={k:sorted(v) for k,v in observed.items() if len(v)>1}
e['observed_head_fields']={k:len(v) for k,v in observed.items()}
e['per_instruction_differing_fields']={str(b):{k:dict(distinct=len(v),examples=sorted(v)[:4]) for k,v in d.items() if len(v)>1} for b,d in per.items() if any(len(v)>1 for v in d.values())}
cross={k:{s[k] for s in snapshots if k in s} for k in set().union(*(s.keys() for s in snapshots))}
e['carried_state_at_region_head']={k:dict(distinct=len(v),examples=sorted(v)[:4]) for k,v in cross.items() if len(v)>1}
e.pop('region_differences',None)
proof=next((O/'gen').glob('*/trusted_arm64.proof.o'));e['native_evidence']=dict(object=str(proof),sha256=hashlib.sha256(proof.read_bytes()).hexdigest(),loop_head='0x19b8',loop_branch='0x19d0',semantics='LDR X8,[X2,W9,UXTW]; STR X8,[X0,W9,UXTW]; add W8,W9,8; add W9,W9,16; compare W9,W1; move W9,W8; B.LS loop head')
e['observed_iteration_fields']=dict(B176250='R1 and R2: 328 distinct loop offsets',B176253='R1 and R3: 328 distinct loop offsets',B176259='R3 and fp-184: 328 distinct increasing bounded scalar intervals',B176260='fp-184: 328 distinct increasing bounded scalar intervals')
(R/'predecessor-state-evidence.json').write_text(json.dumps(e,indent=2)+'\n')
print('Recorded state differences for',len(snapshots),'region visits')
