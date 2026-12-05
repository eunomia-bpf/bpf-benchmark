from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,bisect,json,re,gzip,hashlib,collections
R=Path('/workspaces/kprog-raw/agenerr64');old=Path('/workspaces/kprog-raw/agenerr63');rec=next(iter(json.loads((old/'records.json').read_text()).values()));src=Path('/var/tmp/kprog-tmp/agenerr63/post-xKDiTz.c').read_text().splitlines()
with open(rec['B'],'rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode()
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;rows=[]
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size;rows.append(dict(B=off//8,file=st(file),text=st(line),line=col>>10,col=col&1023))
  sections[st(name)]=rows
 rows=sections['kprobe/trusted'];offsets=[v['B'] for v in rows]
 def mapped(n):
  r=dict(rows[bisect.bisect_right(offsets,n)-1]);r.update(B=n,section='kprobe/trusted');at=r['line'];r['source_line_matches']=r['text'].strip()==src[at-1].strip() if at else False
  prior=src[max(0,at-150):at];r['P']=next((v.strip() for v in reversed(prior) if re.search(r'/\* 0x[0-9a-f]+:',v)),None)
  r['native_label']=next((v.strip().split(':',1)[0] for v in reversed(prior) if re.match(r'arm64_l_[0-9a-f]+:',v)),None)
  return r
 targets=[29811,29814,29815,29816,29817]
 cap=[r['B'] for r in rows if r['line']==48887];targets+=cap
 out=[mapped(n) for n in dict.fromkeys(targets)]
 (R/'source-map.json').write_text(json.dumps(out,indent=2)+'\n')
log=gzip.open(rec['log'],'rt').read().splitlines();last=next(v for v in log if 'BPF program is too large. Processed' in v);n=int(last.split(':',1)[0]);stats=next(v for v in log if v.startswith('processed '));counts=collections.Counter(int(m[1]) for v in log if (m:=re.match(r'^(\d+): \(',v)))
summary=dict(task='agenerr64',request=rec['request'],app=rec['app'],source_commit=rec['source_commit'],verify_commit=rec['verify_commit'],B=rec['B'],B_sha256=rec['B_sha256'],verify_b_sha256=rec['verify_b_sha256'],verdict=rec['status'],log=rec['log'],log_sha256=hashlib.sha256(Path(rec['log']).read_bytes()).hexdigest(),processed=16777217,limit=16777216,first_refusal_B=n,first_refusal_instruction=last.split(' BPF program',1)[0],stack_bytes=288,checker_stats=stats,comparison=rec['comparison'],claim_state='reserved',index_key=rec['index']['key'],index_recorded=rec['index']['added'],original_load_task='agenerr63',new_generation=0,new_loads=0,diagnostic_loads=0,production_changes_landed=0,named_tracee_before='2/3',named_tracee_after='2/3',log_instruction_records=sum(counts.values()),log_distinct_instructions=len(counts),log_top_instruction_records=counts.most_common(5),capacity_B=cap,capacity_records_in_returned_log={str(n):counts[n] for n in cap})
(R/'instruction-evidence.json').write_text(json.dumps(summary,indent=2)+'\n')
for r in out:print('B',r['B'],'line',r['line'],'match',r['source_line_matches'],'P',r['P'],'label',r['native_label'])
print('verdict',rec['status'],'processed',summary['processed'],'first refusal B',n,'capacity B',cap)
