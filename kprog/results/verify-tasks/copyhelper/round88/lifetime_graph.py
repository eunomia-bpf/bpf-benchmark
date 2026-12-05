from pathlib import Path
import json,sys,re,collections
root=Path('/var/tmp/kprog-worktrees/kprog-copyhelper87');sys.path.insert(0,str(root/'kprog'));import verifier_shaping as v
p=next(Path('/var/tmp/kprog-tmp/copyhelper87/generation').glob('*post-fg2gAp/generated/trusted_x86.bpf.packed.mir'));document=next(d for d in p.read_text().split('\n---\n') if 'body:             |' in d)
records=[]
def record(frame,event,arg):
 if event!='return' or frame.f_code is not v.reuse_frame_storage.__code__:return
 d=frame.f_locals
 if 'neighbors' not in d:return
 slots=d['slots'];neighbors=d['neighbors'];colors=d.get('colors',{});blocks=d['blocks'];before=d['before'];after=d['after'];names={int(m[1]):m[2] for m in re.finditer(r'^  - \{ id: (\d+), name: (.*?), type:',d['head'],re.M)}
 target_sites=json.loads(Path('/workspaces/kprog-raw/copyhelper88/before-mir-sites.json').read_text())['sites']
 site_blocks={site:sorted({int(re.search(r'bb\.(\d+)',event['block'])[1]) for event in events}) for site,events in target_sites.items()}
 detail={}
 for site,ns in site_blocks.items():
  chosen=sorted(set(ns)|{n-1 for n in ns if n-1 in blocks}|{n+1 for n in ns if n+1 in blocks})
  detail[site]=[dict(block=n,successors=blocks[n]['successors'],live_in=[slot for i,slot in enumerate(slots) if before[n]&(1<<i)],live_out=[slot for i,slot in enumerate(slots) if after[n]&(1<<i)],stack_accesses=[line.strip() for line in blocks[n]['lines'] if '%stack.' in line and not line.lstrip().startswith('DBG_')]) for n in chosen]
 top=sorted(before,key=lambda n:before[n].bit_count(),reverse=True)[:5]
 records.append(dict(site_blocks=detail,slots=slots,declarations=names,neighbors=neighbors,colors=colors,unknown_init_slots=[slots[i] for i in range(len(slots)) if sum(1 for j in range(len(slots)) if neighbors[i]&(1<<j))==len(slots)-1],max_live_blocks=[dict(block=n,live_count=before[n].bit_count(),slots=[s for i,s in enumerate(slots) if before[n]&(1<<i)]) for n in top],eligible=len(slots),declared=len(d['declarations']),ineligible=sorted(set(d['declarations'])-set(slots))))
sys.setprofile(record)
result,changes=v.reuse_frame_storage(document)
sys.setprofile(None)
Path('/workspaces/kprog-raw/copyhelper88/lifetime-graph.json').write_text(json.dumps(records,indent=2)+'\n')
for r in records:print('eligible',r['eligible'],'declared',r['declared'],'colors',max(map(int,r['colors'].values()),default=-1)+1,'max-live',r['max_live_blocks'][0]['live_count'],'ineligible',r['ineligible'])
print('additional reusable slots',len(changes))
