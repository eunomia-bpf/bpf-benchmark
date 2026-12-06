from pathlib import Path
import json,re,bisect,hashlib
R=Path('/workspaces/kprog-raw/arange103')
p=Path('/var/tmp/kprog-tmp/arange103/post-3JT6pR.c');lines=p.read_text().splitlines();m=json.loads((R/'btf-map.json').read_text())
labels=[]
for i,s in enumerate(lines,1):
 a=re.match(r'\s*arm64_l_([0-9a-f]+)(?:_inline)?\s*:',s)
 if a:labels.append((i,'0x'+a[1]))
for section,rows in m['sections'].items():
 for row in rows:
  i=row['line'];j=bisect.bisect_right([x[0] for x in labels],i)-1
  row['source_line_matches']=0<i<=len(lines) and lines[i-1].strip()==row['source'].strip()
  if row['source_line_matches'] and j>=0:
   row['preceding_native_label']=labels[j][1]
   row['preceding_label_line']=labels[j][0]
m['rendered_source_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
m['render_source_commit']='640d5a6fc3';m['B_source_commit']='84721d3666'
(R/'btf-map.json').write_text(json.dumps(m,indent=2)+'\n')
print('Mapped native labels for',sum('preceding_native_label' in r for rows in m['sections'].values() for r in rows),'source records')
