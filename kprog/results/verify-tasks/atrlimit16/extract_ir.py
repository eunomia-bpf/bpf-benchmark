from pathlib import Path
import re,json
D=Path('/var/tmp/kprog-tmp/atrlimit16')
R=Path('/workspaces/kprog-raw/atrlimit16')
for post in ['BYpc61','JKA8lH']:
 p=D/('post-'+post+'-contract.ll')
 if not p.exists():continue
 lines=p.read_text().splitlines()
 markers=[i for i,l in enumerate(lines) if 'copy_contract_5018' in l]
 assert len(markers)==1,len(markers)
 i=markers[0]
 defs={m[1]:(n,l) for n,l in enumerate(lines) if (m:=re.match(r'  (%[^ ]+) = ',l))}
 needed=set(re.findall(r'%[-\w.$]+',lines[i]))
 selected=set(range(max(0,i-20),min(len(lines),i+15)))
 for depth in range(2):
  more=set()
  for v in needed:
   if v in defs:
    n,l=defs[v];selected.update(range(max(0,n-2),min(len(lines),n+3)));more.update(re.findall(r'%[-\w.$]+',l))
  needed=more
 with (R/('post-'+post+'-contract-ir.txt')).open('w') as f:
  prev=-2
  for n in sorted(selected):
   if n!=prev+1:f.write('...\n')
   f.write(f'{n+1}: {lines[n]}\n');prev=n
 print(post,lines[i])
