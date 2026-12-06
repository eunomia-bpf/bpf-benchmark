import gzip,json,re
from pathlib import Path
R=Path('/workspaces/kprog-raw/xtetlimit116');P=Path('/workspaces/kprog-raw/xtetlimit115/diagnostic/full-state.log.gz')
last=None;terminal={}
with gzip.open(P,'rt',errors='replace') as f:
 for line in f:
  m=re.match(r'^(\d+): \([a-f0-9]{2}\)',line)
  if m:last=int(m[1])
  if line.startswith('BPF program is too large.'):
   terminal.update(verdict='refused',reason='processed instruction limit',last_B_before_reason=last,reason_text=line.strip())
  if line.startswith('processed '):terminal['summary']=line.strip()
  if line.startswith('verification time '):terminal['verification_time']=line.strip()
assert terminal['summary'].startswith('processed 16777217 insns (limit 16777216)')
s=json.loads((R/'regional-evidence.json').read_text());s['diagnostic_terminal']=terminal
s['normal_log_footer_present']=False
s['full_capture_footer_present']=True
s['majority_region_fraction']=s['majority_region_visits']/s['region_visits']
s['stack_restore_plus_store_visits']=s['native_categories']['native_stack_load']+s['native_categories']['native_store']
s['stack_restore_plus_store_region_fraction']=s['stack_restore_plus_store_visits']/s['region_visits']
s['stack_restore_plus_store_processed_fraction']=s['stack_restore_plus_store_visits']/s['processed_in_indexed_verdict']
(R/'regional-evidence.json').write_text(json.dumps(s,indent=2)+'\n')
print(json.dumps(terminal));print('regional_fraction',s['stack_restore_plus_store_region_fraction'],'processed_fraction',s['stack_restore_plus_store_processed_fraction'])
