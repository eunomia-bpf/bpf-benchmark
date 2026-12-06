from pathlib import Path
import bisect,json,struct,tarfile
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/arange112');D=R/'diagnostic';D.mkdir(exist_ok=True)
with tarfile.open(R/'arange112-diagnostic-result.tar.gz') as t:
 for m in t:
  assert m.isfile() and '/' not in m.name
  if not (D/m.name).exists():
   with t.extractfile(m) as src,(D/m.name).open('xb') as dst:
    import shutil
    shutil.copyfileobj(src,dst)
key='arm64_qemu_corpus_19700101_000003_665543-post-3JT6pR'
b=Path('/workspaces/kprog-raw/arange110/gen')/key/'trusted_arm64.bpf.o'
e=ELFFile(b.open('rb'));btf=e.get_section_by_name('.BTF').data();ext=e.get_section_by_name('.BTF.ext').data()
h=struct.unpack_from('<HBBIIIII',btf);strings=btf[h[3]+h[6]:h[3]+h[6]+h[7]]
def s(o):return strings[o:strings.index(b'\0',o)].decode(errors='replace')
hx=struct.unpack_from('<HBBIIIII',ext);pos=hx[3]+hx[6];end=pos+hx[7];size=struct.unpack_from('<I',ext,pos)[0];pos+=4;rows=[]
while pos<end:
 sec,n=struct.unpack_from('<II',ext,pos);pos+=8
 for _ in range(n):
  off,file,line,num=struct.unpack_from('<IIII',ext,pos);pos+=size
  if s(sec)=='kprobe/trusted':rows.append(dict(B=off//8,line=s(line),line_number=num>>10))
native=json.loads((R/'native-source-map.json').read_text())
starts=[r['B'] for r in rows];report=json.loads((D/'analysis-summary.json').read_text());mapping=[]
for x in report['top']:
 i=bisect.bisect_right(starts,x['B'])-1
 mapping.append(dict(**x,source=rows[i],native_candidates=native.get(rows[i]['line'].strip(),[]),next_source=rows[i+1] if i+1<len(rows) else None))
(R/'instruction-evidence.json').write_text(json.dumps(dict(source_commit='829343184d02d7738efa5cd05bf8e4bf89294693',request=key,diagnostic_only=True,instructions=mapping),indent=2)+'\n')
(R/'analysis.done').write_text('capture collected and instruction mapping complete\n')
print('diagnostic collected:',report['captured_instruction_visits'],'visits,',report['distinct_instructions'],'instructions')
for x in mapping[:5]:print('B'+str(x['B']),'visits',x['visits'],'generated line',x['source']['line_number'])
