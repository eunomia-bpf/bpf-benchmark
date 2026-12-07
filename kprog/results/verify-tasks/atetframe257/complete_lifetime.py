exec(open('/workspaces/kprog-raw/atetframe257/trace_lifetime.py').read().split('R=Path')[0])
R=Path('/workspaces/kprog-raw/atetframe257')
todo=[27785,49164];seen=set();reads=[];writes=[];exits=[]
while todo:
 n=todo.pop()
 if n in seen:continue
 seen.add(n);op,d,s,o,i=ops[n];cl=op&7
 if cl in (2,3) and d==10 and o<=-312<o+sizes[op&0x18]:writes.append(n);continue
 if cl==1 and s==10 and o<=-312<o+sizes[op&0x18]:reads.append(n)
 if op==0x95:exits.append(n)
 todo.extend(succ[n])
last=[]
for n in sorted(reads):
 v=events(n+1)
 if any(e['event'] in ('write','exit') for e in v['events']):last.append(dict(B=n,source=loc(n),next_events=v['events']))
x=dict(scope='All direct fp-312 accesses on syntactic CFG paths from B27784/B49163, stopping at the next overlapping direct store; indirect aliases and path feasibility are separate.',visited=len(seen),reads=[dict(B=n,source=loc(n)) for n in sorted(reads)],next_writes=[dict(B=n,source=loc(n)) for n in sorted(writes)],exits=exits,last_reads_on_a_path=last)
(R/'complete-slot312-lifetime.json').write_text(json.dumps(x,indent=2)+'\n')
print('lifetime graph nodes',len(seen),'reads',len(reads),'next writes',len(writes),'exits',len(exits))
print('last direct reads on a path',[(i['B'],i['source'].get('P')) for i in last])
