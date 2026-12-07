exec(open('/workspaces/kprog-raw/xframe193/analyze-capture.py').read().split('pattern=re.compile')[0])
import collections,gzip,re
ops=[struct.unpack_from('<BBhi',code,i) for i in range(0,len(code),8)]
def succ(n):
 op,regs,off,imm=ops[n]
 if op in (0x95,):return []
 if op&7 in (5,6) and op not in (0x85,0x8d):
  return [n+1+off] if op==0x05 else [n+1,n+1+off]
 return [n+(2 if op==0x18 else 1)]
def reaches(a,z):
 todo=[a];seen=set()
 while todo:
  n=todo.pop()
  if n==z:return True
  if n in seen or n<0 or n>=len(ops):continue
  seen.add(n);todo.extend(succ(n))
 return False
counts=collections.Counter();sample=collections.defaultdict(list)
with gzip.open('/workspaces/kprog-raw/xframe192/diagnostic/full-state.log.gz','rt') as f:
 for line in f:
  m=re.match(r'^(\d+): \(([0-9a-f]{2})\)',line)
  if m:counts[int(m[1])]+=1
cycles=[]
for n,(op,regs,off,imm) in enumerate(ops):
 if op&7 in (5,6) and op not in (0x85,0x8d,0x95) and off<0:
  head=n+1+off
  if counts[head] and reaches(head,n):cycles.append({'B':head,'latch':n,'visits':counts[head],'source':source(head),'latch_source':source(n)})
cycles.sort(key=lambda x:x['visits'],reverse=True)
(R/'cycle-heads.json').write_text(json.dumps(cycles,indent=2)+'\n')
for c in cycles[:8]:print(json.dumps(c))
