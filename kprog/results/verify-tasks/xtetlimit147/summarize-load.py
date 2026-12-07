import gzip,json,re,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
r=Path('/workspaces/kprog-raw/xtetlimit147');key='x86_kvm_corpus_20261201_164031_677736-post-13aOPX';p=r/'candidate-load-post-13aOPX'/(key+'.log.gz')
counts={};selected=[];window=[];processed=[];total=0
with gzip.open(p,'rt',errors='replace') as f:
 for line in f:
  total+=len(line);window=(window+[line.strip()])[-8:]
  m=re.match(r'^(\d+): \(',line)
  if m:counts[int(m[1])]=counts.get(int(m[1]),0)+1
  if line.startswith('12296: ('):selected.append(window.copy())
  if 'processed ' in line:processed.append(line.strip())
b=r/'candidate-gen'/key/'trusted_x86.bpf.o'
with b.open('rb') as f:
 s=ELFFile(f).get_section_by_name('kprobe/trusted');op,ds,offset,imm=struct.unpack_from('<BBhi',s.data(),12296*8)
result=dict(candidate_commit='8f4c0461a7fb1e283b35b98ec55eefbcdee94ab0',first_refusal_B=12296,native_P='0xce4',instruction=dict(opcode=op,dst=ds&15,src=ds>>4,offset=offset,immediate=imm),selected_instruction_context=selected,processed_summary=processed,ordinary_log_bytes=total,instruction_record_count=sum(counts.values()),distinct_instruction_records=len(counts),old_processed=8034479,new_processed=8034479,old_instruction_slots=54627,new_instruction_slots=54633,old_stack=488,new_stack=488,scope='one ordinary load; cross-request retained verdict for post-1O5BCt')
(r/'instruction-evidence.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ['first_refusal_B','new_processed','new_stack','instruction_record_count']}))
