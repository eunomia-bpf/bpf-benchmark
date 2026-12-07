import json,re,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/aframe296')
row=(R/'requests.tsv').read_text().strip().split('\t');key=row[0]+'-'+row[2]
with (R/'generated'/key/'trusted_arm64.bpf.o').open('rb') as f:
 elf=ELFFile(f)
 data=elf.get_section_by_name('.BTF').data()
 symbols={sym.name for sym in elf.get_section_by_name('.symtab').iter_symbols() if sym['st_info']['type']=='STT_FUNC'}
_,_,_,hlen,toff,tlen,soff,slen=struct.unpack_from('<HBBIIIII',data)
strings=data[hlen+soff:hlen+soff+slen];pos,end=hlen+toff,hlen+toff+tlen;types=[]
while pos<end:
 name,info,ref=struct.unpack_from('<III',data,pos);kind,vlen=(info>>24)&31,info&65535
 assert 1<=kind<=19,kind
 size={1:4,3:12,4:12*vlen,5:12*vlen,6:8*vlen,13:8*vlen,14:4,15:12*vlen,17:4,19:12*vlen}.get(kind,0)
 params=[struct.unpack_from("<II",data,pos+12+8*i) for i in range(vlen)] if kind==13 else []
 types.append((strings[name:strings.index(b'\0',name)].decode(),kind,vlen,ref,params));pos+=12+size
assert pos==end
functions=[]
for name,kind,vlen,ref,params in types:
 if kind!=12:continue
 assert 1<=ref<=len(types),(name,ref,len(types))
 proto=types[ref-1];assert proto[1]==13,(name,proto)
 functions.append(dict(name=name,prototype=ref,parameters=proto[2],parameter_names=[strings[n:strings.index(b"\0",n)].decode() for n,t in proto[4]]))
helpers=[f for f in functions if '.native_region' in f['name']]
assert len(helpers)==1 and helpers[0]['parameters']==4,helpers
assert helpers[0]['name'] in symbols,(helpers,symbols)
assert all(helpers[0]['parameter_names']),helpers
frames=[(m[1],int(m[2])) for m in re.finditer(r'^function=(\S+) final_stack_bytes=(\d+)',(R/'new-frames.log').read_text(),re.M)]
assert len(frames)==2,frames
chain=sum((b+31)//32*32 for _,b in frames)
result=dict(btf_types=len(types),functions=functions,frames=frames,rounded_chain=chain)
(R/'generated-checks.json').write_text(json.dumps(result,indent=2)+'\n')
assert chain<=512,result
print('generated helper prototype valid; rounded chain',chain)
