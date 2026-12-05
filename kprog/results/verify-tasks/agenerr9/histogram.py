from pathlib import Path
from collections import Counter,defaultdict
import re,gzip,json,csv
out=Path('/workspaces/repository/kprog/results/verify-tasks/agenerr9')
insn=re.compile(r'^(\d+): \([0-9a-f]{2}\)')
edge=re.compile(r'^from (\d+) to (\d+)(.*)')
summary={}; cached={}
for task in ('agenerr5','agenerr6','agenerr7','agenerr8'):
 records=json.loads(Path(f'/workspaces/kprog-raw/{task}/records.json').read_text())
 for r in records.values():
  p=r['log']; post=r['post']; key=task+'-'+post
  if p in cached:
   summary[key]=dict(cached[p], reused_log=True,source_commit=r['source_commit']);continue
  counts=Counter();edges=Counter();samples=defaultdict(list);text_by_idx={};tail=[];nlines=nbytes=0;first=[]
  with gzip.open(p,'rt',errors='replace') as f:
   for line in f:
    nlines+=1;nbytes+=len(line.encode());tail=(tail+[line.rstrip()])[-9:]
    if len(first)<15:first.append(line.rstrip())
    m=insn.match(line)
    if m:
     idx=int(m[1]);counts[idx]+=1;text_by_idx[idx]=line.strip()
     if len(samples[idx])<4:samples[idx].append(line.strip())
    m=edge.match(line)
    if m: edges[int(m[1]),int(m[2])]+=1
  top=counts.most_common(12);tops={str(i):{'printed':c,'samples':samples[i],'incoming_edges':[{'from':a,'count':v} for (a,b),v in edges.most_common() if b==i][:12]} for i,c in top}
  s={'log':p,'source_commit':r['source_commit'],'B':r['B'],'lines':nlines,'uncompressed_bytes':nbytes,'printed_instructions':sum(counts.values()),'unique_printed_indices':len(counts),'from_lines':sum(edges.values()),'top':tops,'top_edges':[{'from':a,'to':b,'count':v} for (a,b),v in edges.most_common(12)],'tail':tail,'first':first}
  cached[p]=s;summary[key]=s
  with (out/(key+'-instructions.tsv')).open('w') as f:
   f.write('B_index\tprinted_count\n');f.writelines(f'{i}\t{c}\n' for i,c in sorted(counts.items()))
  with (out/(key+'-edges.tsv')).open('w') as f:
   f.write('from\tto\tprinted_count\n');f.writelines(f'{a}\t{b}\t{c}\n' for (a,b),c in sorted(edges.items()))
  print(key,'printed',sum(counts.values()),'unique',len(counts),'from',sum(edges.values()),'top',top[:3])
(out/'histogram.json').write_text(json.dumps(summary,indent=2)+'\n')
