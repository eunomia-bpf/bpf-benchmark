import json,struct,subprocess,sys
from pathlib import Path
from elftools.elf.elffile import ELFFile
raw=Path('/workspaces/kprog-raw/copyhelper57'); old=json.loads(Path('/workspaces/repository/kprog/results/verify-tasks/copyhelper/round56/summary.json').read_text()); records=[]
for row in old:
 if row['request'].startswith('arm64'):continue
 obj=raw/'gen-x86'/row['request']/'trusted_x86.bpf.o'
 if not obj.exists():continue
 comparison=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',row['B'],str(obj)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 funcs=[]
 with obj.open('rb') as fp:
  elf=ELFFile(fp)
  for symbol in elf.get_section_by_name('.symtab').iter_symbols():
   if symbol['st_info']['type']!='STT_FUNC' or not symbol['st_size']:continue
   section=elf.get_section(symbol['st_shndx']); data=section.data();start=symbol['st_value']//8;end=(symbol['st_value']+symbol['st_size'])//8; depths=[];slots={};calls=[]
   for i in range(start,end):
    op,regs,off,imm=struct.unpack_from('<BBhi',data,i*8);dst=regs&15;src=regs>>4
    if op&7 in (1,2,3) and ((op&7==1 and src==10) or (op&7 in (2,3) and dst==10)):
     depths.append(-off);slots.setdefault(str(off),[]).append(i)
    if op==0xbf and src==10 and i+1<end:
     nop,nregs,noff,nimm=struct.unpack_from('<BBhi',data,(i+1)*8)
     if nop in (0x07,0x04) and nregs&15==dst:depths.append(-nimm)
    if op==0x85 and src==1:calls.append(dict(instruction=i,target=imm))
   depth=max([0,*depths]);funcs.append(dict(name=symbol.name,section=section.name,bytes=depth,rounded=(depth+31)//32*32,slots=slots,calls=calls))
 record=dict(request=row['request'],B=str(obj),old_B=row['B'],old_main_bytes=row['main_frame_bytes'],comparison=comparison.stdout.strip(),comparison_rc=comparison.returncode,functions=funcs)
 records.append(record);print(row['request'].split('post-')[-1],comparison.stdout.strip(),[(f['name'],f['bytes'],f['rounded']) for f in funcs])
(raw/'x86-frames.json').write_text(json.dumps(records,indent=2)+'\n')
