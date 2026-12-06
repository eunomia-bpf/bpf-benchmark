import hashlib
import json
import sys
from pathlib import Path

worktree = Path('/var/tmp/kprog-worktrees/kprog-atetframe87')
raw = Path('/workspaces/kprog-raw/atetframe84')
previous = Path('/workspaces/kprog-raw/atetframe82')
output = previous / 'gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA'
sys.path.insert(0, str(worktree / 'kprog'))
from arm64 import trusted_specializer as ts

row = (previous / 'requests.tsv').read_text().strip().split('\t')
artifacts = json.loads((output / 'artifacts.json').read_text())
metadata = json.loads(Path(row[5]).read_text())
functions, rodata = ts.gen.parse_native_linked_program(
    ts.gen.Bench('trusted_arm64', row[3], 'raw'), output)
functions = ts.arm64_section_map_relocations(
    functions, Path(row[4]), metadata['maps'], isa=ts.gen)

from verifier_shaping import Arm64RangeProvenance
from arm64_target_contract import configured_target
insns=sorted([i for body in functions.values() for i in body],key=lambda i:i.addr)
obj=Arm64RangeProvenance.__new__(Arm64RangeProvenance);obj.isa=ts.gen
bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m['map_type'],value_size=m['value_size'],allocator_target=configured_target()) for m in metadata['maps']]
facts=obj.map_value_intervals(insns,bindings)
evidence=dict(facts={hex(p):{str(k):v for k,v in facts.get(p,{}).items()} for p in [0x3014,0x3018,0x301c,0x3020]},allocator_targets=obj.allocator_targets)
Path('/workspaces/kprog-raw/atetframe87/interval-transport.json').write_text(json.dumps(evidence,indent=2)+'\n')
value=facts.get(0x301c,{}).get('ARM64_X8')
print('P0x301c X8',value,'proven',obj.map_high_bit_proven(0x301c,value,8) if value else False)
