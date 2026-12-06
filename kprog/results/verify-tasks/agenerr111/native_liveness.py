import sys,json,collections
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-agenerr111');R=Path('/workspaces/kprog-raw/agenerr111')
sys.path.insert(0,str(W/'kprog/arm64'))
import trusted_specializer as a
from verifier_shaping import arm64_section_map_relocations,color_stack_words
req=Path('/workspaces/kprog-raw/agenerr106/requests.tsv').read_text().strip().split('\t');meta=json.loads(Path(req[5]).read_text())
B=Path('/workspaces/kprog-raw/agenerr106/candidate')/(req[0]+'-'+req[2])
f,_=a.gen.parse_native_linked_program(a.gen.Bench('trusted_arm64',req[3],'raw'),B)
f=arm64_section_map_relocations(f,Path(req[4]),meta['maps'],isa=a.gen)
insns=[i for body in f.values() for i in body]
targets=a.gen.calls.indirect_targets(insns);reads=set();accesses={};states={}
low,high,payload=a.gen.collect_layout(insns,targets,a.gen,stack_reads=reads,stack_accesses=accesses,source_states=states)
bias=((-min(0,low)+7)//8)*8;size=max(8,((bias+max(0,high)+7)//8)*8)
words={i*8-bias for i in range((size+7)//8) if None in reads or i*8-bias in reads};after={}
cells=color_stack_words(accesses,words,after)
serial=lambda d:{hex(k):{n:sorted(v) if None not in v else ['all'] for n,v in x.items() if isinstance(v,set)} for k,x in d.items()}
(R/'native-accesses.json').write_text(json.dumps(serial(accesses),indent=2)+'\n')
rows=[]
for pc in [0x345c,0x346c,0x3478,0x3480,0x3488,0x4df4,0x4dfc,0x4e24]:
 d=accesses[pc]; live=(words if None in d['reads'] else d['reads']) | (after[pc]-(words if None in d['kills'] else d['kills']))
 rows.append(dict(P=hex(pc),reads=sorted(d['reads'],key=str),kills=sorted(d['kills'],key=str),live_before=sorted(live),dead_before=sorted(words-live)))
out=dict(stack_min=low,stack_max=high,bias=bias,size=size,cells=cells,rows=rows,insns={hex(i.addr):i.raw for i in insns if any(abs(i.addr-p)<20 for p in [0x346c,0x4df4,0x4e24])})
(R/'native-liveness.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(dict(bias=bias,size=size,rows=rows)))
