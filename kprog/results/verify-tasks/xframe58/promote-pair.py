from pathlib import Path
import sys,re,time,json,subprocess,resource,struct
from elftools.elf.elffile import ELFFile
req,cell=sys.argv[1:];R=Path('/workspaces/kprog-raw/xframe58');D=R/(req+'-pair');D.mkdir(exist_ok=True);S=Path('/var/tmp/kprog-tmp/xframe58')/(req+'-pair');S.mkdir(parents=True,exist_ok=True);W=Path('/var/tmp/kprog-worktrees/kprog-xframe58')
start=time.monotonic();input=Path(f'/var/tmp/kprog-tmp/xframe57/{req}/trusted_x86.bpf.packed.mir')
rows=[];inside=False
for line in input.open():
 if line.startswith('--- |'):inside=True;continue
 if inside and not line.startswith('  '):break
 if inside:rows.append(line[2:])
text=''.join(rows);pattern=re.compile(r'\b(load|store) volatile (ptr(?: [^,\n]+)?), ptr %'+cell+r'(?=,)')
text,n=pattern.subn(r'\1 \2, ptr %'+cell,text)
(S/'one.ll').write_text(text)
record=dict(request=req,cell='%'+cell,source=str(input),experiment='Promote one private pointer cell to captured SSA values; scalar-replace private tag storage alongside the pointer cell',accesses_normalized=n,commands=[])
def command(args):
 record['commands'].append(list(map(str,args)))
 with (D/'compile.log').open('a') as log:subprocess.run(args,stdin=subprocess.DEVNULL,stdout=log,stderr=log,check=True)
try:
 command(['opt-18','-passes=sroa,mem2reg',str(S/'one.ll'),'-o',str(S/'one.bc')])
 command(['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-stop-before=prologepilog',str(S/'one.bc'),'-o',str(S/'one.before.mir')])
 command(['python3',str(W/'kprog/verifier_shaping.py'),str(S/'one.before.mir'),str(S/'one.packed.mir')])
 command(['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-filetype=obj',str(S/'one.packed.mir'),'-o',str(D/'trusted_x86.bpf.o')])
 # Same r10-relative frame rule as xframe54/measure.py; this input has one function and no local calls.
 functions=[];local_calls=0
 with (D/'trusted_x86.bpf.o').open('rb') as f:
  elf=ELFFile(f)
  for sec in elf.iter_sections():
   if not sec['sh_flags']&4 or not sec['sh_size']:continue
   data=sec.data();frame=0
   for pos in range(0,len(data),8):
    op,regs,off,imm=struct.unpack_from('<BBhi',data,pos)
    if op==0x85 and regs>>4==1:local_calls+=1
    if op&7 in (1,2,3) and op&0xe0==0x60 and (regs>>4 if op&7==1 else regs&15)==10 and off<0:frame=max(frame,-off)
   functions.append(dict(section=sec.name,frame=frame,rounded=(frame+31)//32*32))
  record.update(functions=functions,local_calls=local_calls)
 old=Path('/workspaces/kprog-raw/xframe57/baseline-recovery')/req/'trusted_x86.bpf.o'
 p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',str(old),str(D/'trusted_x86.bpf.o')],stdin=subprocess.DEVNULL,capture_output=True,text=True);(D/'bsame.txt').write_text(p.stdout+p.stderr);record.update(status='complete',comparison=p.stdout.strip(),comparison_exit=p.returncode)
except Exception as e:record.update(status='error',error=str(e))
record['seconds']=round(time.monotonic()-start,2);(D/'measurement.json').write_text(json.dumps(record,indent=2));print(req,record['status'],record.get('functions'),record['seconds'],flush=True)
