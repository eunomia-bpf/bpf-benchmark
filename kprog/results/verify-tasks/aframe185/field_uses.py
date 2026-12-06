from pathlib import Path
import json,re,collections,bisect
R=Path('/workspaces/kprog-raw/aframe185');M=json.loads((R/'source-map.json').read_text());b=json.loads((R/'bytecode.json').read_text());ins=[(v['op'],v['dst']|(v['src']<<4),v['off'],v['imm']) for k,v in sorted(b.items(),key=lambda kv:int(kv[0])) if int(k)<M['main_size']];rows=sorted([r for r in M['allrows'] if r['section']!='.text'],key=lambda r:r['B']);offs=[r['B'] for r in rows]
def mapping(n):
 r=rows[bisect.bisect_right(offs,n)-1];return {k:r.get(k) for k in ['line','file','text','P','native','matches']}
e=next(r for r in json.loads((R/'diagnostic-summary.json').read_text())['entries'] if r['B']==8123);entry={'varying_fields':e['varying']}
helper_prototypes=re.findall(r'\(\* const (bpf_\w+)\)\((.*?)\) = \(void \*\) (\d+);', (Path('/workspaces/repository/vendor/libbpf/src/bpf_helper_defs.h')).read_text(), re.S)
helper_arity={int(i):0 if a.strip()=='void' else a.count(',')+1 for name,a,i in helper_prototypes}
assert helper_arity[1]==helper_arity[16]==2
def effects(i):
 op,r,off,imm=ins[i];d=r&15;s=r>>4;cl=op&7;rr=set();wr=set();sr=set();sw=set();succ=[i+1]
 if cl==0:
  wr.add(d)
  if op==0x18:succ=[i+2]
 elif cl==1:
  rr.add(s);wr.add(d)
  if s==10:sr.update(range(off,off+{0:4,8:2,16:1,24:8}[op&24]))
 elif cl in (2,3):
  rr.add(d)
  if cl==3:rr.add(s)
  if d==10:sw.update(range(off,off+{0:4,8:2,16:1,24:8}[op&24]))
 elif cl in (4,7):
  wr.add(d)
  if op&0xf0!=0xb0:rr.add(d)
  if op&8:rr.add(s)
 elif cl in (5,6):
  j=op&0xf0
  if j==0x80:
   argc=5 if s or imm==-1 else helper_arity[imm];rr.update(range(1,argc+1));wr.update(range(0,6))
  elif j==0x90:rr.add(0);succ=[]
  elif j==0:succ=[i+1+(imm if cl==6 else off)]
  else:
   rr.add(d)
   if op&8:rr.add(s)
   succ=[i+1,i+1+off]
 return rr,wr,sr,sw,[p for p in succ if 0<=p<len(ins)]
E=[effects(i) for i in range(len(ins))];result=[]
for field,v in entry['varying_fields'].items():
 stack=field.startswith('fp-');idx=-int(field[3:]) if stack else int(field[1:]);todo=[8123];seen=set();reads=set();defs=set();exits=set()
 while todo:
  i=todo.pop()
  if i in seen:continue
  seen.add(i);rr,wr,sr,sw,succ=E[i]
  if (any(k in sr for k in range(idx,idx+8)) if stack else idx in rr):reads.add(i);continue
  if (all(k in sw for k in range(idx,idx+8)) if stack else idx in wr):defs.add(i);continue
  if not succ:exits.add(i)
  todo.extend(succ)
 describe=lambda ii:[dict(instruction=i,**mapping(i)) for i in sorted(ii)]
 result.append(dict(field=field,forms=v['classes'],first_direct_reads=describe(reads),first_full_definitions=describe(defs),exits_before_read=sorted(exits),direct_read_before_definition=bool(reads)))
(R/'field-first-uses.json').write_text(json.dumps(dict(B=8123,P='0x133c',method='retained B control-flow; direct frame reads conservative for partial stores; helper arguments read at header prototype arity; pseudo-call arguments conservative',fields=result),indent=2)+'\n')
print('fields',len(result),'directly read',sum(x['direct_read_before_definition'] for x in result),'no direct read', [x['field'] for x in result if not x['direct_read_before_definition']])
for x in result[:4]:print(x['field'],[(r['instruction'],r.get('P'),r.get('native')) for r in x['first_direct_reads'][:3]])
