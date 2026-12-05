from pathlib import Path
import re,json,collections
R=Path('/workspaces/kprog-raw/agenerr63');instructions={}
for line in (Path('/workspaces/kprog-raw/agenerr62/native-disassembly.txt')).read_text().splitlines():
 m=re.match(r'^\s*([0-9a-f]+):\s+(\S+)(?:\s+(.*))?$',line)
 if not m:continue
 pc=int(m[1],16);op=m[2];args=(m[3] or '').split('//')[0].strip();instructions[pc]=(op,args,line.strip())
pred=collections.defaultdict(set)
for pc,(op,args,_) in instructions.items():
 if op not in {'b','br','ret'} and pc+4 in instructions:pred[pc+4].add(pc)
 if op=='b' or op.startswith('b.') or op in {'cbz','cbnz','tbz','tbnz'}:
  m=re.search(r'0x([0-9a-f]+)',args)
  if m:pred[int(m[1],16)].add(pc)
def norm(r):return re.sub(r'^w','x',r.strip())
def writes(op,args,reg):
 if op in {'b','br','blr','ret','cmp','cmn','tst','cbz','cbnz','tbz','tbnz','nop'} or op.startswith('b.'):return False
 if op=='bl':return reg in {'x'+str(n) for n in range(19)}
 a=args.split(', ')
 if op.startswith('st'):
  return bool(re.search(r'\['+reg+r'(?:,.*?)?\](?:!|,)',args))
 return norm(a[0])==reg or op=='ldp' and len(a)>1 and norm(a[1])==reg
def reach(pc,reg):
 todo=list(pred[pc]);seen=set();out=set()
 while todo:
  at=todo.pop()
  if at in seen:continue
  seen.add(at);op,args,_=instructions[at]
  if writes(op,args,reg):out.add(at)
  else:todo.extend(pred[at])
 return [{'P':hex(pc),'instruction':instructions[pc][2]} for pc in sorted(out)]

queries=[(0x3c6c,'x22')]+[(p,r) for p in (0x3360,0x35e4,0x3730,0x3ac4,0x3be0) for r in (('x13',) if p==0x3360 else ('x22','x13'))]+[(0x3360,'x8')]
queries += [(p,'x17') for p in (0x3204,0x348c,0x36b0,0x3804,0x3b90)]
out={hex(pc)+':'+reg:reach(pc,reg) for pc,reg in queries}
(R/'capacity-producers.json').write_text(json.dumps(out,indent=2)+'\n')
print('Traced',len(out),'operand definitions; retained exact instruction evidence')
