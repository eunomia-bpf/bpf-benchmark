import contextlib,io,json,runpy,sys
from pathlib import Path
out=Path('/workspaces/kprog-raw/copyhelper177')
sys.argv=['probe.py','/var/tmp/kprog-worktrees/kprog-copyhelper176',str(out)]
with contextlib.redirect_stdout(io.StringIO()):d=runpy.run_path(str(out/'probe.py'))
isa=d['isa'];main=d['main'];pair=d['pair'];loops=d['loops'];loop=loops[0x1135]
matches=[i.addr for i in main if i.mnemonic=='mov' and i.operands==('rcx','QWORD PTR [r15+rcx*1]')]
assert matches==[0x1138],matches
assert loop['counter']=='X86_RCX' and loop['source']=='X86_R15'
cases=0;starts=set();at256=set();active=0
for remaining in range(4097):
 count=(4096-remaining)&4095
 if count<8:continue
 active+=1;counter=0
 while True:
  address=remaining+counter
  assert 0<=address<=4096-8
  starts.add(address);cases+=1
  if counter==256:at256.add(address)
  counter+=8
  if counter+8>count:break
 assert counter==count&~7
result=dict(candidate='acd98963fd0c43fc18651a28f605c0086d13d62e',B=12095,P='0x1138',native_matches=[hex(p) for p in matches],root='0x10b0',pair=pair,loop={k:([hex(i.addr) for i in v] if k=='body' else v) for k,v in loop.items()},remaining_values=4097,active_remaining_values=active,loop_load_cases=cases,source_start_interval=[min(starts),max(starts)],source_interval_at_counter_256=[min(at256),max(at256)],tail_facts=[hex(p) for p in d['facts']],all_byte_addresses_within_4096=True)
(out/'bulk-loop-evidence.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ['B','P','remaining_values','active_remaining_values','loop_load_cases','source_start_interval','source_interval_at_counter_256']}))
