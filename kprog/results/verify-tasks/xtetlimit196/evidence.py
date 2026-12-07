import json, subprocess, re, struct
from pathlib import Path
from datetime import datetime, timezone
from elftools.elf.elffile import ELFFile
raw=Path('/workspaces/kprog-raw/xtetlimit196');old=Path('/workspaces/kprog-raw/xtetlimit195')
base=Path('/workspaces/kprog-raw/xtetlimit194')
p=base/'gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX/trusted_x86.bpf.o'
line_records=[];inline=[]
with p.open('rb') as stream:
 elf=ELFFile(stream);bt=elf.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',bt);s=bt[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return s[i:s.index(b'\0',i)].decode(errors='replace')
 ex=elf.get_section_by_name('.BTF.ext').data();eh=struct.unpack_from('<HBBIIIIIII',ex);start=eh[3]+eh[6];end=start+eh[7];size=struct.unpack_from('<I',ex,start)[0];i=start+4
 while i<end:
  name,count=struct.unpack_from('<II',ex,i);i+=8
  for j in range(count):
   addr,file,line,lc=struct.unpack_from('<IIII',ex,i);i+=size
   if st(name)=='kprobe/trusted' and 6168<=addr//8<=6187:
    line_records.append({'B':addr//8,'line':lc>>10,'source':st(line)})
 dwarf=elf.get_dwarf_info()
 for cu in dwarf.iter_CUs():
  lp=dwarf.line_program_for_CU(cu)
  for die in cu.iter_DIEs():
   a=die.attributes;lo=a.get('DW_AT_low_pc');hi=a.get('DW_AT_high_pc')
   if die.tag=='DW_TAG_inlined_subroutine' and lo and hi and lo.value<=6183*8<lo.value+hi.value:
    cf=a.get('DW_AT_call_file');cl=a.get('DW_AT_call_line')
    inline.append({'byte_offset':lo.value,'bytes':hi.value,'call_file':lp['file_entry'][cf.value].name.decode() if cf else None,'call_line':cl.value if cl else None})
native=json.loads((base/'native-instructions.json').read_text())
evidence={'observed_utc':datetime.now(timezone.utc).isoformat(),'candidate_commit':'64ad1cdbcba8b594a545719522e7b7a62e8a9205','generation':json.loads((old/'gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX/gen.json').read_text()),'relation_counts':{'status':'not-written','sites':['0xb22','0x792','0xccb'],'output':str(old/'relation-counts-before-load.json')},'missing_pipeline_outputs':[name for name in ['diagnostic.exit','generation.exit','pipeline.exit','load-results-post-13aOPX.json','load-results-post-1O5BCt.json'] if not (old/name).exists()],'refusals':[{'commit':'5e05f2732a','B':12839,'P':'0xdc9','processed':2368975,'rounded_call_chain':480,'action':'earlier-retained'},{'commit':'f9334f66d683b96f4888d1fb7a95dd1ea2ac1083','B':6183,'P':'0xdc9','processed':1925887,'stack_bytes':[464,0],'rounded_call_chain':480,'action':'earlier-retained','mapping_basis':'BTF line information and DWARF inline call at generated C line 16121, bracketed by native mov eax,eax and byte store; native instruction list identifies the intervening byte load','line_records':line_records,'inline_calls':inline,'native_sequence':[x for x in native if 0xdc1<=int(x['pc'],16)<=0xdcd]}],'partition_growth':json.loads((raw/'partition-growth.json').read_text()),'counts':{'application':'tetragon','accepted_before':0,'accepted_after':0,'total':14,'representatives_accepted_before':0,'representatives_accepted_after':0,'representatives_total':2,'new_loads':0,'new_claims':0,'new_generated_B':0}}
ps=subprocess.run(['ps','-o','pid=,ppid=,stat=,etimes=,time=,rss=,args=','-p','1813823,1814867,1814869,1926734'],capture_output=True,text=True,stdin=subprocess.DEVNULL)
evidence['background_ps']=ps.stdout.strip().splitlines()
(raw/'instruction-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
print(json.dumps({'generation':evidence['generation']['error'],'relation_counts':evidence['relation_counts']['status'],'mapped_B':6183,'mapped_P':'0xdc9','live_processes':len(evidence['background_ps']),'new_loads':0}))
