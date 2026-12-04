import pathlib,json,subprocess,struct,csv,gzip,collections,re
from elftools.elf.elffile import ELFFile
R=pathlib.Path('/workspaces/kprog-raw/xframetr')
T='/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py'
rows=[];excerpts=[]
for p in sorted((R/'decisions').glob('*.json')):
 d=json.loads(p.read_text())
 if d['status']!='refused':continue
 summary=subprocess.check_output(['python3',T,d['verifier_log']],text=True,stdin=subprocess.DEVNULL).strip()
 _,_,bi,error,processed,stack=summary.split('\t')
 print(d['post'],summary,flush=True)
 index=int(bi[1:]);obj=d['B']
 with open(obj,'rb') as f:
  elf=ELFFile(f);sections=[s for s in elf.iter_sections() if s['sh_flags']&4 and s['sh_size']]
  assert len(sections)==1,[(s.name,s['sh_size']) for s in sections]
  sec=sections[0];data=sec.data();assert index*8<len(data)
  op,regs,off,imm=struct.unpack_from('<BBhi',data,index*8)
  direct=[]
  for i in range(0,len(data),8):
   o,r,offset,value=struct.unpack_from('<BBhi',data,i)
   if (o&7) in (1,2,3) and (o&0xe0)==0x60 and ((r>>4)==10 if (o&7)==1 else (r&15)==10):
    direct.append((i//8,offset,o))
  deepest=min([v[1] for v in direct],default=0)
  writes=sum(1 for _,offset,o in direct if offset < -512 and (o&7) in (2,3))
  reads=sum(1 for _,offset,o in direct if offset < -512 and (o&7)==1)
  current=f'op=0x{op:02x} dst={regs&15} src={regs>>4} offset={off} immediate={imm}'
  if error.startswith('invalid write to stack'):
   assert (op&7) in (2,3) and (regs&15)==10 and off < -512,(d['post'],current,error)
   cause=('entry zero initialization is stored below the 512-byte frame' if index==1 else 'compiled private storage/spill is stored below the 512-byte frame')
  elif 'modified ctx ptr' in error:cause='ctx pointer has constant displacement before the dereference; first refusal is context access'
  elif error.startswith('BPF program is too large'):cause='checker exploration reached its processed-instruction limit; first refusal is analysis complexity'
  elif 'invalid mem access' in error:cause='dereference operand is scalar in the refusing register state; first refusal is pointer typing'
  else:cause='first refusal recorded in local checker excerpt'
 rows.append(dict(post=d['post'],B=obj,source_commit=d['generation']['source_commit'],first_error=error,B_index=bi,processed=processed,stack=stack,deepest_direct_R10_offset=deepest,direct_writes_below_minus512=writes,direct_reads_below_minus512=reads,instruction=current,cause=cause))
 q=collections.deque(maxlen=32)
 with gzip.open(d['verifier_log'],'rt') as f:
  for line in f:
   q.append(line)
   if error in line:break
 excerpt=d['post']+'\n'+summary+'\n'+cause+'\n'+''.join(q)
 cmd=['llvm-objdump-18','-d','-l',f'--start-address={max(0,index-3)*8}',f'--stop-address={(index+2)*8}',obj]
 out=subprocess.run(cmd,capture_output=True,text=True,stdin=subprocess.DEVNULL,check=True).stdout
 excerpt+='\nObject instruction and debug location:\n'+out
 excerpts.append(excerpt)
fields=['post','B','source_commit','first_error','B_index','processed','stack','deepest_direct_R10_offset','direct_writes_below_minus512','direct_reads_below_minus512','instruction','cause']
with (R/'frame-causes.tsv').open('w') as f:
 w=csv.DictWriter(f,fields,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
(R/'frame-causes-excerpts.txt').write_text('\n'.join(excerpts))
print('refused causes',len(rows))
