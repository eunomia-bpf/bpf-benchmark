import bisect,json,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xframe160')
p=Path('/workspaces/kprog-raw/xframe157/gen/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j/trusted_x86.bpf.o')
with p.open('rb') as f:
 e=ELFFile(f);code=e.get_section_by_name('kprobe/trusted').data()+e.get_section_by_name('.text').data()
ins=list(struct.iter_unpack('<BBhi',code)); btf=json.loads(Path('/workspaces/kprog-raw/xframe158/btf.json').read_text());indices=[x['B'] for x in btf]
def row(i):
 o,r,d,v=ins[i];q=btf[bisect.bisect_right(indices,i)-1]
 return dict(B=i,opcode=hex(o),dst=r&15,src=r>>4,offset=d,immediate=v,line=q['line'],text=q['text'])
a={}
for offset in [-344,-352,-384]:
 hits=[i for i,(o,r,d,v) in enumerate(ins) if d==offset and ((o&7)==1 and r>>4==10 or (o&7) in (2,3) and r&15==10)]
 a[str(offset)]=dict(accesses=[row(i) for i in hits],near_target_windows=[dict(center=i,instructions=[row(n) for n in range(max(0,i-8),min(len(ins),i+9))]) for i in hits if 320000<i<329000])
(R/'spill-accesses.json').write_text(json.dumps(a,indent=2)+'\n')
for k,x in a.items():
 print('fp'+k,'accesses',len(x['accesses']))
 for w in x['near_target_windows']:
  c=w['instructions'][8];print(c['B'],c['opcode'],c['dst'],c['src'],c['line'],c['text'].strip()[:110])
