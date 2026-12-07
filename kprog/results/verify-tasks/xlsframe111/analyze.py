"""Summarize complete counters and explicitly logged incoming states; no program load."""
from pathlib import Path
import bisect,collections,csv,gzip,hashlib,json,re,struct
from elftools.elf.elffile import ELFFile
D=Path('/workspaces/kprog-raw/xlsframe110/diagnostic')
R=Path('/workspaces/kprog-raw/xlsframe111/analysis')
CAP=1048576
with gzip.open('/workspaces/kprog-raw/xlsframe110/btf-native-map.json.gz','rt') as f: mapping=json.load(f)
old=json.loads(Path('/workspaces/repository/kprog/results/verify-tasks/xlsframe100/grouped-visits.json').read_text())
B=next(Path('/workspaces/kprog-raw/xlsframe109/gen').glob('*/trusted_x86.bpf.o'))
assert hashlib.sha256(B.read_bytes()).hexdigest()==mapping['B_sha256']
with B.open('rb') as f:
 elf=ELFFile(f);code=elf.get_section_by_name('kprobe/trusted').data()+elf.get_section_by_name('.text').data()
slots=len(code)//8
assert slots<=CAP
rows={int(r['B']):int(r['visits']) for r in csv.DictReader((D/'visits.tsv').open(),delimiter='\t')}
assert (D/'preflight.tsv').read_text()=='B\tvisits\n'
assert not rows.get(CAP,0), 'kernel read failures'
assert not rows.get(CAP+1,0), 'counter index outside capacity'
counts={b:c for b,c in rows.items() if b<CAP}
assert max(counts)<slots
processed=rows[CAP+2]; raw=sum(counts.values())
# Verify that auxiliary load probes share only the two straight-line entry slots.
assert all(struct.unpack_from('<B',code,i*8)[0]&7 not in (5,6) for i in (0,1)), 'entry slots must fall through'
for i in range(slots):
 op,regs,off,imm=struct.unpack_from('<BBhi',code,i*8)
 if op&7 in (5,6) and op&0xf0 not in (0x80,0x90): assert i+off+1 not in (0,1)
 if op==0x85 and regs>>4==1: assert i+imm+1 not in (0,1)
assert counts[0]==counts[1]
aux=counts[0]+counts[1]-2;counts[0]=counts[1]=1
assert raw-aux==sum(counts.values())==processed
starts=[r['B'] for r in mapping['rows']]
def site(b):
 k=bisect.bisect_right(starts,b)-1
 return mapping['rows'][k] if k>=0 else {}
owner={int(b,16):i for i,r in enumerate(old['call_regions']) for b in r['blocks']};heads=sorted(owner)
def block(p):
 k=bisect.bisect_right(heads,int(p,16))-1
 return heads[k] if k>=0 else None
by_region=collections.Counter();by_block=collections.Counter();native=collections.Counter();unmapped=0;details=[]
for b,c in counts.items():
 p=site(b).get('P');h=block(p) if p else None
 if h is None:unmapped+=c
 else:by_region[owner[h]]+=c;by_block[h]+=c;native[p]+=c
 details.append(dict(B=b,visits=c,P=p,block=hex(h) if h is not None else None))
regions=[dict(call=old['call_regions'][i]['nearest_dominating_call'],visits=c,blocks=old['call_regions'][i]['blocks']) for i,c in by_region.most_common()]
loops=[]
for loop in old['loops']:
 heads_in_loop={int(h,16) for h in loop['blocks']}
 visits=sum(by_block[h] for h in heads_in_loop)
 head_B=next((d['B'] for d in sorted(details,key=lambda d:d['B']) if d['P']==loop['head']),None)
 loops.append(dict(head=loop['head'],visits=visits,head_B=head_B,head_visits=counts.get(head_B,0),blocks=loop['blocks'],native_instructions=loop['native_instructions']))
