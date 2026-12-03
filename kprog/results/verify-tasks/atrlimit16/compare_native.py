from pathlib import Path
from elftools.elf.elffile import ELFFile
import hashlib,json
r=Path('/workspaces/kprog-raw/atrlimit16')
records={}
for post in ['BYpc61','JKA8lH']:
 p=Path('/workspaces/kprog-raw/atrlimit14/gen')/('arm64_qemu_corpus_19700101_000002_713901-post-'+post)/'trusted_arm64.proof.o'
 with p.open('rb') as f:
  e=ELFFile(f)
  secs=[dict(name=s.name,size=s['sh_size'],flags=s['sh_flags'],sha256=hashlib.sha256(s.data()).hexdigest()) for s in e.iter_sections() if s['sh_flags'] & 2]
  rels=[]
  for sec in e.iter_sections():
   if sec['sh_type'] not in ['SHT_RELA','SHT_REL']:continue
   target=e.get_section(sec['sh_info'])
   if not target['sh_flags'] & 2:continue
   syms=e.get_section(sec['sh_link'])
   for rel in sec.iter_relocations():
    sym=syms.get_symbol(rel['r_info_sym'])
    rels.append(dict(section=target.name,offset=rel['r_offset'],type=rel['r_info_type'],addend=rel.entry.get('r_addend',0),target=sym.name))
  records[post]=dict(allocated_sections=secs,relocations=rels)
a,b=records.values()
out=dict(allocated_sections_equal=a['allocated_sections']==b['allocated_sections'],relocations_equal=a['relocations']==b['relocations'],allocated_sections={p:v['allocated_sections'] for p,v in records.items()},section_equalities={x['name']:x==y for x,y in zip(a['allocated_sections'],b['allocated_sections'])},relocation_counts={p:len(v['relocations']) for p,v in records.items()})
if a['relocations']!=b['relocations']:
 out['relocation_differences']=[(x,y) for x,y in zip(a['relocations'],b['relocations']) if x!=y][:10]
(r/'native-equivalence.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
