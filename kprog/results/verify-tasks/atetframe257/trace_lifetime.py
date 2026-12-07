exec(open('/workspaces/kprog-raw/atetframe255/trace_slot.py').read().split('spill=traverse')[0])
succ=collections.defaultdict(list)
for n,ps in pred.items():
 for p in ps:succ[p].append(n)
def events(start):
 todo=[start];seen=set();out=[]
 while todo:
  n=todo.pop()
  if n in seen:continue
  seen.add(n);op,d,s,o,i=ops[n];cl=op&7
  if (cl in (2,3) and d==10 or cl==1 and s==10) and o<=-312<o+sizes[op&0x18]:
   out.append(dict(B=n,event='read' if cl==1 else 'write',instruction_fields=ops[n],source=loc(n)))
  elif op==0x95:out.append(dict(B=n,event='exit',source=loc(n)))
  else:todo.extend(succ[n])
 return dict(visited=len(seen),events=sorted(out,key=lambda x:x['B']))
R=Path('/workspaces/kprog-raw/atetframe257')
x={str(n):events(n) for n in [8006,8078,27785,49164]};(R/'slot312-first-events.json').write_text(json.dumps(x,indent=2)+'\n')
for n,v in x.items():
 print(n,'visited',v['visited'],'first_events',[(a['B'],a['event'],a['source'].get('P')) for a in v['events']][:18])
