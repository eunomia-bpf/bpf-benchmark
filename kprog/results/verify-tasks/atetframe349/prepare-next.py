from pathlib import Path
import json,subprocess,struct,hashlib,tarfile,io,sys
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe349');W=Path('/var/tmp/kprog-worktrees/kprog-atetframe349');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
sys.path.insert(0,str(T));from vindex import request_context
row=(R/'requests.tsv').read_text().rstrip('\n').split('\t');key=row[0]+'-'+row[2];g=R/'gen'/key;obj=g/'trusted_arm64.bpf.o';art=json.loads((g/'artifacts.json').read_text());gen=json.loads((g/'gen.json').read_text())
functions=[]
with obj.open('rb') as f:
 e=ELFFile(f)
 for symbol in e.get_section_by_name('.symtab').iter_symbols():
  if symbol['st_info']['type']!='STT_FUNC' or not isinstance(symbol['st_shndx'],int):continue
  sec=e.get_section(symbol['st_shndx']);start=symbol['st_value'];ins=list(struct.iter_unpack('<BBhi',sec.data()[start:start+symbol['st_size']]))
  offsets=[off for op,reg,off,imm in ins if (op&7 in (2,3) and reg&15==10) or (op&7==1 and reg>>4==10)]
  offsets += [ins[n+1][3] for n,(op,reg,off,imm) in enumerate(ins[:-1]) if op==191 and reg>>4==10 and ins[n+1][0]==7 and ins[n+1][1]==reg&15]
  depth=-min(offsets,default=0);functions.append(dict(name=symbol.name,frame=depth,rounded=(depth+31)//32*32))
frame=dict(functions=functions,rounded_call_chain=sum(x['rounded'] for x in functions));(R/'next-frame-chain.json').write_text(json.dumps(frame,indent=2)+'\n')
if frame['rounded_call_chain']>512:
 (R/'next-decision.json').write_text(json.dumps(dict(state='frame exceeds 512 B; unloaded',generation=gen,frame=frame))+'\n');sys.exit(0)
comp=subprocess.run(['python3',str(T/'bsame.py'),'/workspaces/kprog-raw/atetframe347/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/trusted_arm64.bpf.o',str(obj)],stdin=subprocess.DEVNULL,capture_output=True,text=True);(R/'next.bsame.txt').write_text(comp.stdout)
inner=Path('/workspaces/kprog-raw/verify-arm64-20261202/inner')/(key+'.json');verify=Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b');vh=hashlib.sha256(verify.read_bytes()).hexdigest();ctx=request_context(row,art,vh,json.loads(inner.read_text()));cp=R/'next.context.json';cp.write_text(json.dumps(ctx,indent=2)+'\n')
if not comp.stdout.startswith(('same ','different:')):raise RuntimeError('comparison failed: '+comp.stderr)
same=comp.stdout.startswith('same ');args=['python3',str(T/'vindex.py'),'lookup' if same else 'claim',str(obj),str(cp)]+([] if same else ['atetframe349'])
p=subprocess.run(args,stdin=subprocess.DEVNULL,capture_output=True,text=True);(R/'next.claim.json').write_text(p.stdout);(R/'next.claim.stderr').write_text(p.stderr);(R/'next.claim.rc').write_text(str(p.returncode)+'\n')
decision=dict(state='same retained B' if same else {0:'retained',1:'reserved',2:'index error',3:'busy'}.get(p.returncode,'error'),comparison=comp.stdout.strip(),claim_exit=p.returncode,generation=gen,frame=frame,index=json.loads(p.stdout) if p.stdout else None)
(R/'next-decision.json').write_text(json.dumps(decision,indent=2)+'\n')
if p.returncode==2:raise RuntimeError('index error: '+p.stderr)
if same or p.returncode!=1:sys.exit(0)
phase='atetframe349-001';files={}
def add(p,name=None):
 p=Path(p);files[name or str(p.relative_to('/workspaces'))]=(p.read_bytes(),493 if p.name=='verify-b' else 420)
for name in ['gen.json','trusted_arm64.bpf.o','trusted_arm64.proof.o']:add(g/name)
art.update(native_object=row[4],native_proof_object=str(g/'trusted_arm64.proof.o'),simulator_object=str(obj));files[str((g/'artifacts.json').relative_to('/workspaces'))]=(json.dumps(art,indent=2).encode()+b'\n',420)
for path in row[4:6]:add(path)
add(inner);req=R/(phase+'.tsv');req.write_text('\t'.join(row)+'\n');add(req);add(W/'kprog/verify/verify_guest.py','repository/kprog/verify/verify_guest.py');add(verify)
ident=dict(phase=phase,keys=[key],files={n:hashlib.sha256(data).hexdigest() for n,(data,mode) in files.items()});ip=R/(phase+'-identity.json');ip.write_text(json.dumps(ident,indent=2)+'\n');add(ip)
with tarfile.open(R/(phase+'-input.tar.gz'),'w:gz') as t:
 for name,(data,mode) in files.items():
  m=tarfile.TarInfo(name);m.size=len(data);m.mode=mode;t.addfile(m,io.BytesIO(data))
(R/'next.jobs.json').write_text(json.dumps([dict(phase=phase,keys=[key],host=1)])+'\n')
print(json.dumps({'decision':'reserved','rounded_chain':frame['rounded_call_chain'],'comparison':comp.stdout.strip()}))
