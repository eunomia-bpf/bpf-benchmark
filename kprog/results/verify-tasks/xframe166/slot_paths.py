"""Classify retained branch snapshots without reconstructing omitted effects."""
import collections,gzip,json,re,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xframe166')
O=Path('/workspaces/kprog-raw/xframe165/diagnostic/full-state.log.gz')
B=Path('/workspaces/kprog-raw/xframe163/rdi/gen/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j/trusted_x86.bpf.o')
counts=collections.Counter();values=collections.defaultdict(collections.Counter)
with gzip.open(O,'rt') as stream:
 for line in stream:
  m=re.match(r'^from (\d+) to (33159[0-3]): (.*)',line)
  if not m:continue
  edge=(int(m[1]),int(m[2]));counts[edge]+=1
  state=m[3]
  fields={}
  for key in ['R8','fp-360']:
   v=re.search(r'(?:^|\s)'+key+r'=(.*?)(?=\s(?:R\d+(?:_[a-z]+)?|fp-\d+)=|$)',state)
   fields[key]=v[1] if v else None
  values[edge][tuple(fields.items())]+=1
with B.open('rb') as stream:
 code=list(struct.iter_unpack('<BBhi',ELFFile(stream).get_section_by_name('kprobe/trusted').data()))
result=dict(request='post-0s9h2j',generating_commit='ff1588f7e2',scope='Full branch snapshots only; abstract annotations do not prove equal runtime values.',edges=[dict(source=a,target=b,observations=n,forms=[dict(values=dict(v),observations=c) for v,c in values[(a,b)].most_common()]) for (a,b),n in counts.most_common()],selected_instructions=[dict(B=b,opcode=hex(code[b][0]),dst=code[b][1]&15,src=code[b][1]>>4,offset=code[b][2],immediate=code[b][3]) for b in [331465,331466,331472,331523,331590,331591,331592,331593]])
(R/'slot-path-evidence.json').write_text(json.dumps(result,indent=2)+'\n')
for edge,n in counts.most_common(12):print('edge',edge,'observations',n,'direct forms',len(values[edge]))
