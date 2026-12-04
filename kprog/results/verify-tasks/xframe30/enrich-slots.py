from pathlib import Path
import json,csv,collections
R=Path('/workspaces/kprog-raw/xframe30');summary=[]
for p in R.glob('post-*-slots.json'):
 d=json.loads(p.read_text());a=d['slots'];assert all('live_in_blocks' in x for x in a)
 for x in a:x['source_examples']=' || '.join(list(x['sources'])[:2])[:550]
 p.write_text(json.dumps(d,indent=2))
 with p.with_suffix('.tsv').open('w') as f:
  fields=['slot','kind','size','reads','stores','first_line','last_line','first_block','last_block','live_in_blocks','live_out_blocks','classes','literals','source_examples'];w=csv.DictWriter(f,fieldnames=fields,delimiter='\t',extrasaction='ignore');w.writeheader();w.writerows(a)
 summary.append(dict(post=p.stem.split('-slots')[0],objects=len(a),allocated_bytes=sum(x['size'] for x in a),default_objects=sum(x['kind']=='default' for x in a),spill_objects=sum(x['kind']=='spill-slot' for x in a),max_live_in_blocks=max(x['live_in_blocks'] for x in a)))
(R/'frame-summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary))
