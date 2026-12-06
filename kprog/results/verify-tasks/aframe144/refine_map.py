from pathlib import Path
import json,re,collections,bisect
R=Path('/workspaces/kprog-raw/aframe144');source=Path('/var/tmp/kprog-tmp/aframe144/post-TNNfTY.c').read_text().splitlines();data=json.loads((R/'B-source-map.json').read_text());anchors=[];P=None
for line in source:
 m=re.search(r'/\* (0x[0-9a-f]+):',line)
 if m:P=m[1]
 anchors.append(P)
count=0
for row in data['rows']:
 n=row['line']
 if n and n<=len(source) and row['file'].endswith('.c') and source[n-1]==row['text']:
  row.update(P=anchors[n-1],method='exact BTF source statement and reconstructed native comment');count+=1
(R/'B-source-map-initial.json').write_text((R/'B-source-map.json').read_text());(R/'B-source-map.json').write_text(json.dumps(data,indent=2)+'\n')
print('Direct source matches',count,'native locations',sum(x['P'] is not None for x in data['rows']))
visits=json.loads((R/'instruction-visits.json').read_text());rows=data['rows'];indices=[x['B'] for x in rows]
for P in ['0x2f34','0x2f38','0x35f4']:
 hits=[(int(n),c) for n,c in visits.items() if rows[bisect.bisect_right(indices,int(n))-1]['P']==P];print(P,'visits',sum(c for n,c in hits),'instructions',len(hits))
