"""Read diagnostic POP tags and stack-load annotations without changing B."""
import bisect,collections,gzip,json,re,struct,sys
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xframe158')
old=len(sys.argv)>1 and sys.argv[1]=='prior'
D=(Path('/workspaces/kprog-raw/xframe157') if old else R)/'diagnostic'
P=Path('/workspaces/kprog-raw/xframe157/gen/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j/trusted_x86.bpf.o')
if old:P=Path(str(P).replace('/xframe157/gen/','/xframe156/gen/'))
records=json.loads(((Path('/workspaces/kprog-raw/xframe157') if old else R)/'btf.json').read_text())
with P.open('rb') as f:
 e=ELFFile(f);code=e.get_section_by_name('kprobe/trusted').data()+e.get_section_by_name('.text').data()
site_by_b={};sites={};instructions={}
for n,rec in enumerate(records):
 if 'EXEC_POP' not in rec['text']:continue
 key=(rec['file'],rec['line'],rec['text'])
 site=sites.setdefault(key,dict(file=key[0],line=key[1],text=key[2],B=[],tags=collections.Counter(),loads=collections.Counter(),arrivals=collections.Counter(),examples={}))
 end=records[n+1]['B'] if n+1<len(records) else len(code)//8
 for b in range(rec['B'],end):
  site_by_b[b]=key;site['B'].append(b);instructions[b]=struct.unpack_from('<BBhi',code,b*8)
def register(tail,reg):
 m=re.search(r'\bR'+str(reg)+r'(?:_[a-z]+)?=',tail)
 if not m:return None
 start=m.end();end=start;depth=0
 while end<len(tail):
  c=tail[end]
  if c=='(':depth+=1
  elif c==')':depth-=1
  elif c.isspace() and depth==0:break
  end+=1
 return tail[start:end]
def shape(value):
 return re.sub(r'\b(?:id|ref_obj_id)=\d+,?','',value)
selector={}
for b,key in site_by_b.items():
 op,regs,off,imm=instructions[b]
 if op in (0x54,0x57) and imm==15:selector.setdefault(key,b)
previous=None;previous_site=None;tag=None;pairs=collections.Counter();lines=0
source=D/'full-state.log.gz'
with gzip.open(source,'rt',errors='replace') as stream:
 for line in stream:
  m=re.match(r'^(\d+): \(',line)
  if not m:continue
  b=int(m[1]);key=site_by_b.get(b)
  if key is None:previous=b;previous_site=None;tag=None;continue
  site=sites[key];op,regs,off,imm=instructions[b];dst=regs&15;src=regs>>4
  if key!=previous_site or previous is None or b!=previous+1:
   site['arrivals'][(previous,b)]+=1
   if key!=previous_site:tag=None
  if ';' in line:
   tail=line.split(';',1)[1];value=register(tail,dst)
   if value is not None:
    if op in (0x54,0x57) and imm==15:
     site['tags'][(b,value)]+=1
     if b==selector[key]:tag=value
    if op in (0x61,0x69,0x71,0x79) and src==10:
     normalized=shape(value);site['loads'][(b,off,tag,normalized)]+=1
     site['examples'].setdefault((b,off,tag,normalized),line.strip())
     if tag is not None:pairs[(key,off,normalized,tag)]+=1
  previous=b;previous_site=key;lines+=1
report=[]
for key,s in sites.items():
 if not s['tags'] and not s['loads']:continue
 report.append(dict(file=s['file'],line=s['line'],text=s['text'],first_B=min(s['B']),last_B=max(s['B']),
  tags=[dict(B=b,tag=t,role=('first saved-tag mask' if b==selector.get(key) else 'subsequent tag mask'),observations=n) for (b,t),n in s['tags'].most_common()],
  stack_loads=[dict(B=b,offset=off,last_observed_tag=t,value_shape=v,observations=n,example=s['examples'][(b,off,t,v)]) for (b,off,t,v),n in s['loads'].most_common()],
  arrivals=[dict(previous_B=p,B=b,observations=n) for (p,b),n in s['arrivals'].most_common()]))
byvalue=collections.defaultdict(set)
for (key,off,v,t),n in pairs.items():byvalue[(key,off,v)].add(t)
conflicts=[dict(file=key[0],line=key[1],text=key[2],offset=off,value_shape=v,tags=sorted(ts)) for (key,off,v),ts in byvalue.items() if len(ts)>1]
result=dict(request='post-0s9h2j',generating_commit=('58d780902183' if old else '62a26f3d4a874e4c2c62f944a4cfbae83f0dff6d'),source=str(source),scope='Observed instruction annotations in the retained diagnostic buffer, grouped by direct BTF source location. The first tag mask per source group is kept separate from subsequent masks, which include normalized destination tags. Shapes do not establish equality of native runtime values; identity numbers are removed only in value_shape, and original annotations stay in example.',observed_POP_instructions=lines,static_POP_source_groups=len(sites),observed_POP_source_groups=len(report),sites=report,same_shape_multiple_observed_tags=conflicts)
(R/('prior-pop-state-evidence.json' if old else 'pop-state-evidence.json')).write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ('observed_POP_instructions','static_POP_source_groups','observed_POP_source_groups')}))
print('same-shape multiple-tag cases',len(conflicts))
for s in sorted(report,key=lambda s:-sum(x['observations'] for x in s['tags']))[:6]:print('line',s['line'],'B',s['first_B'],'tags',s['tags'][:3])
