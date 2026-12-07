import bisect,collections,gzip,json,re,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xframe194');G=Path('/workspaces/kprog-raw/xframe193/gen/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j')
with (G/'trusted_x86.bpf.o').open('rb') as f:
 e=ELFFile(f);code=e.get_section_by_name('kprobe/trusted').data();b=e.get_section_by_name('.BTF').data();ext=e.get_section_by_name('.BTF.ext').data()
h=struct.unpack_from('<I',b,4)[0];so,sl=struct.unpack_from('<II',b,16);strings=b[h+so:h+so+sl]
def string(off):return strings[off:strings.index(b'\0',off)].decode(errors='replace')
h=struct.unpack_from('<I',ext,4)[0];lo,ll=struct.unpack_from('<II',ext,16);buf=ext[h+lo:h+lo+ll];size=struct.unpack_from('<I',buf)[0];pos=4;records=[]
while pos<len(buf):
 sec,count=struct.unpack_from('<II',buf,pos);pos+=8
 for _ in range(count):
  off,file,line,lc=struct.unpack_from('<IIII',buf,pos);pos+=size
  if string(sec)=='kprobe/trusted':records.append(dict(B=off//8,text=string(line),line=lc>>10))
records.sort(key=lambda r:r['B']);keys=[r['B'] for r in records]
def source(i):
 k=bisect.bisect_right(keys,i)-1
 return records[k] if k>=0 else None

points=[30690,30698,39097]
report={'request':'post-0s9h2j','source_commit':'f93ad58511','processed':1472673,'first_refusal_B':30690,'source':source(30690),'previous':{'source_commit':'d3bceab95d','first_refusal_B':39097,'P':'0x8b4','processed':16777217},'iterator_read_source':source(30698)}
(R/'instruction-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
