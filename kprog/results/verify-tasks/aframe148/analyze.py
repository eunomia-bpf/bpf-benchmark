from pathlib import Path
import json,struct,sys
from elftools.elf.elffile import ELFFile
sys.path.insert(0,'/workspaces/kprog-raw/aframe147')
from btf_rows import rows
R=Path('/workspaces/kprog-raw/aframe148');key='arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY';report={}
for name,folder in [('before','aframe145'),('after','aframe148')]:
 p=Path('/workspaces/kprog-raw')/folder/'gen'/key/'trusted_arm64.bpf.o'
 rr=rows(p)
 with p.open('rb') as f:code=ELFFile(f).get_section_by_name('kprobe/trusted').data()
 anchors=[]
 for n,r in enumerate(rr):
  if 'ARM64_SIM_L_STACK_WRITE(__a64_sp + 0x68' not in r['text']:continue
  end=rr[n+1]['B'] if n+1<len(rr) else len(code)//8
  stores=[]
  for k in range(r['B'],end):
   op,reg,off,imm=struct.unpack_from('<BBhi',code,k*8)
   if op&7 in (2,3) and op&0xe0==0x60 and reg&15==10:stores.append({'B':k,'offset':off,'opcode':hex(op)})
  anchors.append({'B':r['B'],'end':end,'line':r['line'],'source':r['text'],'frame_stores':stores})
 report[name]={'instructions':len(code)//8,'anchors':anchors,'anchor_instruction_total':sum(x['end']-x['B'] for x in anchors),'anchor_frame_stores':sum(len(x['frame_stores']) for x in anchors)}
(R/'instruction-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:{a:v for a,v in j.items() if a!='anchors'} for k,j in report.items()}))
