from pathlib import Path
from elftools.elf.elffile import ELFFile
import json,re,bisect,gzip,collections
R=Path('/workspaces/kprog-raw/xframe134')
m=json.loads((R/'native-btf-map.json').read_text())
source=Path('/var/tmp/kprog-tmp/xframe134/reconstructed.c').read_text().splitlines()
line_to_native={};p=None
for line,text in enumerate(source,1):
 match=re.search(r'/\* 0x([0-9a-f]+):',text)
 if match:p='0x'+match[1]
 line_to_native[line]=p
rows={}
with Path(m.get('object','/workspaces/kprog-raw/xframe131/next/gen/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j/trusted_x86.bpf.o')).open('rb') as f:
 d=ELFFile(f).get_dwarf_info()
 for cu in d.iter_CUs():
  for entry in d.line_program_for_CU(cu).get_entries():
   s=entry.state
   if s and not s.end_sequence:rows.setdefault(s.address//8,[]).append((s.line,s.column))
matched=0
for record in m['B_to_P']:
 if record['section']!='kprobe/trusted' or not record['file'].endswith('trusted_x86.bpf.c'):continue
 candidates=[(line,col) for line,col in rows.get(record['B'],[]) if 0<line<=len(source) and source[line-1]==record['text'] and ((line<<10)|col)>>10==record['line']]
 if len(set(line for line,col in candidates))!=1:continue
 line,col=candidates[-1];record.update(dwarf_line=line,dwarf_column=col,P=line_to_native[line],exact_dwarf_text_match=True);matched+=1
h=json.loads(Path('/workspaces/kprog-raw/xframe132/diagnostic/histogram.json').read_text())
records=sorted(m['B_to_P'],key=lambda r:r['B']);keys=[x['B'] for x in records];groups=collections.Counter()
for b,count in h['all_B_counts'].items():
 record=records[bisect.bisect_right(keys,int(b))-1];p=record.get('P')
 if p and 0x1577<=int(p,16)<=0x1585:group='native_epilogue_1577_1585'
 elif p and int(p,16) in (0x8d1,0x8d5,0x8d6):group='native_epilogue_8d1_8d6'
 elif Path(record['file']).name=='x86_sim_local_bpf.h' and 838<=record['line']<=910:group='outlined_retirement_helper'
 else:group='other'
 groups[group]+=count
with gzip.open(R/'native-dwarf-map.json.gz','wt') as f:json.dump(m,f)
summary=dict(request='post-0s9h2j',source_commit='59c0f1c9bb',dwarf_exact_records=matched,total_visits=h['total_counter_visits'],groups=dict(groups))
(R/'mapping-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary))
