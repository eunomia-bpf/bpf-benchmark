import collections,gzip,json,re
from pathlib import Path
R=Path('/workspaces/kprog-raw/xlimit10'); key='x86_kvm_corpus_20261201_143829_608812-post-g3rXmG'
all_results=[]
for task in ['xlimit6','xlimit8','xlimit9']:
 p=Path('/workspaces/kprog-raw')/task/'verdicts'/(key+'.log.gz')
 insns=collections.Counter();edges=collections.Counter();bins=collections.Counter();stats=[];last=[];lines=0
 with gzip.open(p,'rt',errors='replace') as f:
  for line in f:
   lines+=1
   m=re.match(r'^\s*(\d+):\s*\([0-9a-f]{2}\)',line)
   if m:
    b=int(m[1]);insns[b]+=1;bins[b//1024*1024]+=1;last.append(line.strip());last=last[-20:]
   m=re.search(r'\bfrom (\d+) to (\d+)\b',line)
   if m:edges[(int(m[1]),int(m[2]))]+=1
   if 'processed ' in line or 'stack depth' in line or 'too large' in line or 'limit' in line:stats.append(line.strip())
 visits=sum(insns.values());repeat={str(i):n for i,n in insns.items() if n>1}
 result=dict(task=task,log=str(p),lines=lines,instruction_prints=visits,distinct_indices=len(insns),max_print_frequency=max(insns.values(),default=0),repeat_indices=repeat,printed_frequency=dict(collections.Counter(insns.values())),jump_prints=sum(edges.values()),distinct_jump_pairs=len(edges),top_instructions=insns.most_common(20),top_edges=[dict(source=a,target=b,count=n) for (a,b),n in edges.most_common(20)],top_bins=bins.most_common(8),stats=stats[-5:],terminal_context=last)
 (R/(task+'-histogram.json')).write_text(json.dumps(result,indent=2))
 with (R/(task+'-instruction-frequency.tsv')).open('w') as f:
  f.write('B\tprinted_count\n');f.writelines(f'{i}\t{n}\n' for i,n in sorted(insns.items()))
 with (R/(task+'-jump-frequency.tsv')).open('w') as f:
  f.write('from_B\tto_B\tprinted_count\n');f.writelines(f'{a}\t{b}\t{n}\n' for (a,b),n in edges.most_common())
 all_results.append(result)
 print(task,'lines',lines,'instructions',visits,'distinct',len(insns),'max',result['max_print_frequency'],'jump prints',result['jump_prints'],'jump pairs',len(edges),'top',result['top_instructions'][:3],result['top_edges'][:3])
(R/'histogram-summary.json').write_text(json.dumps(all_results,indent=2))
