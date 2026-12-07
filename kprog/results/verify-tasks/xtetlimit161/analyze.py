"""Summarize completed representative outputs without loading bytecode."""
import json,re,subprocess
from pathlib import Path
RAW=Path('/workspaces/kprog-raw/xtetlimit161')
TOOLS=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
assert (RAW/'pipeline.exit').exists(), 'pipeline still running'
source=Path('/var/tmp/kprog-tmp/xtetlimit161/render.c').read_text().splitlines()
pcs={};pc=None
for n,s in enumerate(source,1):
 m=re.search(r'/\* 0x([0-9a-f]+):',s)
 if m: pc='0x'+m[1]
 pcs[n]=pc
results=[]
for row in (RAW/'pair-requests.tsv').read_text().splitlines():
 row=row.split('\t');short=row[2];key=row[0]+'-'+short
 rec=json.loads((RAW/('candidate2-load-results-'+short+'.json')).read_text())[0]
 obj=RAW/'candidate2-gen'/key/'trusted_x86.bpf.o'
 if rec['status']=='busy':
  call=subprocess.run(['python3',str(TOOLS/'vindex.py'),'lookup',str(obj),str(RAW/(short+'-context2.json'))],capture_output=True,text=True,stdin=subprocess.DEVNULL,check=True)
  lookup=json.loads(call.stdout);(RAW/(short+'-final-lookup.json')).write_text(call.stdout)
  if lookup.get('match'):rec.update(status=lookup['verdict'],action='retained',log=lookup['log'])
 if rec.get('log'):
  p=subprocess.run(['python3',str(TOOLS/'vlog.py'),rec['log']],capture_output=True,text=True,stdin=subprocess.DEVNULL,check=True)
  (RAW/(short+'-summary.txt')).write_text(p.stdout);rec['summary']=p.stdout.strip()
  refusal=re.search(r'\tB(\d+)\t',p.stdout)
  if refusal:
   b=refusal[1];listing=subprocess.check_output(['llvm-objdump-18','-dl',str(obj)],text=True,stdin=subprocess.DEVNULL)
   (RAW/(short+'-object-lines.txt')).write_text(listing);line=None
   for s in listing.splitlines():
    m=re.search(r'trusted_x86.bpf.c:(\d+)',s)
    if m:line=int(m[1])
    if re.match(r'\s*'+b+':',s):rec.update(first_refusal_B=int(b),first_refusal_P=pcs.get(line),source_line=line);break
 results.append(rec)
(RAW/'outcome.json').write_text(json.dumps(results,indent=2)+'\n')
for row in results:print(json.dumps(row))
