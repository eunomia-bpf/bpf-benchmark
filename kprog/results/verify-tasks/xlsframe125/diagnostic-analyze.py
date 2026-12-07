from pathlib import Path
from elftools.elf.elffile import ELFFile
import bisect,collections,json,re,struct,hashlib,gzip
R=Path('/workspaces/kprog-raw/xlsframe125/diagnostic')
B=Path('/workspaces/kprog-raw/xlsframe122/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v/trusted_x86.bpf.o')
src=Path('/var/tmp/kprog-tmp/xlsframe125/candidate.c').read_text().splitlines()
source_native=[];native=None
for line in src:
 m=re.match(r'x86_l_([0-9a-f]+):',line)
 if m:native='0x'+m[1]
 source_native.append(native)
with B.open('rb') as f:
 e=ELFFile(f);data=e.get_section_by_name('kprobe/trusted').data();main_size=len(data)//8
 b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(n):return strings[n:strings.index(b'\0',n)].decode(errors='replace')
 b=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',b);pos=h[3]+h[6];end=pos+h[7];size=struct.unpack_from('<I',b,pos)[0];pos+=4;rows=[]
 while pos<end:
  sec,n=struct.unpack_from('<II',b,pos);pos+=8
  for _ in range(n):
   off,fi,li,lc=struct.unpack_from('<IIII',b,pos);pos+=size
   if st(sec)!='kprobe/trusted':continue
   line=lc>>10;text=st(li);file=st(fi);p=None
   if file.endswith('.c'):
    matches=[k for k in range(max(0,line-5),min(len(src),line+4)) if src[k].strip()==text.strip()]
    if len(matches)==1:p=source_native[matches[0]]
    elif 0<line<=len(src):p=source_native[line-1]
   rows.append(dict(B=off//8,P=p,file=file,line=line,text=text))
 starts=[r['B'] for r in rows]
 def mapping(n):
  if n>=main_size:return dict(B=n,P=None,file='.text')
  k=bisect.bisect_right(starts,n)-1
  return dict(rows[k],B=n) if k>=0 else dict(B=n,P=None)
 counts=collections.Counter();example={};pat=re.compile(r'^(\d+): \([a-f0-9]{2}\) ')
 with (R/'full-state.log').open(errors='replace') as f:
  for l in f:
   m=pat.match(l)
   if m:
    n=int(m[1]);counts[n]+=1;example.setdefault(n,l.strip().split(';')[0].strip())
 regions=collections.Counter();members=collections.defaultdict(list)
 for n,c in counts.items():
  row=mapping(n);key=row.get('P') or row.get('file');regions[key]+=c;members[key].append(n)
 native_loops=json.loads((R.parent/'native-loops.json').read_text())
 for loop in native_loops:
  loop['captured_visits']=sum(c for key,c in regions.items() if key and key.startswith('0x') and loop['head']<=int(key,16)<=loop['backedge'])
 native_loops.sort(key=lambda x:-x['captured_visits'])
 top=[]
 for key,c in regions.most_common(3):
  ns=members[key];top.append(dict(region=key,visits=c,first_B=min(ns),last_B=max(ns),hottest=[dict(mapping(n),visits=counts[n],instruction=example[n]) for n in sorted(ns,key=lambda n:-counts[n])[:3]]))
 back=collections.Counter()
 for n,c in counts.items():
  if n>=main_size:continue
  op,regs,off,imm=struct.unpack_from('<BBhi',data,n*8)
  if (op&7) in [5,6] and (op&0xf0) not in [0x80,0x90] and off<0:
   target=n+1+off
   if target<=n:back[target]+=c
 heads=[dict(mapping(n),backedge_visits=c,head_visits=counts[n],instruction=example.get(n,'')) for n,c in back.most_common(10)]
 # Include the leading head plus the hottest state-bearing instruction in its native region.
 chosen=[h['B'] for h in heads[:3]]+[n for n,c in counts.most_common(12)]
 forms={n:collections.defaultdict(collections.Counter) for n in chosen};samples={n:[] for n in chosen}
 tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
 with (R/'full-state.log').open(errors='replace') as f:
  for l in f:
   m=pat.match(l)
   if not m or int(m[1]) not in forms:continue
   n=int(m[1]);state=l.split(';',1)[1].strip() if ';' in l else '';ms=list(tokens.finditer(state))
   if state and len(samples[n])<5:samples[n].append(state)
   for j,m in enumerate(ms):forms[n][m[1]][state[m.end():ms[j+1].start() if j+1<len(ms) else len(state)].strip()]+=1
 detail=[]
 for n,values in forms.items():
  ordered=sorted(values,key=lambda k:-len(values[k]));detail.append(dict(mapping(n),visits=counts[n],instruction=example.get(n,''),forms=[dict(value=k,count=len(values[k]),most_common=values[k].most_common(6)) for k in ordered],samples=samples[n]))
 report=dict(request='post-LSEu4v',source_commit='939827e048755e57a8f76f1e5d02c48a43173931',B_sha256=hashlib.sha256(B.read_bytes()).hexdigest(),diagnostic_only=True,indexed_verdict_unchanged=True,captured_visits=sum(counts.values()),distinct_instructions=len(counts),largest_regions=top,native_loop_regions=native_loops[:10],loop_heads=heads,state_forms=detail)
 (R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
 print('captured',report['captured_visits'],'distinct',len(counts))
 for r in top:print('region',r['region'],'visits',r['visits'],'B',r['first_B'],r['last_B'])
 for h in heads[:3]:print('loop head',h['B'],h.get('P'),'backedge visits',h['backedge_visits'])
 for d in detail[:3]:print('forms at',d['B'],[(v['value'],v['count']) for v in d['forms'][:4]])
