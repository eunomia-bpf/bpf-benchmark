"""Observe the pending bounded-fill B after the larger request families."""
import csv,hashlib,importlib.util,json,struct,sys
from pathlib import Path
from elftools.elf.elffile import ELFFile
sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools')
import vindex
RAW=Path('/workspaces/kprog-raw/cxa-exec-next')
def main():
 row=next(csv.reader((RAW/'requests.tsv').open(),delimiter='\t'));key=row[0]+'-'+row[2];directory=RAW/'gen-root'/key
 if not (directory/'gen.json').exists():
  (RAW/'observation-pending.json').write_text(json.dumps(dict(status='generation pending'))+'\n');return
 generation=json.loads((directory/'gen.json').read_text())
 if generation['status']!='generated':raise RuntimeError(generation['error'])
 obj=directory/'trusted_arm64.bpf.o';frames=[]
 with obj.open('rb') as f:
  elf=ELFFile(f)
  for symbol in elf.get_section_by_name('.symtab').iter_symbols():
   if symbol['st_info']['type']!='STT_FUNC':continue
   code=elf.get_section(symbol['st_shndx']).data()[symbol['st_value']:symbol['st_value']+symbol['st_size']];extent=0
   for offset in range(0,len(code),8):
    op,regs,off,imm=struct.unpack_from('<BBhi',code,offset)
    if op&7 in (1,2,3) and ((regs>>4) if op&7==1 else regs&15)==10:extent=max(extent,-off)
    if op==0xbf and regs>>4==10 and offset+16<=len(code):
     next_op,next_regs,_,next_imm=struct.unpack_from('<BBhi',code,offset+8)
     if next_op==7 and next_regs&15==regs&15:extent=max(extent,-next_imm)
   frames.append(dict(name=symbol.name,direct_stack_extent=extent,rounded_direct_stack_extent=(extent+31)//32*32))
 (RAW/'frames.json').write_text(json.dumps(frames,indent=2)+'\n')
 if any(f['rounded_direct_stack_extent']>512 for f in frames):
  (RAW/'observation-pending.json').write_text(json.dumps(dict(status='frame above 512 bytes',frames=frames))+'\n');return
 index=list(csv.DictReader(vindex.INDEX.open(),delimiter='\t'));prior=[r for r in index if r['request']==key];reference=json.loads(prior[-1]['context']);artifact=json.loads((directory/'artifacts.json').read_text())
 binary=Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b');context=vindex.request_context(row,artifact,hashlib.sha256(binary.read_bytes()).hexdigest(),reference['inner_shapes'],reference['globals'])
 (RAW/(key+'.context.json')).write_text(json.dumps(context,indent=2)+'\n')
 spec=importlib.util.spec_from_file_location('arm64_fill_observation','/workspaces/kprog-raw/cxa-ucmp-observe/observe.py');source=importlib.util.module_from_spec(spec);spec.loader.exec_module(source)
 source.RAW=RAW;source.OUT=RAW;source.TASK='cxa-fillscope';source.TARGET_POST=row[2];source.TARGET_GEN=RAW/'gen-root';source.LAND_RECOVERY=str(RAW/'land.py');source.main()
if __name__=='__main__':main()
