import bisect,collections,csv,gzip,hashlib,json,re,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xframe170/diagnostic')
identity=json.loads((R/'identity.json').read_text());B=Path(identity['object'])
assert hashlib.sha256(B.read_bytes()).hexdigest()==identity['sha256']
with B.open('rb') as f:
 e=ELFFile(f);sections=[e.get_section_by_name(n) for n in ('kprobe/trusted','.text')];code=b''.join(s.data() for s in sections if s)
 b=e.get_section_by_name('.BTF').data();ext=e.get_section_by_name('.BTF.ext').data()
h=struct.unpack_from('<I',b,4)[0];so,sl=struct.unpack_from('<II',b,16);strings=b[h+so:h+so+sl]
def string(off):return strings[off:strings.index(b'\0',off)].decode(errors='replace')
h=struct.unpack_from('<I',ext,4)[0];lo,ll=struct.unpack_from('<II',ext,16);buf=ext[h+lo:h+lo+ll];size=struct.unpack_from('<I',buf)[0];pos=4;records=[]
while pos<len(buf):
 sec,count=struct.unpack_from('<II',buf,pos);pos+=8
 for _ in range(count):
  off,file,line,lc=struct.unpack_from('<IIII',buf,pos);pos+=size
  if string(sec)=='kprobe/trusted':records.append(dict(B=off//8,file=string(file),text=string(line),line=lc>>10))
records.sort(key=lambda r:r['B']);keys=[r['B'] for r in records]
def source(i):
 k=bisect.bisect_right(keys,i)-1
 return records[k] if k>=0 else None
rows={int(r['B']):int(r['visits']) for r in csv.DictReader((R/'visits.tsv').open(),delimiter='\t')}
assert not rows.get(524288,0) and not rows.get(524289,0)
assert (R/'preflight.tsv').read_text()=='B\tvisits\n'
counts={b:c for b,c in rows.items() if b<524288};processed=rows.get(524290,0);raw=sum(counts.values())
auxiliary={}
if counts.get(0)==counts.get(1) and counts.get(0,0)>=1:
 assert struct.unpack_from('<BBhi',code,0)[0]==0xb7 and struct.unpack_from('<BBhi',code,8)[0]==0x7b
 for i in range(len(code)//8):
  op,regs,off,imm=struct.unpack_from('<BBhi',code,i*8)
  if op&7 in (5,6) and op&0xf0 not in (0x80,0x90):assert i+off+1 not in (0,1)
  if op==0x85 and regs>>4==1:assert i+imm+1 not in (0,1)
 auxiliary={0:counts[0]-1,1:counts[1]-1};counts[0]=counts[1]=1
assert raw==processed+sum(auxiliary.values())
assert sum(counts.values())==processed
# Merge overlapping backward-edge spans into disjoint instruction regions.
spans=[];backedges=[]
for i in range(len(code)//8):
 op,regs,off,imm=struct.unpack_from('<BBhi',code,i*8)
 if op&7 in (5,6) and op&0xf0 not in (0x80,0x90) and off<0:
  head=i+off+1;backedges.append((head,i));spans.append((head,i))
merged=[]
for lo,hi in sorted(spans):
 if merged and lo<=merged[-1][1]:merged[-1][1]=max(hi,merged[-1][1])
 else:merged.append([lo,hi])
regions=[]
for lo,hi in merged:
 visits=sum(c for b,c in counts.items() if lo<=b<=hi)
 heads=sorted(set(a for a,z in backedges if lo<=a<=z<=hi),key=lambda a:-counts.get(a,0))
 regions.append(dict(first_B=lo,last_B=hi,visits=visits,fraction=visits/processed,heads=[dict(B=a,visits=counts.get(a,0),source=source(a)) for a in heads[:12]]))
regions.sort(key=lambda r:-r['visits']);leading=regions[0]['heads'][0]['B'] if regions else None
head_values=collections.defaultdict(set);head_records=0;terminal=[];last_b=None
state_re=re.compile(r'(?<![\w-])((?:R\d+|fp-\d+)(?:_w)?)=(.*?)(?=;?\s+(?:R\d+|fp-\d+)(?:_w)?=|$)')
full=R/'full-state.log';stream=full.open('rt',errors='replace') if full.exists() else gzip.open(R/'full-state.log.gz','rt',errors='replace')
with stream:
 for line in stream:
  m=re.match(r'^(\d+):',line)
  if m:last_b=int(m[1])
  current=m and int(m[1])==leading and re.search(r'\bR\d+(?:_w)?=',line)
  target=re.match(r'from \d+ to (\d+):',line)
  if current or (target and int(target[1])==leading):
   head_records+=1
   for name,value in state_re.findall(line.rstrip()):head_values[name].add(value.strip().rstrip(';'))
  if line.startswith(('processed ','stack depth ','BPF program is too large.','verification time ')):terminal.append(line.strip())
forms=sorted([dict(value=k,forms=len(v),examples=sorted(v)[:8]) for k,v in head_values.items()],key=lambda r:-r['forms'])
bins=collections.Counter()
for b,c in counts.items():bins[b//1024*1024]+=c
block_regions=[dict(first_B=b,last_B=b+1023,visits=c,fraction=c/processed,source=source(b)) for b,c in bins.most_common(3)]
report=dict(instruction_regions_1024=block_regions,**identity,processed=processed,raw_counter_sum=raw,auxiliary_entry_visits=auxiliary,total_counter_visits=sum(counts.values()),distinct_B=len(counts),terminal=terminal,last_logged_B=last_b,regions=regions,three_largest_regions=regions[:3],leading_loop_head=leading,explicit_head_records=head_records,value_forms=forms,capture_scope='whole-run counters; value forms from retained rotating log suffix',top_instructions=[dict(B=b,visits=c,source=source(b)) for b,c in sorted(counts.items(),key=lambda x:-x[1])[:20]])
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:report[k] for k in ('processed','distinct_B','leading_loop_head','explicit_head_records')}))
print('region counts',[(r['first_B'],r['last_B'],r['visits']) for r in regions[:3]])
print('value forms',[(r['value'],r['forms']) for r in forms[:5]])
