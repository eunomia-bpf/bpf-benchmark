from pathlib import Path
import re,json,collections
raw=Path('/workspaces/kprog-raw/xtetlimit63')
ins={}
for l in (raw/'native-disassembly.txt').read_text().splitlines():
 m=re.match(r'^\s*([0-9a-f]+):\s+(?:[0-9a-f]{2} )+\s*([a-z][a-z0-9]*)\s*(.*)$',l)
 if m:ins[int(m[1],16)]=(m[2],m[3].strip(),l.strip())
pcs=sorted(ins);nxt=dict(zip(pcs,pcs[1:]))
def successors(pc):
 op,args,_=ins[pc]
 if op.startswith('ret'):return []
 out=[]
 if op.startswith('j'):
  m=re.match(r'([0-9a-f]+)\s+<',args)
  if m:out.append(int(m[1],16))
  if op=='jmp':return out
 if pc in nxt:out.append(nxt[pc])
 return out
seen=set();q=[0x1d30];stops={0x2137,0x289b};edges=[]
while q:
 pc=q.pop()
 if pc in seen or pc not in ins:continue
 seen.add(pc)
 if pc in stops:continue
 for to in successors(pc):edges.append((pc,to));q.append(to)
mem=[]
for pc in sorted(seen):
 op,args,_=ins[pc]
 if '%rsp' not in args:continue
 for m in re.finditer(r'0x([0-9a-f]+)\(%rsp([^)]*)\)',args):
  off=int(m[1],16)
  if off<80 and off>=64:mem.append({'P':hex(pc),'instruction':ins[pc][2],'offset':off,'index':m[2]})
report={'start':'0x1d30','stop':[hex(x) for x in sorted(stops)],'reachable_instruction_count':len(seen),'edges':[[hex(x),hex(y)] for x,y in edges],'direct_stack_64_to_79_accesses':mem,'call_sites':[{'P':hex(pc),'instruction':ins[pc][2]} for pc in sorted(seen) if ins[pc][0]=='call'],'scope':'Native direct-branch CFG, calls followed at their return; source res is local and its address is not passed to process_filter.'}
(raw/'native-cfg.json').write_text(json.dumps(report,indent=2)+'\n')
print('reachable instructions',len(seen),'calls',len(report['call_sites']))
for row in mem:print(row)
print('stop reached',[hex(pc) for pc in sorted(stops & seen)])
def width_reg(reg):
 reg=reg.lstrip('%')
 if reg.startswith('e') or reg.endswith('d'):return 4
 if reg.startswith('r') and not reg.endswith(('w','b')):return 8
 return 2 if reg.endswith('w') or reg in ['ax','bx','cx','dx','si','di','bp','sp'] else 1
alive=set();q=[(0x1d30,65535)];reads={};kills={};unknown=[]
while q:
 pc,mask=q.pop()
 if (pc,mask) in alive or pc not in ins or not mask:continue
 alive.add((pc,mask));op,args,line=ins[pc]
 m=re.search(r'0x([0-9a-f]+)\(%rsp\)',args)
 if m and op!='lea':
  at=int(m[1],16);lhs,_,rhs=args.partition(',')
  if '%rsp' in rhs and op.startswith('mov'):
   width=8 if op=='movq' else 4 if op=='movl' else 2 if op=='movw' else 1 if op=='movb' else width_reg(lhs)
   covered=sum(1<<(i-64) for i in range(max(at,64),min(at+width,80)))
   if covered&mask:kills[pc]=line
   mask&=~covered
  elif '%rsp' in lhs:
   width=width_reg(rhs.strip())
   covered=sum(1<<(i-64) for i in range(max(at,64),min(at+width,80)))
   if covered&mask:reads[pc]=line
 for to in successors(pc):q.append((to,mask))
report.update({'live_byte_cfg_states':len(alive),'reads_before_overwrite':[{'P':hex(pc),'instruction':line} for pc,line in sorted(reads.items())],'overwrites':[{'P':hex(pc),'instruction':line} for pc,line in sorted(kills.items())],'live_byte_analysis_scope':'Conservative across successive loop stores; explicit rsp-relative overwrites kill their byte lanes; calls return, source local array does not escape.'})
(raw/'native-cfg.json').write_text(json.dumps(report,indent=2)+'\n')
print('live states',len(alive),'reads',len(reads),'overwrites',len(kills))
for pc,line in sorted(reads.items()):print(line)
for pc,line in sorted(kills.items()):print('overwrite',line)
