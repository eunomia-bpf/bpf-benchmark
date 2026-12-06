import bisect,collections,gzip,json,re,struct,subprocess
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/copyhelper137');D=Path('/workspaces/kprog-raw/copyhelper136/diagnostic')
identity=json.loads((D/'identity.json').read_text())
with open(identity['object'],'rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);ss=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def string(n):return ss[n:ss.index(b'\0',n)].decode(errors='replace')
 ext=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',ext);p=h[3]+h[6];end=p+h[7];sz=struct.unpack_from('<I',ext,p)[0];p+=4;rows=[]
 while p<end:
  sec,n=struct.unpack_from('<II',ext,p);p+=8
  for _ in range(n):
   off,file,text,line=struct.unpack_from('<IIII',ext,p);p+=sz
   if string(sec)=='kprobe/trusted':rows.append(dict(B=off//8,line=line>>10,text=string(text)))
positions=[x['B'] for x in rows]
def mapping(b):return rows[max(0,bisect.bisect_right(positions,b)-1)]
counts=collections.Counter();sources=collections.Counter();texts={};samples=collections.defaultdict(list);first={};last={};insns={};exit_values=collections.Counter();cursor_states=collections.Counter()
pat=re.compile(r'^(\d+): \([a-f0-9]{2}\) (.*)')
with gzip.open(D/'full-state.log.gz','rt',errors='replace') as f:
 for l in f:
  m=pat.match(l)
  if not m:continue
  b=int(m[1]);counts[b]+=1;r=mapping(b);
  if b==97272:exit_values[m[2].split(';',1)[-1].split('refs=')[0].strip()]+=1
  if b==99756:
   state=m[2].split(';',1)[-1].strip();state=re.sub(r'id=\d+,','',state);cursor_states[state]+=1
  sources[r['line']]+=1;texts[r['line']]=r['text'];insns.setdefault(b,m[2].split(';')[0].strip());first.setdefault(b,l.strip()[:1000]);last[b]=l.strip()[:1000]
  if b in [97272,97273,99756,104982,110401,125981] and len(samples[b])<5:samples[b].append(l.strip()[:1000])
top_sources=[dict(line=n,records=k,text=texts[n]) for n,k in sources.most_common(20)]
groups=[]
for b in sorted(counts):
 if not groups or b-groups[-1]['end']>32:groups.append(dict(start=b,end=b,records=0,distinct=0))
 g=groups[-1];g['end']=b;g['records']+=counts[b];g['distinct']+=1
for g in groups:
 g['first_source']=mapping(g['start']);g['last_source']=mapping(g['end'])
result=dict(identity=identity,capture_exit=(D/'exit').read_text().strip(),analyze_exit=(D/'analyze.exit').read_text().strip(),captured_records=sum(counts.values()),distinct_instructions=len(counts),top_sources=top_sources,groups=sorted(groups,key=lambda g:-g['records']),top_instructions=[dict(B=b,visits=n,instruction=insns[b],mapping=mapping(b),first=first[b],last=last[b]) for b,n in counts.most_common(40)],samples=samples,iterator_exit_values=dict(exit_values),cursor_state_variants=len(cursor_states),cursor_state_examples=cursor_states.most_common(5),scope='Counts describe only records retained by the rotating capture.')
(R/'instruction-evidence.json').write_text(json.dumps(result,indent=2)+'\n')
print('records',result['captured_records'],'distinct',result['distinct_instructions'],'groups',len(groups))
for x in top_sources[:8]:print('line',x['line'],'records',x['records'],x['text'][:125])
for x in result['groups'][:6]:print('group',x['start'],x['end'],'records',x['records'],'distinct',x['distinct'])
