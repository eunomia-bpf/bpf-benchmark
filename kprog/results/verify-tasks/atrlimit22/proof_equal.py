from elftools.elf.elffile import ELFFile
import hashlib,json
from pathlib import Path
base=Path('/workspaces/kprog-raw/atrlimit21/gen');data={}
for req in ['post-BYpc61','post-JKA8lH']:
 p=base/('arm64_qemu_corpus_19700101_000002_713901-'+req)/'trusted_arm64.proof.o'
 t=ELFFile(open(p,'rb')).get_section_by_name('.text').data()
 data[req]={f'P0x{a:x}..0x{b-4:x}':hashlib.sha256(t[a:b]).hexdigest() for a,b in [(0x322c,0x323c),(0x4c40,0x4cf0),(0x5000,0x503c)]}
print(json.dumps(data,indent=2))
