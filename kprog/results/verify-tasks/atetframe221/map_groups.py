from pathlib import Path
from elftools.elf.elffile import ELFFile
import bisect,collections,json,re
R=Path('/workspaces/kprog-raw/atetframe221');source=Path('/var/tmp/kprog-tmp/atetframe221/post-JJoagQ.c').read_text().splitlines()
obj=next(Path('/workspaces/kprog-raw/atetframe207/candidate209-gen').glob('*/trusted_arm64.bpf.o'))
import struct
locations=[];btf_rows=[]
with obj.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();ex=e.get_section_by_name('.BTF.ext').data()
 _,_,_,hdr,_,_,str_off,str_len=struct.unpack_from('<HBB5I',b)
 strings=b[hdr+str_off:hdr+str_off+str_len]
 def st(i):return strings[i:strings.index(b'\x00',i)].decode(errors='replace')
 _,_,_,eh,_,_,lo,ll,_,_=struct.unpack_from('<HBB7I',ex)
 pos=eh+lo;rs=struct.unpack_from('<I',ex,pos)[0];pos+=4;end=eh+lo+ll
 while pos<end:
  sec,num=struct.unpack_from('<II',ex,pos);pos+=8
  for _ in range(num):
   off,fn,src,lc=struct.unpack_from('<IIII',ex,pos);pos+=rs
   if st(sec)=='kprobe/trusted':
    line=lc>>10;locations.append((off,line,lc&1023));btf_rows.append({'B':off//8,'line':line,'source':st(src),'file':st(fn)})
(R/'btf-lines.json').write_text(json.dumps(btf_rows,indent=2)+'\n')
locations.sort();addresses=[a for a,b,c in locations]
labels=[];last='entry'
for l in source:
 if re.search(r'/\* 0x[0-9a-f]+:',l):last=l.strip()
 labels.append(last)
groups=collections.defaultdict(lambda:{'visits':0,'distinct_B':0,'first_B':9999999,'last_B':0,'max_visits_per_B':0})
rows=[]
for l in (R/'instruction-visits.tsv').read_text().splitlines()[1:]:
 n,v,inst=l.split('\t',2);n=int(n);v=int(v);i=bisect.bisect_right(addresses,n*8)-1
 line=locations[i][1];label=labels[line-1] if line and line<=len(source) else 'unknown'
 g=groups[(line,label)];g['visits']+=v;g['distinct_B']+=1;g['first_B']=min(g['first_B'],n);g['last_B']=max(g['last_B'],n);g['max_visits_per_B']=max(g['max_visits_per_B'],v)
 rows.append({'B':n,'visits':v,'line':line,'native':label,'instruction':inst})
report={'coverage':'retained final log window only','groups':[dict(line=line,native=label,source=source[line-1] if line else None,**v) for (line,label),v in sorted(groups.items(),key=lambda v:-v[1]['visits'])],'instruction_locations':rows}
(R/'source-groups.json').write_text(json.dumps(report,indent=2)+'\n')
for g in report['groups'][:15]:print(g['visits'],g['distinct_B'],str(g['first_B'])+'..'+str(g['last_B']),g['line'],g['native'])
