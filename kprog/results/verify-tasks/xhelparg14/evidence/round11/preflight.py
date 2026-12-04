from pathlib import Path
import subprocess,re,json,hashlib,sys
r=Path('/workspaces/kprog-raw/xhelparg14'); batch=r/'round11';tmp=Path('/var/tmp/kprog-tmp/xhelparg14/round11');sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools');import vindex
rows=[l.split('\t') for l in (r/'round11/requests.tsv').read_text().splitlines()]
subprocess.run(['python3','/var/tmp/kprog-worktrees/kprog-xhelparg14/kprog/verify/inner_shapes.py',str(r/'round11/requests.tsv'),str(batch/'inner')],check=True,stdin=subprocess.DEVNULL)
sha=hashlib.sha256(Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b').read_bytes()).hexdigest();out=[];load=[]
comparisons={x['post']:x for x in json.load(open(r/'round11-comparisons.json'))}
for row in rows:
 key=row[0]+'-'+row[2];obj=batch/'gen'/key/'trusted_x86.bpf.o';source=tmp/key/'generated/trusted_x86.bpf.packed.mir'
 text=source.read_text();records=[]
 for document in text.split('\n---\n'):
  if 'body:             |' not in document:continue
  head=document.split('body:             |',1)[0];name=re.search(r'^name:\s+(.*)',head,re.M)[1]
  slots=re.findall(r'  - \{ id: (\d+),[^\n]*type: ([^,]+),[^\n]*size: (\d+), alignment: (\d+),',head)
  records.append(dict(function=name,objects=len(slots),bytes=sum(int(x[2]) for x in slots),slots=slots))
 dis=subprocess.check_output(['llvm-objdump-18','-d',str(obj)],text=True,stdin=subprocess.DEVNULL)
 offsets=[]
 for d in dis.split('Disassembly of section ')[1:]:
  values=[int(x,0) for x in re.findall(r'r10\s*-\s*(0x[0-9a-f]+|[0-9]+)',d)]
  if values:offsets.append(dict(section=d.splitlines()[0],max_stack_offset=max(values)))
 fits=all(x['max_stack_offset']<=512 for x in offsets)
 shape=batch/'inner'/(key+'.json');ctx=vindex.request_context(row,json.load(open(obj.parent/'artifacts.json')),sha,json.load(open(shape)) if shape.exists() else {})
 contexts=batch/'contexts';contexts.mkdir(exist_ok=True);cpath=contexts/(key+'.json');cpath.write_text(json.dumps(ctx,indent=2)+'\n')
 cp=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','lookup',str(obj),str(cpath)],text=True,capture_output=True,stdin=subprocess.DEVNULL)
 if cp.returncode not in (0,1):raise RuntimeError(cp.stderr)
 rec=dict(post=row[2],app=row[1],object=str(obj),mir=str(source),frames=records,offsets=offsets,within_512=fits,retained=comparisons[row[2]]['retained_match'],index=json.loads(cp.stdout),context=str(cpath))
 if cp.returncode==1 and rec['retained'] is None and fits:load.append('\t'.join(row))
 out.append(rec);print(row[2],'stack',offsets,'reuse',bool(rec['retained']),'index',cp.returncode,'eligible',fits,flush=True)
(batch/'preflight.json').write_text(json.dumps(out,indent=2)+'\n');(batch/'load.tsv').write_text('\n'.join(load)+ ('\n' if load else ''))
