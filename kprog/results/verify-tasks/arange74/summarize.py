from pathlib import Path
import gzip,hashlib,json,re,sys
from collections import deque
import map_b
R=Path('/workspaces/kprog-raw/arange74');old=Path('/workspaces/kprog-raw/arange73')
rows=[]
for phase in ['arange73-001','arange73-002']:
 for record in json.loads((old/(phase+'-verdicts.json')).read_text()):
  if 'verdict' not in record:continue
  log=Path(record['log']);tail=deque(maxlen=10)
  with gzip.open(log,'rt',errors='replace') as stream:
   for line in stream:tail.append(line.rstrip())
  text='\n'.join(tail)
  stats=re.search(r'processed (\d+) insns \(limit (\d+)\) max_states_per_insn (\d+) total_states (\d+) peak_states (\d+) mark_read (\d+)',text)
  assert stats and record['verdict']=='refused'
  B=old/'gen'/record['request']/'trusted_arm64.bpf.o';map_b.B=B
  mapping=map_b.map_indices([176746])[0]
  assert mapping['line']==7045 and 'ARM64_OP_LDP' in mapping['text']
  row=dict(request=record['request'],application='tetragon',source_commit=record['source_commit'],verify_source_commit='c65d03ba6587a59916d4e33853e8757c12664b10',verdict=record['verdict'],B=str(B),B_sha256=hashlib.sha256(B.read_bytes()).hexdigest(),comparison=record['comparison'],claim_state='reserved',index=record['index'],log=str(log),log_sha256=hashlib.sha256(log.read_bytes()).hexdigest(),archive=str(old/(phase+'-result.tar.gz')),first_refusal_instruction=176746,source_mapping=mapping,terminal_log=list(tail),metrics=dict(zip(['processed','limit','max_states_per_insn','total_states','peak_states','mark_read'],map(int,stats.groups()))),frame_sections=record['sections'],rounded_chain=record['rounded_chain'])
  rows.append(row)
(R/'verdicts.json').write_text(json.dumps(rows,indent=2)+'\n')
for row in rows:print(row['request'].rsplit('-',1)[1],row['verdict'],'B'+str(row['first_refusal_instruction']),'processed='+str(row['metrics']['processed']),'source line='+str(row['source_mapping']['line']))
