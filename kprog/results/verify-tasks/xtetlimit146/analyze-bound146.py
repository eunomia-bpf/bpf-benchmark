import gzip, hashlib, json, re
from pathlib import Path
R=Path('/workspaces/kprog-raw/xtetlimit145')
D=Path('/workspaces/kprog-raw/xtetlimit144/diagnostic')
native=json.loads((R/'native-decoded.json').read_text())['native']
heads=json.loads((R/'after-head-states.json').read_text())
hist=json.loads((D/'histogram.json').read_text())
old=json.loads(Path('/workspaces/repository/kprog/results/verify-tasks/xtetlimit141/before-head-states.json').read_text())
before={x['P']:x for x in old['heads']}
comparison=[]
for x in heads['heads']:
 b=before.get(x['P'],{})
 comparison.append(dict(P=x['P'],before_B=b.get('B'),after_B=x['B'],before_distinct=b.get('observed_distinct_incoming_signatures'),after_distinct=x['observed_distinct_incoming_signatures'],before_visits=b.get('full_counter_visits'),after_visits=x['full_counter_visits']))
regions=[x for x in hist['P_regions']['64'] if x['P_start']=='0x1d00']
counts=dict(join_comparison=comparison,P0x1d00=dict(before_visits=3452934,after=regions[0]),terminal=hist['terminal'],source_commit=hist['source_commit'],comparison_receipt='xtetlimit141')
(R/'join-comparison146.json').write_text(json.dumps(counts,indent=2)+'\n')
# Retain compact address state, with the full trace remaining in its original file.
last=None; prior=None; state=None; matches=0
with gzip.open(D/'full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  if line.startswith('12284: R0=') and 'R5=' in line:
   prior=line.strip()
  if line.startswith('mark_precise: frame0: parent state') and 'R5=' in line:
   state=line.strip()
  if line.startswith('12290: (79)'):
   matches+=1;last=dict(instruction='B12290',address_state=prior,registers={k:v.strip() for k,v in (part.split('=',1) for part in re.split(r' (?=(?:R\d+|fp-\d+)=)', (state or '').split('state regs=',1)[-1]) if re.match(r'^(?:R\d+|fp-\d+)=',part)) if k in {'R0','R5','R6','R8','fp-40','fp-320','fp-408','fp-424','fp-448','fp-464','fp-472'}})
assert last is not None
last['captured_entries']=matches
last['first_refusal_B']=12290
last['source_P']='0xce4'
last['verdict']='refused'
last['indexed_verdict_unchanged']=True
(R/'address-state146.json').write_text(json.dumps(last,indent=2)+'\n')
# Check the exact source integer calculation, including all condition flags
# needed by its min/borrow selection. The two source regions use this identity.
MASK=(1<<32)-1
checks=0
for r in range(4097):
 values={0,1,7,8,126,127,128,255,256,4095,4096,4097,(1<<31)-1,1<<31,MASK}
 values.update(x for x in (r-1,r,r+1) if 0<=x<=MASK)
 for n in values:
  borrow=int(n<r);selected=r if n>r else n
  amount=(selected+borrow)&MASK
  out=(r-amount)&MASK
  expected=r-n-1 if n<r else 0
  assert out==expected and 0<=out<=r and amount<=r
  assert r-amount==out
  checks+=1
# Check the second copy's source offset and each reached 8-byte load.
loads=0
for total in (4096,4086):
 for remaining in range(total+1):
  length=4096-remaining
  # Both starts are base+remaining: optional suffix changes the initial total,
  # while the source final length calculation still subtracts from 4096.
  cap=min(length,127);skip=max(length-127,0)
  for index in range(0,max(cap-7,0),8):
   assert 0<=remaining+skip+index
   assert remaining+skip+index+8<=4096
   loads+=1
proof=dict(source_commit=hist['source_commit'],integer_width=32,boundary_transition_checks=checks,copy_load_checks=loads,
 transition_identity='r - (min(n,r) + (n < r)) = (n < r ? r - n - 1 : 0)',
 transition_domain='0 <= r <= 4096; arbitrary uint32 n',
 incoming_invariant='cursor = buffer_base + remaining; initial pairs are (4096,4096) or (4086,4086)',
 cursor_update='cursor_next = buffer_base + (cursor - buffer_base - amount)',
 guard='amount <= remaining implies no borrow at P0x9d5/P0x2b47; result <=4095 whenever the iteration consumes at least one byte',
 final_copy='L=4096-remaining; skip=max(L-127,0); cap=min(L,127); each reached load has index+8 <= cap',
 analytical_bound='remaining + skip + index + 8 <= 4096',
 qualifications='The arithmetic identity is exact on the stated domain. Boundary sampling validates its transcription; it is not a machine-checked whole-program induction. Callback effects and all CFG ingress must be covered before using the invariant in production.',
 lowering_status='Existing B loses the count/cursor relation. No native-unbounded conclusion is made. No narrowing or new assumptions were added.')
(R/'bound-analysis146.json').write_text(json.dumps(proof,indent=2)+'\n')
selected=[x for x in native if any(lo<=int(x['P'],16)<=hi for lo,hi in [(0x50f,0x516),(0x58e,0x5c3),(0x61a,0x62b),(0x991,0x9e5),(0xa3d,0xa48),(0xaae,0xab9),(0xb22,0xb97),(0xcc4,0xcf7),(0x2b0f,0x2b77),(0x2bb9,0x2bc0),(0x2bfd,0x2c13)])]
(R/'native-bound-evidence146.json').write_text(json.dumps(dict(source_commit=hist['source_commit'],native=selected),indent=2)+'\n')
print(json.dumps(dict(join_distinct=[(x['P'],x['before_distinct'],x['after_distinct']) for x in comparison[:2]],P0x1d00_visits=regions[0]['visits'],transition_checks=checks,copy_load_checks=loads,refusal_B=12290)))
