"""Retain per-value allocation sources for the unresolved ARM64 frame."""
import inspect,json,subprocess,sys
from pathlib import Path
work=Path('/var/tmp/kprog-worktrees/kprog-cxa-arg57');raw=Path('/workspaces/kprog-raw/cxa-arg57');scratch=Path('/var/tmp/kprog-tmp/cxa-arg57/mir')
sys.path.insert(0,str(work/'kprog'))
import frame_webs as f
pin=subprocess.check_output(['git','-C',str(work),'rev-parse','HEAD'],text=True).strip();base=f.place_frame_webs
clique={x['index']for x in json.loads((raw/'implicit-placement-graph-1-search.json').read_text())['lower_clique']}
def capture(webs,neighbors):
 caller=inspect.currentframe().f_back;v=caller.f_locals;blocks=v['blocks'];entries={i:[]for i in range(len(webs))}
 for(n,i),(w,store,off,width)in v['rewritten'].items():
  entries[w].append(dict(block=n,instruction=i,store=store,offset=off,width=width,text=blocks[n]['lines'][i].strip(),preceding=[s.strip()for s in blocks[n]['lines'][max(0,i-3):i]],recipe=v['recipes'].get((n,i))))
 facts=[dict(index=i,**w,discriminator=i in v.get('disc_webs',set()),clique=i in clique,stores=sum(x['store']for x in entries[i]),load_widths=sorted({x['width']for x in entries[i]if not x['store']}),store_widths=sorted({x['width']for x in entries[i]if x['store']}),events=entries[i])for i,w in enumerate(webs)]
 (raw/'allocation-value-facts.json').write_text(json.dumps(dict(source_commit=pin,values=facts))+'\n')
 print(json.dumps(dict(webs=len(webs),clique_discriminators=sum(x['clique']and x['discriminator']for x in facts),clique_with_recipes=sum(x['clique']and any(e['recipe']for e in x['events']if e['store'])for x in facts))),flush=True)
 del caller
 return base(webs,neighbors)
f.place_frame_webs=capture
_,report=f.pack_frame_webs((scratch/'webs-input.mir').read_text(),preserve_access_widths=True,live_byte_ranges=True,separate_discriminator_slots=True)
(raw/'allocation-facts-result.json').write_text(json.dumps(dict(source_commit=pin,report=report))+'\n')
