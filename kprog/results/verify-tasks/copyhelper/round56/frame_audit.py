import gzip,json,sys,struct,subprocess,re,importlib.util
from pathlib import Path
from elftools.elf.elffile import ELFFile
ROOT=Path('/var/tmp/kprog-worktrees/kprog-copyhelper56')
RAW=Path('/workspaces/kprog-raw/copyhelper56'); SCR=Path('/var/tmp/kprog-tmp/copyhelper56'); SCR.mkdir(parents=True,exist_ok=True)
rows=json.loads(gzip.decompress(Path('/workspaces/repository/kprog/results/verify-tasks/copyhelper/round55/verdicts.json.gz').read_bytes()))
res=[]
for row in rows:
 if 't69qvy' in row['request']:continue
 post=row['request'].split('post-')[-1]; arch=row['arch']; b=Path(row['B']); funcs=[]
 with b.open('rb') as f:
  elf=ELFFile(f); sym=elf.get_section_by_name('.symtab')
  for s in sym.iter_symbols():
   if s['st_info']['type']!='STT_FUNC' or not s['st_size']: continue
   sec=elf.get_section(s['st_shndx']); data=sec.data(); start=s['st_value']//8; end=(s['st_value']+s['st_size'])//8
   slots={}; calls=[]; frameptr=[]
   for i in range(start,end):
    op,regs,off,imm=struct.unpack_from('<BBhi',data,i*8); dst=regs&15; src=regs>>4
    if op&7 in (1,2,3) and ((op&7==1 and src==10) or (op&7 in (2,3) and dst==10)):
     width={0:4,8:2,16:1,24:8}[op&24]; slots.setdefault(off,[]).append([i,width,'read' if op&7==1 else 'write'])
    if op==0x85 and src==1:calls.append([i,imm])
    if op==0xbf and src==10:
     if i+1<end:
      op1,regs1,off1,imm1=struct.unpack_from('<BBhi',data,(i+1)*8)
      if op1 in (0x07,0x04) and regs1&15==dst:frameptr.append([i,imm1])
   depth=max([0,*[-o for o in slots],*[-p[1] for p in frameptr]])
   funcs.append(dict(name=s.name,section=sec.name,start=start,end=end,direct_frame_bytes=depth,rounded_frame=(depth+31)//32*32,slots={str(k):v for k,v in sorted(slots.items())},frame_addresses=frameptr,calls=calls))
 out=dict(request=row['request'],arch=arch,B=str(b),source_commit=row['source_commit'],functions=funcs)
 res.append(out)
 print(post,[(f['name'],f['direct_frame_bytes'],len(f['slots']),len(f['calls'])) for f in funcs])
 if post=='vGBOlO':continue
 sys.path.insert(0,str(ROOT/'kprog'))
 spec=importlib.util.spec_from_file_location('special_'+arch,ROOT/f'kprog/{arch}/trusted_specializer.py'); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
 gen=mod.gen; name='trusted_'+arch; d=SCR/post; d.mkdir(exist_ok=True)
 (d/(name+'.proof.o')).write_bytes((b.parent/(name+'.proof.o')).read_bytes())
 fields=row['request_line'].split('\t'); meta=json.loads(Path(fields[5]).read_text()); maps=meta['maps']; kind=mod.context_kind(meta['prog_type'])
 if arch=='arm64':
  functions,rodata=gen.parse_native_linked_program(gen.Bench(name,fields[3],'raw'),d)
  functions=mod.arm64_section_map_relocations(functions,Path(fields[4]),maps,isa=gen)
  text=gen.render_program(name,fields[3],functions,kind,rodata16=rodata,linked_exit=True,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m['map_type'],value_size=m['value_size']) for m in maps])
  text=mod.arm64_masked_ranges(text,functions,isa=gen)
 else:
  insns,functions,exit_addr,rodata=gen.parse_native_linked_program(name,d)
  text=gen.render_program(name,insns,functions,kind=kind,exit_addr=exit_addr,rodata16=rodata,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in maps],kernel_functions={})
  text=mod.x86_affine_ranges(text,[insns,*functions.values()],isa=gen)
 text=text.replace(f'#include "../{arch}_sim_local_bpf.h"','#include '+json.dumps(str(ROOT/f'kprog/{arch}/{arch}_sim_local_bpf.h')))
 (d/(name+'.bpf.c')).write_text(text)
 out['declarations']=[l for l in text.splitlines() if l.startswith('#define') and any(w in l for w in ['STACK','FRAME','TAG'])]
 print(post,'declarations',out['declarations'][:12])
(RAW/'frame-evidence.json').write_text(json.dumps(res,indent=2)+'\n')
