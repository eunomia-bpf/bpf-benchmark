from pathlib import Path
import bisect,json
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/aframe131')
sections=json.loads((R/'btf-source-ranges.json').read_text());native=json.loads((R/'native-source-locations.json').read_text());lines=[n['line'] for n in native]
obj=Path('/workspaces/kprog-raw/aframe129/gen-specialized/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY/trusted_arm64.bpf.o')
with obj.open('rb') as f:base=ELFFile(f).get_section_by_name('kprobe/trusted').data_size//8
hist=json.loads((R/'histogram.json').read_text());wanted={v['B']:v for v in hist['top']};wanted.setdefault(14381,{'B':14381})
out=[]
for B,v in wanted.items():
 sec='.text' if B>=base else 'kprobe/trusted';idx=B-base if B>=base else B;rows=sections[sec]
 q=bisect.bisect_right([r['B'] for r in rows],idx)-1
 if q<0:continue
 r=dict(rows[q]);r.update(B=B,section=sec,source_B=r['B'],visits=v.get('visits'),instruction=v.get('instruction'),differing=v.get('differing',{}))
 if r['file'].endswith('trusted_arm64.bpf.c'):
  at=bisect.bisect_right(lines,r['line'])-1
  if at>=0:r.update(P=native[at]['P'],native_instruction=native[at]['native_instruction'])
 out.append(r)
(R/'instruction-evidence.json').write_text(json.dumps(out,indent=2)+'\n')
for r in out[:6]:print('B',r['B'],'visits',r['visits'],'P',r.get('P'))
