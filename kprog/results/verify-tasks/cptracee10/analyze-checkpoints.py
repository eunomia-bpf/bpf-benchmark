from pathlib import Path
import gzip,re,json,struct,collections
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/cptracee10'); old=Path('/workspaces/kprog-raw/cptracee8')
obj=old/'gen-x86/x86_kvm_corpus_20261201_143829_608812-post-3EJcuD/trusted_x86.bpf.o'
with obj.open('rb') as f:
 e=ELFFile(f); b=e.get_section_by_name('.BTF').data(); h=struct.unpack_from('<HBBIIIII',b); strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]; ext=e.get_section_by_name('.BTF.ext').data(); eh=struct.unpack_from('<HBBIIIIIII',ext); line=ext[eh[3]+eh[6]:eh[3]+eh[6]+eh[7]]; rec=struct.unpack_from('<I',line)[0]; pos=4; entries=[]
 def st(off):return strings[off:strings.index(b'\0',off)].decode(errors='replace')
 while pos<len(line):
  sec,n=struct.unpack_from('<II',line,pos);pos+=8
  for _ in range(n):
   insn,file,text,lc=struct.unpack_from('<IIII',line,pos);pos+=rec
   if st(sec)=='raw_tracepoint/trusted':entries.append(dict(B=insn//8,line=lc>>10,text=st(text),file=st(file)))
 targets=[139268,139307,139533,139740,139850,140422,140698]
 source={str(t):max((x for x in entries if x['B']<=t),key=lambda x:x['B']) for t in targets}
 states=collections.defaultdict(lambda:collections.defaultdict(collections.Counter)); joins=collections.Counter(); where=None
 index=re.compile(r'mark_precise: frame0: last_idx (\d+) first_idx (\d+)')
 fields=re.compile(r'(R\d+|fp-\d+)=(.*?)(?= (?:R\d+|fp-\d+)=|$)')
 with gzip.open(old/'diagnostic-cptracee9/full-state.log.gz','rt',errors='replace') as f:
  for line in f:
   if line.startswith('mark_precise: frame0: last_idx '):
    m=index.match(line);where=int(m[2]) if m else None
   elif 'mark_precise: frame0: parent state ' in line and where in targets:
    joins[where]+=1
    for k,v in fields.findall(line.strip()):states[where][k][v]+=1
 summary=[]
 for t in targets:
  fields_out={k:dict(v) for k,v in states[t].items() if len(v)>1}
  summary.append(dict(B=t,parent_states=joins[t],varying=fields_out,source=source[str(t)]))
 report=dict(request='post-3EJcuD',source_commit='c3570c071e9b665a471324fb9d0866654c207acf',diagnostic_only=True,joins=summary)
 (R/'checkpoint-states.json').write_text(json.dumps(report,indent=2)+'\n')
 for item in summary:
  print('B',item['B'],'checkpoint records',item['parent_states'],'varying',[(k,len(v)) for k,v in item['varying'].items() if k in ['R6','R8','R9','fp-24','fp-32','fp-288']])
