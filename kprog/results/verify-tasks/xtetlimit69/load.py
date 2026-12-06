from pathlib import Path
import hashlib,json,subprocess,sys,struct,math
from elftools.elf.elffile import ELFFile
sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools')
import vindex
R=Path('/workspaces/kprog-raw/xtetlimit69');W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit69');row=(R/'requests.tsv').read_text().splitlines()[0].split('\t');key=row[0]+'-'+row[2];G=R/'gen'/key;B=G/'trusted_x86.bpf.o'
if not B.exists():raise SystemExit('generation has not produced B')
old=Path('/workspaces/kprog-raw/xtetlimit68/gen')/key/'trusted_x86.bpf.o'
p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',str(old),str(B)],capture_output=True,text=True);(R/'comparison.txt').write_text(p.stdout+p.stderr)
if p.returncode not in (0, 1):raise SystemExit('comparison error: '+p.stdout+p.stderr)
if 'different' not in p.stdout:raise SystemExit('unchanged B; retained verdict reused: '+p.stdout)
with B.open('rb') as f:
 e=ELFFile(f);frames={}
 for sec in e.iter_sections():
  if not sec['sh_flags']&4:continue
  d=sec.data();depth=0
  for i in range(0,len(d),8):
   op,regs,off,imm=struct.unpack_from('<BBhi',d,i);dst=regs&15;src=regs>>4
   if (op&7 in (1,2,3)) and ((src==10 and op&7==1) or (dst==10 and op&7 in (2,3))):depth=max(depth,-off)
   if op==0xbf and src==10 and i+16<=len(d):
    op2,r2,o2,im2=struct.unpack_from('<BBhi',d,i+8)
    if op2==0x07 and r2&15==dst:depth=max(depth,-im2)
  frames[sec.name]=depth
 (R/'frames.json').write_text(json.dumps(dict(section_stack_bytes=frames,rounded_section_sum=sum((n+31)//32*32 for n in frames.values())),indent=2))
if sum((n+31)//32*32 for n in frames.values())>512:
 (R/'frame-stop.json').write_text(json.dumps(dict(status='frame exceeds 512 bytes',frames=frames,loads=0)))
 raise SystemExit('frame exceeds 512 bytes; no load')
if __import__('os').environ.get('CHECK_ONLY') == '1':
 print(json.dumps(dict(comparison=(R/'comparison.txt').read_text().strip(),frames=frames)))
 raise SystemExit(0)
shapes=json.loads((Path('/workspaces/kprog-raw/sregen1/inner-x86')/(key+'.json')).read_text());binary=Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b');ctx=vindex.request_context(row,json.loads((G/'artifacts.json').read_text()),hashlib.sha256(binary.read_bytes()).hexdigest(),shapes);C=R/'context.json';C.write_text(json.dumps(ctx,indent=2))
q=subprocess.run(['python3',vindex.__file__,'lookup',str(B),str(C)],capture_output=True,text=True);(R/'lookup.json').write_text(q.stdout+q.stderr)
p=subprocess.run(['python3',vindex.__file__,'claim',str(B),str(C),'xtetlimit69'],capture_output=True,text=True);(R/'claim.json').write_text(p.stdout+p.stderr)
if p.returncode!=1:
 (R/'skip.json').write_text(json.dumps(dict(claim_exit=p.returncode,detail=p.stdout)))
 raise SystemExit(0 if p.returncode in (0,3) else 2)
verify_repo=Path('/workspaces/repository')
verify_identity={'source_commit':json.loads((G/'gen.json').read_text())['source_commit'],'guest_verify_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=verify_repo,text=True).strip(),'guest_files_sha256':{n:hashlib.sha256((verify_repo/n).read_bytes()).hexdigest() for n in ['kprog/verify/verify_guest.py','kprog/verify/inner_shapes.py']},'launcher_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=W,text=True).strip()}
(R/'verify-identity.json').write_text(json.dumps(verify_identity,indent=2)+'\n')
args=['bash',str(W/'kprog/verify/run_guest.sh'),'1',str(R/'gen'),str(R/'load')]
import os
env=dict(os.environ,REQ=str(R/'requests.tsv'),INNER='/workspaces/kprog-raw/sregen1/inner-x86',CPUS='8-11')
p=subprocess.run(args,env=env,stdin=subprocess.DEVNULL,stdout=(R/'guest.log').open('w'),stderr=subprocess.STDOUT);(R/'guest.exit').write_text(str(p.returncode)+'\n')
rec=json.loads((R/'load'/(key+'.json')).read_text());log=R/'load'/(key+'.log.gz')
if rec['status'] not in ('accepted','refused'):raise SystemExit('load ended without verdict: '+str(rec))
p=subprocess.run(['python3',vindex.__file__,'add',str(B),str(C),rec['status'],str(log),'xtetlimit69'],capture_output=True,text=True);(R/'add.json').write_text(p.stdout+p.stderr);p.check_returncode()
(R/'verdict.json').write_text(json.dumps(rec,indent=2));print(rec['status'])
