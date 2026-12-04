from pathlib import Path
import sys,json,subprocess,re,csv
W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper');R=Path('/workspaces/kprog-raw/copyhelper/round4')
sys.path[:0]=[str(W/'kprog'),str(W/'kprog/arm64/micro-prog')]
import generate_micro_sim_proofs as isa
rows=[l.split('\t') for l in (R/'all-requests.tsv').read_text().splitlines()]
records=[];(R/'native-copy-windows').mkdir(exist_ok=True)
for row in rows:
 p=subprocess.run(['aarch64-linux-gnu-objdump','-dr','--disassemble='+row[3],row[4]],stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True)
 insns=isa.parse_flat_instructions(p.stdout);by={i.addr:n for n,i in enumerate(insns)};loops=[];windows=[]
 for n,back in enumerate(insns):
  if back.mnemonic not in {'b.ne','b.eq','b.lo','b.lt','b.le','b.hi','b.hs','b.ls','cbnz'}:continue
  try:target=isa.branch_target(back.operands[-1])
  except (ValueError,IndexError):continue
  if target not in by or not 0<n-by[target]<=32:continue
  start=by[target];body=insns[start:n+1]
  loads=[i for i in body if i.mnemonic=='ldrb'];stores=[i for i in body if i.mnemonic=='strb']
  if len(loads)!=1 or len(stores)!=1 or len(body)>12 or any(i.mnemonic=='bl' for i in body):continue
  if loads[0].operands[1].count(',')!=1 or stores[0].operands[1].count(',')!=1:continue
  if loads[0].operands[1].split(',')[1]!=stores[0].operands[1].split(',')[1]:continue
  if not loads and not any(i.operands[0]=='wzr' for i in stores):continue
  source=loads[0].operands[1] if loads else 'zero'
  source_base=source.lstrip('[').split(',')[0].rstrip(']') if loads else ''
  guards=[i for i in insns[max(0,start-24):start] if i.mnemonic in {'tbz','tbnz'} and i.operands[0]==source_base and i.operands[1] in {'#63','#0x3f'}]
  zero_test=any(i.mnemonic in {'tst','cmp','cbz','cbnz'} and loads and i.operands[0]==loads[0].operands[0] for i in body)
  if not loads:kind='zero-fill'
  elif source_base=='sp':kind='stack'
  elif guards:kind='kernel-sign-guarded'
  else:kind='unproven-address'
  counters=[i.raw for i in body if i.mnemonic in {'add','sub','cmp','subs'}]
  stop='first-zero-or-count' if zero_test else 'count-or-native-branch'
  increments=[i for i in body if i.mnemonic=='add' and len(i.operands)==3 and i.operands[2] in {'#0x1','#1'}]
  counter=increments[0].operands[1] if increments else ''
  compare=next((i for i in body if i.mnemonic=='cmp' and counter in i.operands),None)
  bound=next((v for v in compare.operands if v!=counter),'') if compare else ''
  returned=[i.raw for i in insns[n+1:n+4] if i.mnemonic=='mov']
  loop=dict(counter=counter,bound=bound,returned_count_moves=returned,last_byte=loads[0].operands[0],source_memory_proof='kernel-address sign branch; no independent stack or map-value nofault proof',start=f'0x{target:x}',back=f'0x{back.addr:x}',source=source,source_kind=kind,guard=[i.raw for i in guards],stop=stop,count_instructions=counters,destination=[i.operands[1] for i in stores])
  loops.append(loop)
  windows.append(json.dumps(loop,sort_keys=True)+'\n'+'\n'.join(f'{i.addr:x}: {i.raw}' for i in insns[max(0,start-8):n+3]))
 calls=[dict(pc=f'0x{i.addr:x}',instruction=i.raw) for i in insns if i.mnemonic=='bl' and any(x in i.raw for x in ['memset','probe_read_user','probe_read_kernel'])]
 records.append(dict(post=row[2],app=row[1],native_object=row[4],loops=loops,calls=calls))
 (R/'native-copy-windows'/(row[2]+'.txt')).write_text('\n\n'.join(windows)+'\n')
 print(row[2],row[1],'loops',len(loops),dict(__import__('collections').Counter(x['source_kind'] for x in loops)))
(R/'copy-loop-classification.json').write_text(json.dumps(records,indent=2)+'\n')
