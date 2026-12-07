from pathlib import Path
import bisect,collections,gzip,hashlib,json,re,struct,sys
baseline="--baseline" in sys.argv
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xlsframe114')
O=Path('/workspaces/kprog-raw/xlsframe112/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v/trusted_x86.bpf.o')
if baseline:O=Path('/workspaces/kprog-raw/xlsframe109/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v/trusted_x86.bpf.o')
map_path='/workspaces/kprog-raw/xlsframe110/btf-native-map.json.gz' if baseline else '/workspaces/kprog-raw/xlsframe113/btf-native-map.json.gz'
m=json.load(gzip.open(map_path,'rt')); rows=m['rows']; starts=[r['B'] for r in rows]
with O.open('rb') as f:
 e=ELFFile(f);code=e.get_section_by_name('kprobe/trusted').data()+e.get_section_by_name('.text').data()
assert hashlib.sha256(O.read_bytes()).hexdigest()==m['B_sha256']
ops=list(struct.iter_unpack('<BBhi',code)); N=len(ops)
def origin(b):
 k=bisect.bisect_right(starts,b)-1
 if k<0:return dict(B=b)
 r=rows[k];return dict(B=b,P=r.get('P'),native=r.get('native'),source=r.get('text'),line=r.get('line'))
def successors(b):
 op,reg,off,imm=ops[b];cls=op&7;kind=op&0xf0
 if cls in (5,6):
  if kind==0x90:return []
  if kind==0x00:return [b+off+1]
  if kind!=0x80:return [b+1,b+off+1]
 return [b+2 if op==0x18 else b+1] if b+1<N else []
pred=collections.defaultdict(list)
for b in range(N):
 for s in successors(b):
  if 0<=s<N:pred[s].append(b)
def effect(b,field):
 op,reg,off,imm=ops[b];dst=reg&15;src=reg>>4;cls=op&7
 if field.startswith('fp'):
  slot=int(field[2:]);width={0:4,8:2,16:1,24:8}.get(op&24,0)
  if cls==1 and src==10:return ('read' if off<slot+8 and off+width>slot else '')
  if cls in (2,3) and dst==10:return ('write' if off<=slot and off+width>=slot+8 else '')
  return ''
 r=int(re.match(r'R(\d+)',field)[1]);read=False;write=False
 if cls==0 and op==0x18:write=dst==r
 elif cls==1:read=src==r;write=dst==r
 elif cls==2:read=dst==r
 elif cls==3:read=dst==r or src==r
 elif cls in (4,7):
  write=dst==r;read=(dst==r and op&0xf0 not in (0xb0,)) or (bool(op&8) and src==r)
 elif cls in (5,6):
  kind=op&0xf0
  if kind==0x80:read=r in range(1,6);write=r in range(6)
  elif kind==0x90:read=r==0
  elif kind!=0:read=dst==r or (bool(op&8) and src==r)
 if read:return 'read'
 return 'write' if write else ''
def witness(site,field,back=False):
 q=collections.deque(pred[site] if back else [site]);seen=set();found=[]
 while q and len(seen)<20000 and len(found)<5:
  b=q.popleft()
  if b in seen or not 0<=b<N:continue
  seen.add(b);ef=effect(b,field)
  if (ef=='write' if back else bool(ef)):
   if back or ef=='read':found.append(origin(b))
   continue
  q.extend(pred[b] if back else successors(b))
 return dict(witnesses=found,visited=len(seen),bounded=bool(q))
sites=([194865,256423,min(r['B'] for r in rows if r.get('P')=='0x3746')] if baseline else [235721,254017,244580]);states=collections.defaultdict(list);full=collections.Counter()
pat=re.compile(r'^from (\d+) to (\d+)(?: \(speculative execution\))?:(.*)')
fpat=re.compile(r'(?<!\w)(R\d+(?:_[a-z]+)?|fp-?\d+)=')
log_path='/workspaces/kprog-raw/xlsframe110/diagnostic/full-state.log.gz' if baseline else '/workspaces/kprog-raw/xlsframe113/diagnostic/full-state.log.gz'
with gzip.open(log_path,'rt',errors='replace') as f:
 for line in f:
  a=pat.match(line)
  if a and int(a[2]) in sites:
   b=int(a[2]);s=a[3].strip();full[b]+=1
   if s=='safe':continue
   fs=list(fpat.finditer(s));fields={v[1]:s[v.end():fs[j+1].start() if j+1<len(fs) else len(s)].strip() for j,v in enumerate(fs)}
   states[b].append(dict(from_B=int(a[1]),fields=fields))
reports=[]
for b in sites:
 vals=collections.defaultdict(collections.Counter)
 for s in states[b]:
  for field,value in s['fields'].items():vals[field][re.sub(r'id=\d+,?','',value)]+=1
 varying=[]
 for field,counts in vals.items():
  if len(counts)<2:continue
  use=witness(b,field)
  varying.append(dict(field=field,normalized_values=dict(counts),first_read_witness=use,producer_witness=witness(b,field,True)))
 reports.append(dict(site=origin(b),explicit_arrivals=full[b],state_records=len(states[b]),varying_fields=varying))
x=dict(request='post-LSEu4v',source_commit=m['source_commit'],B_sha256=hashlib.sha256(O.read_bytes()).hexdigest(),sites=reports,limits=['ID numbers removed only for grouping, original retained log unchanged.','Direct fp accesses are tracked; stack aliases and subprogram callees are not followed.','Read-before-write witnesses establish a possible future use, not checker precision or a failed state-inclusion comparison.','Predecessor searches are bounded at 20000 instructions and five witnesses; bounded=true marks an incomplete search.','Incoming logs report arrivals, not which pair failed state inclusion.'])
(R/('baseline-live-state-evidence.json' if baseline else 'live-state-evidence.json')).write_text(json.dumps(x,indent=2)+'\n')
for s in reports:
 live=[v for v in s['varying_fields'] if v['first_read_witness']['witnesses']]
 print(s['site']['P'],'arrivals',s['explicit_arrivals'],'records',s['state_records'],'varying',len(s['varying_fields']),'read witnesses',len(live))
 for v in live:print(v['field'],len(v['normalized_values']),'values; use',','.join(str(w.get('P')) for w in v['first_read_witness']['witnesses'][:3]))
