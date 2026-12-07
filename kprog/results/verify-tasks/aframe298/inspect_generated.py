from pathlib import Path
import hashlib,json,re,struct,subprocess
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/aframe298');P=Path('/workspaces/kprog-raw/aframe296')
row=(P/'requests.tsv').read_text().strip().split('\t');key=row[0]+'-'+row[2]
B=P/'generated'/key/'trusted_arm64.bpf.o'
run=subprocess.run(['llvm-dis-18','/var/tmp/kprog-tmp/aframe296/generated-final.bc','-o','-'],stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True)
match=re.search(r'^define internal void @([^ (]+\.native_region[^ (]*)\(([^\n]*)\) [^\n]*!dbg !(\d+)',run.stdout,re.M)
assert match
name,args,debug=match.groups();assert re.fullmatch(r'ptr %0',args),args
metadata=re.search(r'^!'+debug+r' = distinct !DISubprogram\([^\n]*',run.stdout,re.M)[0]
assert 'name: "'+name+'"' in metadata and 'linkageName: "'+name+'"' in metadata
with B.open('rb') as f:
 elf=ELFFile(f);data=elf.get_section_by_name('.BTF').data()
 syms=[s for s in elf.get_section_by_name('.symtab').iter_symbols() if s['st_info']['type']=='STT_FUNC']
 helper=next(s for s in syms if s.name==name)
 _,_,_,hlen,toff,tlen,soff,slen=struct.unpack_from('<HBBIIIII',data)
 strings=data[hlen+soff:hlen+soff+slen]
 def string(n):return strings[n:strings.index(b'\0',n)].decode()
 types=[];pos=hlen+toff;end=pos+tlen
 while pos<end:
  n,i,t=struct.unpack_from('<III',data,pos);k,v=(i>>24)&31,i&65535
  size={1:4,3:12,4:12*v,5:12*v,6:8*v,13:8*v,14:4,15:12*v,17:4,19:12*v}.get(k,0)
  params=[struct.unpack_from('<II',data,pos+12+8*j) for j in range(v)] if k==13 else []
  types.append(dict(name=string(n),kind=k,count=v,type=t,parameters=params));pos+=12+size
 assert pos==end
 function=next(t for t in types if t['kind']==12 and t['name']==name)
 proto=types[function['type']-1];assert proto['kind']==13 and proto['count']==1
 pn,pt=proto['parameters'][0];assert string(pn)=='arg1' and types[pt-1]['kind']==2
 accesses=[]
 for sec in elf.iter_sections():
  if not sec['sh_flags']&4:continue
  funcs=sorted([s for s in syms if s['st_shndx']==elf.get_section_index(sec.name)],key=lambda s:s['st_value'])
  for index,(code,regs,off,imm) in enumerate(struct.iter_unpack('<BBhi',sec.data())):
   cls=code&7;dst,src=regs&15,regs>>4
   if off>=-512 or not ((cls==1 and src==10) or (cls in (2,3) and dst==10)):continue
   owners=[s for s in funcs if s['st_value']<=index*8]
   accesses.append(dict(section=sec.name,instruction=index,code=code,offset=off,function=owners[-1].name if owners else None))
frames=[dict(function=m[1],bytes=int(m[2])) for m in re.finditer(r'^function=(\S+) final_stack_bytes=(\d+)',(P/'new-frames.log').read_text(),re.M)]
chain=sum((f['bytes']+31)//32*32 for f in frames)
result=dict(request=key,source_commit=json.loads((B.parent/'gen.json').read_text())['source_commit'],object=str(B),sha256=hashlib.sha256(B.read_bytes()).hexdigest(),helper=dict(name=name,llvm_parameter=args,btf_parameter_name=string(pn),btf_parameter_kind='pointer',metadata_matches=True),frames=frames,rounded_chain=chain,frame_requirement_met=chain<=512,stack_accesses_beyond_512=accesses)
(R/'generated-evidence.json').write_text(json.dumps(result,indent=2)+'\n')
print('helper LLVM/BTF/ELF signature agrees: one pointer parameter named arg1 in BTF')
print('frames', [f['bytes'] for f in frames], 'rounded chain',chain)
print('object stack accesses beyond 512 bytes:',len(accesses))
for a in accesses[:3]:print(a)
