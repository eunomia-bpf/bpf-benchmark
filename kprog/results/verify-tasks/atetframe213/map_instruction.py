from pathlib import Path
from elftools.elf.elffile import ELFFile
import json
b=next(Path('/workspaces/kprog-raw/atetframe207/candidate209-gen').glob('*/trusted_arm64.bpf.o'))
target=28630*8
out={'request':'post-JJoagQ','instruction':28630,'byte_offset':target,'object':str(b),'locations':[],'inline_scopes':[]}
with b.open('rb') as f:
 e=ELFFile(f);d=e.get_dwarf_info()
 for cu in d.iter_CUs():
  lp=d.line_program_for_CU(cu);entries=[v.state for v in lp.get_entries() if v.state is not None]
  for a,z in zip(entries,entries[1:]):
   if not a.end_sequence and a.address <= target < z.address:
    fn=lp['file_entry'][a.file if lp.header.version >= 5 else a.file-1];name=fn.name.decode();out['locations'].append(dict(file=name,line=a.line,column=a.column,address=a.address))
  for die in cu.iter_DIEs():
   attrs=die.attributes;lo=attrs.get('DW_AT_low_pc');hi=attrs.get('DW_AT_high_pc')
   if lo and hi:
    end=hi.value if hi.form=='DW_FORM_addr' else lo.value+hi.value
    if lo.value<=target<end:
     row={'tag':die.tag,'low':lo.value,'high':end}
     for n in ['DW_AT_name','DW_AT_call_line','DW_AT_call_file','DW_AT_decl_line']:
      if n in attrs:
       v=attrs[n].value;row[n]=v.decode() if isinstance(v,bytes) else v
     if 'DW_AT_abstract_origin' in attrs:
      origin=die.get_DIE_from_attribute('DW_AT_abstract_origin')
      for n in ['DW_AT_name','DW_AT_decl_line','DW_AT_decl_file']:
       if n in origin.attributes:
        v=origin.attributes[n].value;row[n]=v.decode() if isinstance(v,bytes) else v
     out['inline_scopes'].append(row)
Path('/workspaces/kprog-raw/atetframe213/instruction-map.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
