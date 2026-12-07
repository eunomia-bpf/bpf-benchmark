from pathlib import Path
import json,tarfile,re,struct,bisect,hashlib
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/arange157');out=R/'diagnostic';out.mkdir(exist_ok=True)
with tarfile.open(R/'arange157-diagnostic-result.tar.gz') as t:
 for m in t:
  assert m.isfile() and Path(m.name).name==m.name
  (out/m.name).write_bytes(t.extractfile(m).read())
counts=json.loads((out/'counters.json').read_text());identity=json.loads((out/'identity.json').read_text())
completion=json.loads((R/'completion-evidence.json').read_text());assert completion['full_counter_coverage'],completion
assert counts['total']==16777217 and counts['sequence_gaps']==0
key=identity['request'];d=Path('/workspaces/kprog-raw/arange152/gen')/key;b=d/'trusted_arm64.bpf.o'
assert hashlib.sha256(b.read_bytes()).hexdigest()==identity['B_sha256']
line_map=json.loads((R/'generated-line-map.json').read_text())
with b.open('rb') as f:
 e=ELFFile(f);v=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',v);strings=v[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;rows=[]
  for _ in range(num):
   offset,file,line,col=struct.unpack_from('<IIII',x,p);p+=size
   rows.append({'B':offset//8,'file':st(file),'text':st(line),'line':col>>10})
  sections[st(name)]=rows
 main=next(s for s in sections if s!='.text');base=e.get_section_by_name(main).data_size//8
 output=[];native={};unmapped=0
 for ns,count in sorted(counts['counts'].items(),key=lambda x:-x[1]):
  n=int(ns);sec='.text' if n>=base else main;idx=n-base if n>=base else n;rows=sections[sec];j=bisect.bisect_right([r['B'] for r in rows],idx)-1;row=rows[j];ln=row['line'];matches=str(ln) in line_map and hashlib.sha256(row['text'].encode()).hexdigest()==line_map[str(ln)]['sha256']
  record={'B':n,'visits':count,'section':sec,'source':row,'source_line_matches':matches}
  if matches:
   record.update(native_instruction=line_map[str(ln)]['native_instruction'],native_label=line_map[str(ln)]['native_label']);k=record['native_instruction'];native[k]=native.get(k,0)+count
  else:unmapped+=count
  output.append(record)
 all_slots=sum(s.data_size//8 for s in e.iter_sections() if s['sh_flags'] & 4)
 assert all(0<=int(n)<all_slots for n in counts['counts'])
 (R/'complete-instruction-counts.json').write_text(json.dumps([counts['counts'].get(str(i),0) for i in range(all_slots)],separators=(',',':'))+'\n')
 report={'source_commit':identity['source_commit'],'request':key,'total_B_instructions':all_slots,'zero_visit_B_instructions':all_slots-len(counts['counts']),'B_sha256':identity['B_sha256'],'total_instruction_visits':counts['total'],'sequence_gaps':counts['sequence_gaps'],'distinct_instructions':len(counts['counts']),'unmapped_visits':unmapped,'top_instructions':output[:40],'native_groups':[{'instruction':k,'visits':v} for k,v in sorted(native.items(),key=lambda x:-x[1])[:40]]}
(R/'counter-summary.json').write_text(json.dumps(report,indent=2)+'\n')
(R/'instruction-counts.json').write_text(json.dumps(output,separators=(',',':'))+'\n')
print('complete visits',counts['total'],'distinct',len(output),'unmapped',unmapped)
for x in report['top_instructions'][:6]:print('B'+str(x['B']),x['visits'],x.get('native_instruction'))
(R/'analysis.done').write_text('complete\n')

import subprocess,os
p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',str(out/(key+'.log.gz'))],capture_output=True,text=True,stdin=subprocess.DEVNULL)
(R/'diagnostic-vlog.txt').write_text(p.stdout);print(p.stdout.strip())
pid=int((R/'diagnostic-server.pid').read_text());cmdline=Path(f'/proc/{pid}/cmdline')
if cmdline.exists() and str(R/'diagnostic-server.py').encode() in cmdline.read_bytes().split(b'\0'):os.kill(pid,15)
