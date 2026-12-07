import json,struct,bisect,collections
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe257');m=json.loads(Path('/workspaces/repository/kprog/results/verify-tasks/atetframe253/source-map.json').read_text());rows=m['sections'][m['main']];starts=[x['B'] for x in rows]
def loc(n):return rows[bisect.bisect_right(starts,n)-1]
p=Path('/workspaces/kprog-raw/atetframe250/gen/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ/trusted_arm64.bpf.o')
with p.open('rb') as f: data=ELFFile(f).get_section_by_name(m['main']).data()
uses=[]
for n in range(len(data)//8):
 op,reg,off,imm=struct.unpack_from('<BBhi',data,n*8);dst=reg&15;src=reg>>4
 if op&7==1 and src==10 and off==-312:uses.append(dict(B=n,register=dst,source=loc(n)))
(R/'slot312-reads.json').write_text(json.dumps(uses,indent=2)+'\n')
c=collections.Counter((x['source'].get('P'),x['source'].get('native')) for x in uses)
print('direct reads',len(uses),'native locations',len(c))
for k,n in c.most_common(17):print(k,n)