loops.sort(key=lambda l:-l['visits'])
leading_blocks=set(next(r['blocks'] for r in regions if r['call']['P']=='0x1654'))
leading_B=sorted((d for d in details if d['block'] in leading_blocks),key=lambda d:-d['visits'])[:12]
# Include native CFG loop heads in the named region and lowered backward edges.
region_loops=[l for l in loops if leading_blocks.intersection(l['blocks'])]
backedges=[]
for i in range(slots):
 op,regs,off,imm=struct.unpack_from('<BBhi',code,i*8)
 if op&7 in (5,6) and op&0xf0 not in (0x80,0x90) and off<0:
  target=i+off+1;p=site(target).get('P');h=block(p) if p else None
  if h is not None and hex(h) in leading_blocks:
   backedges.append(dict(source_B=i,target_B=target,P=p,target_visits=counts.get(target,0)))
selected={d['B'] for d in leading_B}|{l['head_B'] for l in region_loops if l['head_B'] is not None}|{e['target_B'] for e in backedges}

samples=collections.defaultdict(list);observations=collections.Counter();fields=collections.defaultdict(lambda:collections.defaultdict(set));terminal=[];last_B=None;insn_text={}
from_pat=re.compile(r'^from (\d+) to (\d+)(?: \(speculative execution\))?:(.*)')
insn_pat=re.compile(r'^(\d+): \([a-f0-9]{2}\) (.*)')
log=D/'full-state.log.gz';opener=gzip.open if log.exists() else open
if not log.exists():log=D/'full-state.log'
with opener(log,'rt',errors='replace') as f:
 for line in f:
  m=from_pat.match(line)
  if m:
   b=int(m[2]);state=m[3].strip()
   if b in selected:
    observations[b]+=1
    if state not in samples[b] and len(samples[b])<32:samples[b].append(state)
    for field,value in re.findall(r'(R\d+(?:_[a-z]+)?|fp-?\d+)=([^ ]+)',state):
     if len(fields[b][field])<32:fields[b][field].add(value)
  m=insn_pat.match(line)
  if m:
   last_B=int(m[1])
   if last_B in selected:insn_text.setdefault(last_B,m[2].split(';')[0].strip())
  if line.startswith(('processed ','stack depth ','BPF program is too large.','verification time ')):terminal.append(line.strip())
text='\n'.join(terminal);m=re.search(r'processed (\d+) insns',text)
assert m and int(m[1])==processed,'terminal/counter processing totals differ'
incoming=[dict(B=b,P=site(b).get('P'),instruction=insn_text.get(b),visits=counts.get(b,0),explicit_incoming_observations=observations[b],samples=samples[b],varying_fields={k:sorted(v) for k,v in fields[b].items() if len(v)>1}) for b in sorted(selected)]
report=dict(request='post-LSEu4v',source_commit=mapping['source_commit'],diagnostic_only=True,indexed_verdict_unchanged=True,scope='whole-run counters; incoming states are explicitly logged branch arrivals',B_slots=slots,counter_capacity=CAP,read_failures=rows.get(CAP,0),out_of_range=rows.get(CAP+1,0),raw_visits=raw,auxiliary_visits=aux,target_visits=processed,unmapped_visits=unmapped,last_logged_B=last_B,terminal=terminal,regions=regions,loops=loops,named_region_native_loops=region_loops,named_region_backward_edges=backedges,leading_region_instructions=leading_B,incoming_states=incoming,caveats=old['caveats']+['State samples contain at most 32 distinct strings per selected instruction; sequential arrivals need not print a full incoming state.'])
assert sum(by_region.values())+unmapped==processed
(R/'instruction-counts.json').write_text(json.dumps(counts,separators=(',',':'))+'\n')
(R/'grouped-visits.json').write_text(json.dumps(report,indent=2)+'\n')
summary={k:v for k,v in report.items() if k not in ['regions','loops','incoming_states','named_region_native_loops','named_region_backward_edges']};summary.update(regions=regions[:5],loops=loops[:8],incoming_state_observation_counts={str(b):observations[b] for b in sorted(selected)})
(R/'diagnostic-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print('Whole-run target visits',processed,'slots',slots,'unmapped',unmapped,'last B',last_B)
for r in regions[:3]:print('Region',r['call']['P'],'visits',r['visits'])
for l in loops[:3]:print('Loop',l['head'],'visits',l['visits'],'head B',l['head_B'])
