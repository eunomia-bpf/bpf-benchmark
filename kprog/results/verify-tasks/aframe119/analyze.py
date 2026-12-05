from pathlib import Path
import bisect,collections,gzip,hashlib,json,re,struct
from elftools.elf.elffile import ELFFile
root=Path('/workspaces/kprog-raw/aframe119')
old=Path('/workspaces/kprog-raw/aframe118')
obj=Path('/workspaces/kprog-raw/aframe116/gen-combined/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY/trusted_arm64.bpf.o')
identity=json.loads((old/'diagnostic/identity.json').read_text())
assert hashlib.sha256(obj.read_bytes()).hexdigest()==identity['B_sha256']
sections={}
with obj.open('rb') as stream:
 e=ELFFile(stream);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b)
 strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(n): return strings[n:strings.index(0,n)].decode(errors='replace')
 ext=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',ext)
 off,end=h[3]+h[6],h[3]+h[6]+h[7];size=struct.unpack_from('<I',ext,off)[0];off+=4
 while off<end:
  section,n=struct.unpack_from('<II',ext,off);off+=8;rows=[]
  for _ in range(n):
   ins,file,line,col=struct.unpack_from('<IIII',ext,off);off+=size
   rows.append(dict(B=ins//8,file=st(file),text=st(line),line=col>>10))
  sections[st(section)]=rows
 base=e.get_section_by_name('kprobe/trusted').data_size//8
starts={k:[r['B'] for r in v] for k,v in sections.items()}
def mapping(n):
 section='.text' if n>=base else 'kprobe/trusted';idx=n-base if n>=base else n
 q=bisect.bisect_right(starts[section],idx)-1
 return dict(sections[section][q],section=section) if q>=0 else {}
counts=collections.Counter();instructions={};tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
selected={};groups={}
for section,rows in sections.items():
 for i,row in enumerate(rows):
  t=row['text'];group='fill' if 'GROUPED_MEMSET' in t else 'iterator' if 'bpf_for(' in t else None
  if group:
   a=row['B']+(base if section=='.text' else 0)
   stop=rows[i+1]['B']+(base if section=='.text' else 0) if i+1<len(rows) else a+1
   for n in range(a,stop): groups[n]=group
for n in range(10818,11080):groups[n]='copy_tail'
values=collections.defaultdict(lambda:collections.defaultdict(collections.Counter))
rawids=collections.defaultdict(set)
with gzip.open(old/'diagnostic/full-state.log.gz','rt',errors='replace') as stream:
 for line in stream:
  m=pat.match(line)
  if not m:continue
  n=int(m[1]);counts[n]+=1;instructions.setdefault(n,line.split(';',1)[0].strip())
  if n not in groups:continue
  state=line.split(';',1)[1].strip() if ';' in line else ''
  state=re.sub(r'\s+refs=[^ ]+', '', state)
  ms=list(tokens.finditer(state))
  for i,t in enumerate(ms):
   value=state[t.end():ms[i+1].start() if i+1<len(ms) else len(state)].strip()
   normalized=re.sub(r'(?<![A-Za-z_])id=\d+,?','',value)
   normalized=re.sub(r'(ref_id|ref_obj_id)=\d+', r'\1=<identity>', normalized)
   bucket=values[n][t[1]]
   if normalized in bucket or len(bucket)<256:bucket[normalized]+=1
result=dict(identity=identity,normalization='Remove scalar/pointer id=N labels and trailing global refs; replace ref_id/ref_obj_id numbers with identity placeholders. Retain map names, offsets, iterator states/depth, and scalar intervals.',capture=str(old/'diagnostic/full-state.log.gz'),captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),groups={})
for group in ['copy_tail','iterator','fill']:
 rows=[]
 for n in sorted(groups):
  if groups[n]!=group:continue
  dims={k:dict(distinct=len(c),cap_reached=len(c)>=256,values=sorted(c),common=c.most_common(5)) for k,c in values[n].items()}
  if counts[n]:rows.append(dict(B=n,visits=counts[n],instruction=instructions[n],source=mapping(n),registers=dims))
 result['groups'][group]=dict(visits=sum(r['visits'] for r in rows),instructions=rows)
(root/'instruction-evidence.json').write_text(json.dumps(result,indent=2)+'\n')
print('visits',result['captured_instruction_visits'],'instructions',result['distinct_instructions'])
for k,v in result['groups'].items():print(k,'visits',v['visits'],'instructions',len(v['instructions']))
