from pathlib import Path
import json,re
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/aframe326')
row=(R/'requests.tsv').read_text().strip().split('\t')
B=R/'generated'/(row[0]+'-'+row[2])/'trusted_arm64.bpf.o'
with B.open('rb') as f:
 e=ELFFile(f)
 helpers=[s.name for s in e.get_section_by_name('.symtab').iter_symbols() if s['st_info']['type']=='STT_FUNC' and '.native_region' in s.name]
frames=[dict(function=m[1],bytes=int(m[2])) for m in re.finditer(r'^function=(\S+) final_stack_bytes=(\d+)',(R/'new-frames.log').read_text(),re.M)]
chain=sum((f['bytes']+31)//32*32 for f in frames)
result=dict(helpers=helpers,frames=frames,rounded_chain=chain)
(R/'generated-checks.json').write_text(json.dumps(result,indent=2)+'\n')
print('frames',[f['bytes'] for f in frames],'rounded chain',chain,'helpers',len(helpers))
