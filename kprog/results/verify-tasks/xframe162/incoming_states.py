"""Reconstruct observed POP-entry annotations from retained checker output."""
import collections,gzip,json,re,struct
from elftools.elf.elffile import ELFFile
from pathlib import Path
R=Path('/workspaces/kprog-raw/xframe162')
SOURCE=Path('/workspaces/kprog-raw/xframe161/diagnostic/full-state.log.gz')
TARGETS=(329160,329161)
with open('/workspaces/kprog-raw/xframe160/gen/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j/trusted_x86.bpf.o','rb') as stream:
 elf=ELFFile(stream);instructions=list(struct.iter_unpack('<BBhi',elf.get_section_by_name('kprobe/trusted').data()+elf.get_section_by_name('.text').data()))
excluded=collections.Counter()

assignment=re.compile(r'(?<!\S)(R\d+(?:_[a-z]+)?|fp-\d+)=')
def parse(s):
 matches=list(assignment.finditer(s));out={}
 for i,m in enumerate(matches):
  key=re.sub(r'_[a-z]+$','',m[1]);v=s[m.end():matches[i+1].start() if i+1<len(matches) else len(s)].strip()
  v=re.split(r'\s+refs=',v,maxsplit=1)[0]
  out[key]=v
 return out
def shape(v):return re.sub(r'\b(?:id|ref_obj_id|ref_id)=\d+,?','',v)
state={};valid=False;edge=None;previous=None
counts={t:collections.Counter() for t in TARGETS};examples={t:{} for t in TARGETS}
arrivals={t:collections.Counter() for t in TARGETS};summaries={t:collections.defaultdict(collections.Counter) for t in TARGETS}
snapshots=0
with gzip.open(SOURCE,'rt',errors='replace') as stream:
 for lineno,line in enumerate(stream,1):
  m=re.match(r'^from (\d+) to (\d+): (.*)',line)
  if m:
   state=parse(m[3]);valid=True;edge=(int(m[1]),int(m[2]));previous=None;snapshots+=1
   continue
  m=re.match(r'^(\d+): \(',line)
  if not m:continue
  b=int(m[1])
  if b in TARGETS and not valid:excluded[b]+=1
  if b in TARGETS and valid:
   key=tuple(sorted(state.items()));counts[b][key]+=1
   arrivals[b][(edge,previous)]+=1
   examples[b].setdefault(key,dict(log_line=lineno,branch_edge=edge,previous_B=previous,state=dict(state)))
   for k,v in state.items():summaries[b][k][v]+=1
  if ';' in line and valid:state.update(parse(line.split(';',1)[1]))
  op,regs,off,imm=instructions[b]
  if op==0x85 or op&7 in (2,3) and regs&15!=10:valid=False
  previous=b
result=dict(request='post-0s9h2j',generating_commit='30582e4bc42bdf565c7f7102ebd3d0ad265189cc',source=str(SOURCE),snapshots=snapshots,scope='State reconstructed after full from/to snapshots and subsequent instruction annotations, restricted to paths with no intervening call or non-fp store. Paths with those operations are excluded because their implicit effects cannot be reconstructed from instruction annotations alone. Values describe abstract states; identical intervals do not establish runtime equality. Identity removal is used for comparison only.',targets=[])
for b in TARGETS:
 variables=[]
 for k,vc in sorted(summaries[b].items()):
  sc=collections.Counter()
  for v,n in vc.items():sc[shape(v)]+=n
  variables.append(dict(location=k,exact_variants=len(vc),shape_variants=len(sc),shapes=[dict(value=v,observations=n) for v,n in sc.most_common()],examples=[dict(value=v,observations=n) for v,n in vc.most_common(4)]))
 alpha_counts=collections.Counter();shape_counts=collections.Counter();relations=collections.Counter()
 for key,n in counts[b].items():
  ids={};groups=collections.defaultdict(list);normalized=[]
  for location,value in key:
   for ident in re.findall(r'\b(?:id|ref_obj_id|ref_id)=(\d+)',value):groups[ident].append(location)
   def alpha(m):
    ident=m[2];ids.setdefault(ident,len(ids));return m[1]+'='+str(ids[ident])
   normalized.append((location,re.sub(r'\b(id|ref_obj_id|ref_id)=(\d+)',alpha,value)))
  alpha_counts[tuple(normalized)]+=n
  shape_counts[tuple((k,shape(v)) for k,v in key)]+=n
  relations[tuple(sorted(tuple(sorted(locs)) for locs in groups.values() if len(locs)>1))]+=n
 target=dict(excluded_observations=excluded[b],distinct_alpha_states=len(alpha_counts),distinct_shape_states=len(shape_counts),identity_relations=[dict(shared_locations=list(k),observations=n) for k,n in relations.most_common()],B=b,observations=sum(counts[b].values()),distinct_exact_states=len(counts[b]),variables=variables,arrivals=[dict(branch_edge=e,previous_B=p,observations=n) for (e,p),n in arrivals[b].most_common()],examples=[dict(observations=n,**examples[b][k]) for k,n in counts[b].most_common(8)])
 result['targets'].append(target)
 print('B',b,'observations',target['observations'],'exact states',len(counts[b]),'shape-varying',[(v['location'],v['shape_variants']) for v in variables if v['shape_variants']>1])
(R/'incoming-state-evidence.json').write_text(json.dumps(result,indent=2)+'\n')

projections=[]
for b in TARGETS:
 observed=['R5','fp-264','fp-280','fp-296', 'R4' if b==329160 else 'fp-416']
 opaque=['fp-392','fp-416','fp-472']
 def distinct(locs):
  return len({tuple((k,shape(v)) for k,v in state if k in locs) for state in counts[b]})
 projections.append(dict(B=b,direct_later_reads=observed,direct_read_shape_states=distinct(observed),direct_plus_opaque_shape_states=distinct(set(observed+opaque)),all_shape_states=len({tuple((k,shape(v)) for k,v in state) for state in counts[b]}),branch_register_values=sorted({dict(state).get('R9','unavailable') for state in counts[b]})))
(R/'live-projections.json').write_text(json.dumps(projections,indent=2)+'\n')
print('live projections',[(x['B'],x['direct_read_shape_states'],x['direct_plus_opaque_shape_states'],x['all_shape_states']) for x in projections])
