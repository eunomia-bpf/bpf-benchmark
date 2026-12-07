from pathlib import Path
import gzip,re,json,collections,bisect,struct
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe309');prev=Path('/workspaces/kprog-raw/atetframe307')
rows=json.loads((prev/'inherited-source-map.json').read_text());keys=[r['B'] for r in rows]
def loc(n):return rows[max(0,bisect.bisect_right(keys,n)-1)]
B=next((prev/'gen').iterdir())/'trusted_arm64.bpf.o'
with B.open('rb') as f:data=ELFFile(f).get_section_by_name('kprobe/trusted').data()
targets={'0x1760','0x1a54','0x1aa4'}
branches={}
for i in range(0,len(data),8):
 op,reg,off,imm=struct.unpack_from('<BBhi',data,i);n=i//8;row=loc(n)
 if row['P'] in targets and (op&7) in (5,6) and (op&0xf0) not in (0,0x80,0x90):
  branches[n]={'P':row['P'],'opcode':hex(op),'destination':n+off+1,'source_line_matches':row['source_line_matches']}
counts=collections.Counter();safe=collections.Counter();forms=collections.defaultdict(lambda:collections.defaultdict(collections.Counter))
tok=re.compile(r'\b(R\d+(?:_w)?|fp-\d+)=');pat=re.compile(r'^from (\d+) to (\d+): (.*)')
log=next(Path('/workspaces/kprog-raw/atetframe304/results/atetframe304-001').glob('*.log.gz'))
with gzip.open(log,'rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m or int(m[1]) not in branches:continue
  n,s=int(m[1]),m[3];counts[n]+=1
  if s=='safe':safe[n]+=1;continue
  ts=list(tok.finditer(s))
  for i,t in enumerate(ts):
   v=s[t.end():ts[i+1].start() if i+1<len(ts) else len(s)].strip();v=re.sub(r'\bid=\d+,?','',v)
   forms[n][t[1]][v]+=1
out=[]
for n,b in branches.items():
 out.append(dict(B=n,**b,logged_resumes=counts[n],safe=safe[n],frame_value_counts={k:len(v) for k,v in forms[n].items() if k.startswith('fp-')},differing_values={k:dict(v.most_common(4)) for k,v in forms[n].items() if len(v)>1 and k in {'fp-280','fp-344'}}))
evidence={'source_commit':'51466d1844db96c051996795173f861e30bac81d','candidate_commit':'72d95f1365','B_digest':'192c67e8499a6e1714f26588665246b3aa3cea65aabf24f8cdbf225c8ba93774','log':str(log),'scope':'Existing first-load log only. Scalar ids normalized. Counts describe logged branch resumptions, not peak pending depth.','branches':out}
(R/'branch-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
for r in out:print('B',r['B'],'P',r['P'],'resumes',r['logged_resumes'],'safe',r['safe'],'fp-280',r['frame_value_counts'].get('fp-280',0),'fp-344',r['frame_value_counts'].get('fp-344',0))
