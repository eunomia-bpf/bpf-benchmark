"""Conservative first native register read across native call and return edges."""
import collections,json,re
from pathlib import Path
R=Path('/workspaces/kprog-raw/xframe166')
x=json.loads(Path('/var/tmp/kprog-tmp/xframe166/native-instructions.json').read_text())
functions={'main':x['main'],**x['functions']}
ins={i['addr']:i for f in functions.values() for i in f}
owner={i['addr']:n for n,f in functions.items() for i in f}
entries={f[0]['addr']:n for n,f in functions.items() if f}
returns=collections.defaultdict(set)
def target(i):
 if i.get('reloc_target') is not None: return i['reloc_target']
 if i['mnemonic']=='call' and i.get('reloc_symbol') is not None:return None
 try:return int(i['operands'][0].split()[0],16)
 except (ValueError,IndexError):return None
for i in ins.values():
 if i['mnemonic']=='call' and target(i) in entries:
  returns[entries[target(i)]].add(i['end_addr'])
def successors(i):
 op=i['mnemonic'];t=target(i);after=i['end_addr']
 if op=='ret':return sorted(returns[owner[i['addr']]])
 if op=='call' and t in entries:return [t]
 if op=='jmp':return [t] if t in ins else sorted(ins)
 if op.startswith('j'):return [a for a in [t,after] if a in ins]
 return [after] if after in ins else []
def first(reg):
 q=collections.deque([(0x1574,())]);seen=set();reads=[];writes=[];unknown=[]
 while q:
  a,path=q.popleft()
  if a in seen:continue
  seen.add(a);i=ins[a];ef=i['effects'];path=path+(a,)
  read=any(r==reg and m for r,m in ef['reads'])
  fullwrite=any(r==reg and m==(1<<64)-1 for r,m in ef['writes'])
  # External and unresolved calls conservatively observe all registers.
  if i['mnemonic']=='call' and target(i) not in entries:
   if i.get('reloc_symbol')=='bpf_get_current_pid_tgid':fullwrite=True
   else:read=True
  # Keep all native register outputs observable at the outer return.
  if i['mnemonic']=='ret' and owner[a]=='main':read=True
  if read:
   reads.append(dict(P=hex(a),native=i['raw'],path=[hex(v) for v in path]));continue
  if fullwrite:
   writes.append(dict(P=hex(a),native=i['raw']));continue
  for z in successors(i):q.append((z,path))
 return dict(register=reg,first_reads=reads,first_full_writes=writes,visited=len(seen),dead=not reads)
regs=['X86_RSI']
a=[first(r) for r in regs]
(R/'native-liveness-zeroarg.json').write_text(json.dumps(dict(scope='Native read/write masks, context-insensitive calls and returns; unknown calls observe every register; outer return observes all register outputs.',start='0x1574',results=a),indent=2)+'\n')
for r in a:print(r['register'],'dead',r['dead'],'first reads',[(v['P'],v['native']) for v in r['first_reads'][:3]],'writes',len(r['first_full_writes']))
