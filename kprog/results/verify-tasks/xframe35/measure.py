from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,json,subprocess,csv
r=Path('/workspaces/kprog-raw/xframe35');records=[]
old={x['post']:x for x in csv.DictReader(Path('/workspaces/repository/kprog/results/verify-tasks/xframe34/programs.tsv').open(),delimiter='\t')}
for p in (r/'gen').glob('*/trusted_x86.bpf.o'):
 req='post-'+p.parent.name.rsplit('-post-',1)[1];offsets=[]
 with p.open('rb') as f:
  for sec in ELFFile(f).iter_sections():
   if not sec['sh_flags']&4:continue
   for index,(op,regs,off,imm) in enumerate(struct.iter_unpack('<BBhi',sec.data())):
    if op&7 in (1,2,3) and op&0xe0==0x60 and ((regs>>4) if op&7==1 else regs&15)==10 and off<0:offsets.append((off,index))
 baseline=648 if req=='post-MtIuQx' else 1016;frame=max((-off for off,i in offsets),default=0)
 comparison=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',old[req]['retained_B'],str(p)],capture_output=True,text=True,stdin=subprocess.DEVNULL)
 rec={'request':req,'source_commit':'e034cf78df','B':str(p),'baseline_frame_bytes':baseline,'frame_bytes':frame,'reduction_bytes':baseline-frame,'fits':frame<=512,'comparison':comparison.stdout.strip(),'comparison_exit':comparison.returncode,'deepest':sorted(offsets)[:3]};records.append(rec);print(req,'frame',baseline,'->',frame,'reduction',baseline-frame,'fits',frame<=512,'comparison',comparison.stdout.strip())
(r/'frames.json').write_text(json.dumps(records,indent=2))
