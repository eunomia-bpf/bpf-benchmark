import bisect,json,re,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xframe161')
records=json.loads((R/'btf.json').read_text());ix=[x['B'] for x in records]
with open('/workspaces/kprog-raw/xframe160/gen/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j/trusted_x86.bpf.o','rb') as f:
 e=ELFFile(f);ins=list(struct.iter_unpack('<BBhi',e.get_section_by_name('kprobe/trusted').data()))
loops=json.loads((R/'loop-head-evidence.json').read_text())['loops']
targets=[x['head_B'] for x in loops[:6]];pop=[]
for line in [5809,5811]:
 b=min(q['B'] for q in records if q['line']==line and 'EXEC_POP' in q['text']);start=b
 while ins[start-1][0]==0x7a and ins[start-1][1]&15==10 and ins[start-1][3]==0:start-=1
 pop.append(dict(source_line=line,retirement_start_B=start,POP_entry_B=b,retired_slots=[ins[x][2] for x in range(start,b)]))
 targets.extend([start,b])
targets=list(dict.fromkeys(targets))
(R/'state-targets.json').write_text(json.dumps(targets)+'\n')
source=Path('/var/tmp/kprog-tmp/xframe160/generation/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j/generated/trusted_x86.bpf.c').read_text().splitlines()
mapped=[]
for b in targets+[329015]:
 k=bisect.bisect_right(ix,b)-1;q=records[k]
 exact=q
 while k>=0 and not q['line']:k-=1;q=records[k]
 native=[]
 for i in range(q['line']-1,max(-1,q['line']-31),-1):
  if '/* 0x' in source[i] or source[i].strip().startswith('L_'):
   native.append(dict(line=i+1,text=source[i].strip()))
   if len(native)==2:break
 mapped.append(dict(B=b,BTF=exact,preceding_nonzero=q,native_context=native))
(R/'target-mappings.json').write_text(json.dumps(dict(pop_entries=pop,targets=mapped),indent=2)+'\n')
print('incoming targets',targets)
