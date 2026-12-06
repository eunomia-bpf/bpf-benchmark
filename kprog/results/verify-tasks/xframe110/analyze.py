from pathlib import Path
from elftools.elf.elffile import ELFFile
import bisect,collections,gzip,hashlib,json,re,struct
R=Path('/workspaces/kprog-raw/xframe110')
OLD=Path('/workspaces/kprog-raw/xframe108/gen/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j/trusted_x86.bpf.o')
NEW=Path('/workspaces/kprog-raw/xframe109/gen/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j/trusted_x86.bpf.o')
LOG=Path('/workspaces/kprog-raw/xframe109/diagnostic/full-state.log.gz')
def mappings(obj):
 with obj.open('rb') as f:
  e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);ss=b[h[3]+h[6]:h[3]+h[6]+h[7]]
  def st(i):return ss[i:ss.index(b'\0',i)].decode(errors='replace')
  x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);a=h[3]+h[6];end=a+h[7];size=struct.unpack_from('<I',x,a)[0];a+=4;sections={}
  while a<end:
   n,num=struct.unpack_from('<II',x,a);a+=8;rows=[]
   for _ in range(num):
    off,fi,li,co=struct.unpack_from('<IIII',x,a);a+=size;rows.append(dict(index=off//8,text=st(li),line=co>>10))
   name=st(n);sections[name]=(rows,len(e.get_section_by_name(name).data())//8)
  main=next(k for k in sections if k!='.text');base=sections[main][1]
 def resolve(n):
  sec='.text' if n>=base else main;rows,slots=sections[sec];bias=base if sec=='.text' else 0;i=bisect.bisect_right([r['index'] for r in rows],n-bias)-1
  if i<0:return dict(B=n,section=sec,text='',line=0,start_B=n,stop_B=n+1)
  return dict(rows[i],B=n,section=sec,start_B=rows[i]['index']+bias,stop_B=(rows[i+1]['index'] if i+1<len(rows) else slots)+bias)
 return resolve
pat=re.compile(r'^(\d+): \(([0-9a-f]{2})\) (.*)');tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
counts=collections.Counter();instructions={};observed=collections.defaultdict(collections.Counter);parents=collections.defaultdict(collections.Counter);parent_count=0;last=-1
with gzip.open(LOG,'rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if m:
   last=int(m[1]);counts[last]+=1;instructions.setdefault(last,line.split(';')[0].strip())
   if last not in (153011,153029,153030,153033,153034,153037,153066):continue
   state=line.split(';',1)[1] if ';' in line else ''
   mm=list(tokens.finditer(state))
   for i,t in enumerate(mm):observed[str(last)+':'+t[1]][state[t.end():mm[i+1].start() if i+1<len(mm) else len(state)].strip()]+=1
  elif 153029<=last<=153320 and line.startswith('mark_precise: frame0: parent state'):
   parent_count+=1;mm=list(tokens.finditer(line))
   for i,t in enumerate(mm):
    if t[1] not in ('R6','R7','R8','R9','fp-256'):continue
    v=line[t.end():mm[i+1].start() if i+1<len(mm) else len(line)].strip();v=re.sub(r'id=\d+,?','',v)
    parents[t[1]][v]+=1
resolve=mappings(OLD);groups=collections.Counter();group_rows={}
for n,c in counts.items():
 row=resolve(n);key=(row['section'],row['start_B'],row['stop_B']);groups[key]+=c;group_rows[key]=row
report=dict(request='post-0s9h2j',diagnostic_source_commit='c8eca5a797eddfeb11cc3882697602001761c3f4',candidate_source_commit='1fedff088d37f96383e694c7ae533b759b6979f4',diagnostic_log=str(LOG),diagnostic_log_sha256=hashlib.sha256(LOG.read_bytes()).hexdigest(),captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),source_regions=[dict(group_rows[k],visits=c) for k,c in groups.most_common(12)],selected_states={k:dict(v) for k,v in observed.items()},partial_store_parent_records=parent_count,parent_values={k:dict(v.most_common(20)) for k,v in parents.items()},old_first_refusal=resolve(153011),candidate_first_refusal=mappings(NEW)(154350),sampling_scope='Trailing 1 GiB diagnostic capture of earlier bytecode; instruction visits, not complete checker execution counts.')
(R/'instruction-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:report[k] for k in ['captured_instruction_visits','distinct_instructions','partial_store_parent_records']}))
for row in report['source_regions'][:6]:print('region',row['start_B'],row['stop_B'],'visits',row['visits'],'line',row['line'])
print('parent distinct', {k:len(v) for k,v in parents.items()})
