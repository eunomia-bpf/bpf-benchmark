from pathlib import Path
import sys,gzip,json,re,subprocess,datetime,collections
R=Path('/workspaces/kprog-raw/xframe66');OLD=Path('/workspaces/kprog-raw/xframe65')
SOURCE=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/workspaces/repository')
sys.path.insert(0,str(SOURCE/'kprog'))
import verifier_shaping as v
rows=[]
def record(frame,event,arg):
 if event!='return' or frame.f_code.co_name!='reuse_frame_storage':return
 d=frame.f_locals
 if 'neighbors' not in d:return
 slots=d['slots'];bits=d['bits'];effects=d['effects'];full=d['full_mask']
 unknown=0;unknown_examples={};maximum=dict(count=0)
 for number,sequence in effects.items():
  live=d['after'][number]
  for i,(store,complete,bit) in reversed(list(enumerate(sequence))):
   active=live|bit
   if active.bit_count()>maximum['count']:
    maximum=dict(count=active.bit_count(),block=number,access_index=i,slots=[s for s in slots if active&bits[s]])
   live=live&~bit if complete else live if store else live|bit
  incoming=full if d['parents'][number] and number!=d['entry'] else 0
  for parent in d['parents'][number]:incoming &= d['initialized'][parent]
  for i,(store,complete,bit) in enumerate(sequence):
   if complete:incoming|=bit
   elif not store and not incoming&bit:
    unknown|=bit;slot=slots[bit.bit_length()-1];unknown_examples.setdefault(slot,dict(block=number,access_index=i))
 result=dict(eligible=len(slots),colors=len(set(d['colors'].values())),changes=len(d['changed']),unknown_slots=[s for s in slots if unknown&bits[s]],unknown_examples=unknown_examples,maximum=maximum,degree_histogram=dict(collections.Counter(x.bit_count() for x in d['neighbors'])))
 # Keep a short instruction window at the maximum live set and first unknown read.
 targets={maximum['block']}|{x['block'] for x in list(unknown_examples.values())[:3]}
 result['instruction_evidence']={str(n):d['blocks'][n]['lines'][:18] for n in targets}
 rows.append(result)
req='post-0s9h2j'
p=next((OLD/'mir').glob('*'+req+'/*packed.mir.gz'));text=gzip.open(p,'rt').read()
sys.setprofile(record)
for doc in text.split('\n---\n'):
 if 'body:             |' in doc:v.reuse_frame_storage(doc)
sys.setprofile(None)
(R/'liveness.json').write_text(json.dumps(dict(request=req,source_commit=subprocess.check_output(['git','-C',str(SOURCE),'rev-parse','HEAD'],stdin=subprocess.DEVNULL,text=True).strip(),measurements=rows),indent=2)+'\n')
print(req,[(x['eligible'],x['colors'],len(x['unknown_slots']),x['maximum']['count']) for x in rows],flush=True)
