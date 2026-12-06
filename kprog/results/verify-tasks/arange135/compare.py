from pathlib import Path
import csv,json,subprocess,sys,struct,hashlib
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/arange135');P=Path('/workspaces/kprog-raw/arange134');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools');sys.path.insert(0,str(T))
from vindex import request_context
index=list(csv.DictReader(open('/workspaces/kprog-raw/coordinator/vindex.tsv'),delimiter='\t'))
binary=Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b');bh=hashlib.sha256(binary.read_bytes()).hexdigest();results=[]
for line in (R/'requests.tsv').read_text().splitlines():
 row=line.split('\t');key=row[0]+'-'+row[2];d=P/'gen'/key;gp=d/'gen.json';x=dict(request=key)
 if not gp.exists():x['status']='generation-running';results.append(x);continue
 g=json.loads(gp.read_text());x.update(status=g['status'],source_commit=g.get('source_commit_end',g.get('source_commit')))
 if g['status']!='generated':x['error']=str(g.get('error_head',''))[:1000];results.append(x);continue
 b=d/'trusted_arm64.bpf.o';prior=max((v for v in index if v['request']==key),key=lambda v:v['time']);x['previous']=dict(B=prior['object'],verdict=prior['verdict'],task=prior['task'])
 def call(name,*args):return subprocess.run(['python3',str(T/name),*map(str,args)],capture_output=True,text=True,stdin=subprocess.DEVNULL)
 available=[v for v in index if v['request']==key and (Path(v['object']).is_file() or Path(v['object']+'.zst').is_file())]
 if available:
  old=max(available,key=lambda v:v['time']);p=call('bsame.py',Path(old['object']),b);assert p.returncode==0,p.stderr;x['comparison']=p.stdout.strip();x['compared_object']=old['object']
 else:
  p=call('bsame.py','--digest',b);assert p.returncode==0,p.stderr;digest=p.stdout.split()[0];x['comparison']=('same' if digest==prior['B_digest'] else 'different: canonical digest');x['comparison_method']='bsame digest versus retained index digest; indexed object absent';x['new_B_digest']=digest
 x['latest_retained_digest']=prior['B_digest']
 sections=[]
 with b.open('rb') as f:
  e=ELFFile(f)
  for sec in e.iter_sections():
   if not sec['sh_flags']&4:continue
   offsets=[];data=sec.data()
   for n in range(0,len(data),8):
    op,regs,off,imm=struct.unpack('<BBhi',data[n:n+8])
    if (op&7==1 and regs>>4==10) or (op&7 in (2,3) and regs&15==10):offsets.append(-off)
   sections.append(dict(section=sec.name,frame=max([0]+offsets),instructions=len(data)//8))
 x['sections']=sections;x['rounded_chain']=sum((s['frame']+31)//32*32 for s in sections);x['frame_fits']=x['rounded_chain']<=512
 ctx0=json.loads(prior['context']);row=row+[str(ctx0['prog_type']),str(ctx0['expected_attach_type']),str(ctx0['attach_btf_id'])];ctx=request_context(row,json.loads((d/'artifacts.json').read_text()),bh,ctx0['inner_shapes'],ctx0['globals']);cp=R/'contexts'/(key+'.json');cp.parent.mkdir(exist_ok=True);cp.write_text(json.dumps(ctx,indent=2)+'\n');x['context']=str(cp)
 p=call('vindex.py','lookup',b,cp);assert p.returncode in (0,1),p.stdout+p.stderr;x['lookup_rc']=p.returncode;x['lookup']=p.stdout.strip();results.append(x)
(R/'candidate-comparison.json').write_text(json.dumps(results,indent=2)+'\n')
for x in results:print(x['request'].rsplit('-',1)[1],x['status'],'frames',[(s['section'],s['frame']) for s in x.get('sections',[])],'chain',x.get('rounded_chain'),'index',x.get('lookup_rc'))
