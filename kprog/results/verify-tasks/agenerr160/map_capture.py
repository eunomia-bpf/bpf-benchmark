from pathlib import Path
import struct,json,gzip,re,collections,bisect
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/agenerr160');P=Path('/workspaces/kprog-raw/agenerr158/candidate/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz/trusted_arm64.bpf.o')
with P.open('rb') as f:
 e=ELFFile(f); b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:];name=lambda o:strings[o:strings.index(b'\0',o)].decode(errors='replace');b=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',b);d=b[h[3]+h[6]:h[3]+h[6]+h[7]];size=struct.unpack_from('<I',d)[0];i=4;mapping={}
 while i<len(d):
  sec,n=struct.unpack_from('<II',d,i);i+=8;lines=[]
  for _ in range(n):
   off,fn,src,lc=struct.unpack_from('<IIII',d,i);i+=size;lines.append((off//8,name(fn),name(src),lc>>10))
  mapping[name(sec)]=lines
source=Path('/var/tmp/kprog-tmp/agenerr158/candidate.c').read_text().splitlines()
def location(n):
 sec='kprobe/trusted' if n<64859 else '.text';n0=n if n<64859 else n-64859;lines=mapping[sec];k=bisect.bisect_right([v[0] for v in lines],n0)-1;off,fn,s,ln=lines[k];result=dict(B=n,section=sec,line=ln,text=s)
 if fn.endswith('.bpf.c'):
  c=source[max(0,ln-80):ln];comments=[v.strip() for v in c if '/* 0x' in v];result.update(P=comments[-1] if comments else None,context=source[max(0,ln-5):ln+2])
 return result
counts=collections.Counter();calls=collections.Counter();samples=collections.defaultdict(list);instructions={};pat=re.compile(r'^(\d+): \([a-f0-9]{2}\)');targets={53075,53080,53081,42941,64859,64860,64901};state={};tok=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
def update(s,clear=False):
 if clear:state.clear()
 ms=list(tok.finditer(s))
 for i,m in enumerate(ms):state[m[1].removesuffix('_w')]=s[m.end():ms[i+1].start() if i+1<len(ms) else len(s)].strip()
with gzip.open('/workspaces/kprog-raw/agenerr159/diagnostic/full-state.log.gz','rt',errors='replace') as f:
 for l in f:
  if l.startswith('from '):update(l.split(':',1)[1],True)
  m=pat.match(l)
  if m:
   n=int(m[1]);counts[n]+=1;instructions.setdefault(n,l.split(';')[0].strip())
   if n in targets and len(samples[n])<100:samples[n].append(dict(state))
   if 'call pc+' in l or 'call pc-' in l:calls[n]+=1
   if ';' in l:update(l.split(';',1)[1])
  elif re.match(r'^\d+: R',l):update(l.split(':',1)[1])
report={'capture':'/workspaces/kprog-raw/agenerr159/diagnostic/full-state.log.gz','top':[dict(location(n),visits=c,instruction=instructions[n]) for n,c in counts.most_common(12)],'helper':[], 'calls':[dict(location(n),visits=c,instruction=instructions[n]) for n,c in calls.most_common(12)]}
for n in targets:
 values=collections.defaultdict(set)
 for s in samples[n]:
  for k,v in s.items():values[k].add(re.sub(r'(id|refs)=\d+',r'\1=*',v))
 report['helper'].append(dict(location(n),visits=counts[n],varying={k:sorted(v)[:12] for k,v in values.items() if len(v)>1},sample=samples[n][:2]))
(R/'capture-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
for x in report['top'][:4]+report['calls'][:6]:print(x['B'],x['visits'],x.get('P',x['text'])[:180])
for x in report['helper']:
 if x['B']>=64859:print('helper',x['B'],x['visits'],'varying',','.join(x['varying']))
