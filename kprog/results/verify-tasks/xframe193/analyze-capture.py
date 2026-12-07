import bisect,collections,gzip,json,re,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xframe193');G=Path('/workspaces/kprog-raw/xframe191/gen/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j')
with (G/'trusted_x86.bpf.o').open('rb') as f:
 e=ELFFile(f);code=e.get_section_by_name('kprobe/trusted').data();b=e.get_section_by_name('.BTF').data();ext=e.get_section_by_name('.BTF.ext').data()
h=struct.unpack_from('<I',b,4)[0];so,sl=struct.unpack_from('<II',b,16);strings=b[h+so:h+so+sl]
def string(off):return strings[off:strings.index(b'\0',off)].decode(errors='replace')
h=struct.unpack_from('<I',ext,4)[0];lo,ll=struct.unpack_from('<II',ext,16);buf=ext[h+lo:h+lo+ll];size=struct.unpack_from('<I',buf)[0];pos=4;records=[]
while pos<len(buf):
 sec,count=struct.unpack_from('<II',buf,pos);pos+=8
 for _ in range(count):
  off,file,line,lc=struct.unpack_from('<IIII',buf,pos);pos+=size
  if string(sec)=='kprobe/trusted':records.append(dict(B=off//8,text=string(line),line=lc>>10))
records.sort(key=lambda r:r['B']);keys=[r['B'] for r in records]
def source(i):
 k=bisect.bisect_right(keys,i)-1
 return records[k] if k>=0 else None
pattern=re.compile(r'^from (\d+) to (\d+): (.*)')
fields=re.compile(r'(?<!\S)(R\d+(?:_[a-z]+)?|fp-\d+)=')
counts=collections.Counter();values=collections.defaultdict(lambda:collections.defaultdict(collections.Counter))
visits=collections.Counter();instructions={}
with gzip.open('/workspaces/kprog-raw/xframe192/diagnostic/full-state.log.gz','rt') as stream:
 for line in stream:
  m=pattern.match(line)
  if m:
   a,z=int(m[1]),int(m[2]);counts[(a,z)]+=1
   if z<a:
    state=m[3];matches=list(fields.finditer(state))
    for n,t in enumerate(matches):
     v=state[t.end():matches[n+1].start() if n+1<len(matches) else len(state)].strip()
     v=re.sub(r'\bid=\d+,?','',v)
     values[(a,z)][t[1]][v]+=1
  m=re.match(r'^(\d+): \([a-f0-9]{2}\)',line)
  if m:
   n=int(m[1]);visits[n]+=1;instructions.setdefault(n,line.split(';')[0].strip())
heads=[(a,z,n) for (a,z),n in counts.most_common() if z<a][:3]
report={'request':'post-0s9h2j','source_commit':'d3bceab95d','captured_visits':sum(visits.values()),'loop_heads':[]}
for a,z,n in heads:
 d={'B':z,'backedge_B':a,'backedge_visits':n,'instruction_visits':visits[z],'source':source(z),'backedge_source':source(a),'varying_fields':{k:{'distinct':len(v),'examples':v.most_common(3)} for k,v in values[(a,z)].items() if len(v)>1},'constant_fields':{k:next(iter(v)) for k,v in values[(a,z)].items() if len(v)==1}}
 report['loop_heads'].append(d)
 print('head',z,'edge',a,'visits',n,'source',source(z))
 print('varying',', '.join(k+':'+str(v['distinct']) for k,v in d['varying_fields'].items()))
 print('nearby source',json.dumps([r for r in records if z-15<=r['B']<=z+10]))
(R/'loop-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
