"""Map physical spill offsets to final machine storage and source annotations."""
import json,re,subprocess
from pathlib import Path
R=Path('/workspaces/kprog-raw/xframe160');S=Path('/var/tmp/kprog-tmp/xframe160')
p=next(S.glob('generation/*/generated/trusted_x86.bpf.packed.mir'))
with (R/'frame.log').open('w') as log:
 subprocess.run(['taskset','-c','16-19','llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-stop-after=prologepilog',str(p),'-o',str(S/'frame.mir')],stdin=subprocess.DEVNULL,stdout=log,stderr=log,check=True)
old=p.read_text();new=(S/'frame.mir').read_text()
def decls(s):
 a=s[s.index('\nstack:'):s.index('\ncallSites:')]
 return re.findall(r'- \{.*?\}',a,re.S)
orig=decls(old);final=decls(new);assert len(orig)==len(final)
body=old.split('body:             |',1)[1].splitlines();nodes=dict(re.findall(r'^  !(\d+) = (.*)$',old,re.M))
record={}
for i,(a,b) in enumerate(zip(orig,final)):
 off=int(re.search(r'offset: (-?\d+)',b)[1])
 if off not in (-344,-352,-384):continue
 slot=int(re.search(r'id: (\d+)',a)[1]);hits=[];block=None
 for index,l in enumerate(body):
  m=re.match(r'  bb\.(\d+)',l)
  if m:block=int(m[1])
  if not re.search(r'%stack\.'+str(slot)+r'(?!\d)',l):continue
  d=re.search(r'debug-location !(\d+)',l);node=nodes.get(d[1],'') if d else ''
  hits.append(dict(body_line=index,block=block,instruction=l.strip(),debug_node=node,context=[x.strip() for x in body[max(0,index-4):index+5]]))
 record[str(off)]=dict(original_declaration=a,final_declaration=b,slot=slot,accesses=hits)
(R/'final-spill-mapping.json').write_text(json.dumps(record,indent=2)+'\n')
for k,v in record.items():print('fp'+k,'slot',v['slot'],'accesses',len(v['accesses']),'spill-slot','type: spill-slot' in v['final_declaration'])
