from pathlib import Path
import sys,re,json,hashlib
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-allctime4/kprog')
from verifier_shaping import compact_mir_debug
raw=Path('/workspaces/kprog-raw/allctime4')
a=Path('/var/tmp/kprog-tmp/allctime/post-7d0EC6.ordered.mir').read_text();b=Path('/var/tmp/kprog-tmp/allctime4/post-7d0EC6.compact.mir').read_text()
pattern=re.compile(r'^  !(\d+) = (.*)$',re.M)
x,y=dict(pattern.findall(a)),dict(pattern.findall(b))
locations=[n for n,v in x.items() if '!DILocation(' in v]
rec={'input_sha256':hashlib.sha256(a.encode()).hexdigest(),'compact_sha256':hashlib.sha256(b.encode()).hexdigest(),'nondefinition_text_identical':[line for line in a.splitlines() if not pattern.fullmatch(line)]==[line for line in b.splitlines() if not pattern.fullmatch(line)],'location_definitions_preserved':all(y.get(n)==x[n] for n in locations),'location_count':len(locations),'retained_label_definitions_preserved':all(x[n]==v for n,v in y.items() if '!DILabel(' in v),'asm_goto_target_counts':[a.count('inlineasm-br-indirect-target'),b.count('inlineasm-br-indirect-target')],'idempotent':compact_mir_debug(b)==b}
print(json.dumps(rec,indent=2))
assert rec['nondefinition_text_identical'] and rec['location_definitions_preserved'] and rec['retained_label_definitions_preserved'] and rec['idempotent']
(raw/'provenance.json').write_text(json.dumps(rec,indent=2)+'\n');print(json.dumps(rec,indent=2))
