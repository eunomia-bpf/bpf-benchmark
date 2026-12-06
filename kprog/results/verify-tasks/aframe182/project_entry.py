from pathlib import Path
import gzip,re,json,collections
R=Path('/workspaces/kprog-raw/aframe182');tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=');rows=[]
with gzip.open('/workspaces/kprog-raw/aframe178/post-HZ4h1r/full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=re.match(r'^(?:from \d+ to )?7559: (.*)',line)
  if not m or m[1].lstrip().startswith('(') or 'fp-' not in m[1]:continue
  s=re.sub(r'(ref_id|ref_obj_id|id|refs)=\d+',r'\1=#',m[1].strip());fields=list(tokens.finditer(s));rows.append({x[1]:s[x.end():fields[i+1].start() if i+1<len(fields) else len(s)].strip() for i,x in enumerate(fields)})
original={tuple(sorted(r.items())) for r in rows};projected=set()
for row in rows:
 row=dict(row)
 for k,mask in [('fp-160',~(15<<28)),('fp-168',~(15<<8))]:row[k]=hex(int(row[k],0)&mask)
 projected.add(tuple(sorted(row.items())))
out=dict(B=7559,P='0x133c',complete_records=len(rows),before_observed_classes=len(original),projected_classes_after_two_dead_tag_nibbles=len(projected),projection_only=True,after_observed_classes=None,dead_tag_fields={'fp-160':dict(slot=15,nibble=7),'fp-168':dict(slot=2,nibble=2)},rows=rows)
(R/'entry-projection.json').write_text(json.dumps(out,indent=2)+'\n');print('records',len(rows),'classes',len(original),'projected',len(projected))
