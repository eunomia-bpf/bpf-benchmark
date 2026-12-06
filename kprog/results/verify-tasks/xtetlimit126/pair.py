from pathlib import Path
import json,re,collections
R=Path('/workspaces/kprog-raw/xtetlimit126');J=json.loads((R/'backend-frame-evidence.json').read_text());G=Path(J['intermediates'])
def read(name):
 h,b=(G/f'trusted_x86.bpf.{name}.mir').read_text().split('body:             |',1);out={};n=None
 for l in b.splitlines():
  m=re.match(r'  bb\.(\d+)',l)
  if m:n=int(m[1]);out[n]=[]
  elif n is not None:out[n].append(l.strip())
 return h,out
head,greedy=read('greedy');_,before=read('before');defs={}
for b,ls in greedy.items():
 for l in ls:
  if '=' in l:
   for v in re.findall(r'%(\d+)(?:\.sub_\d+)?(?![\w.])',l.split('=',1)[0]):defs.setdefault(v,[]).append(dict(block=b,instruction=l))
result=[]
for slot in [215,217]:
 stores=[];loads=[]
 for b,ls in before.items():
  for l in ls:
   if not re.search(r'%stack\.'+str(slot)+r'(?!\d)',l):continue
   if not l.startswith('ST'):loads.append(dict(block=b,instruction=l));continue
   op=l.split()[0];old=[x for x in ls if x.startswith(op+' ')];new=[x for x in greedy[b] if x.startswith(op+' ')];assert len(old)==len(new)
   store=new[old.index(l)];v=re.search(r'%(\d+)(?:\.sub_\d+)?',store)[1];orig=int(re.search(r'%stack\.(\d+)',store)[1]);stores.append(dict(block=b,before=l,greedy=store,greedy_slot=orig,value=v,definitions=defs.get(v,[])))
 result.append(dict(slot=slot,stores=stores,loads=loads,all_stored_values_zero=all(len(x['definitions'])==1 and re.search(r'= MOV_ri_32 0$',x['definitions'][0]['instruction']) for x in stores)))
(R/'packed-pair-evidence.json').write_text(json.dumps(result,indent=2)+'\n')
for x in result:print(json.dumps(dict(slot=x['slot'],stores=len(x['stores']),loads=x['loads'],zero=x['all_stored_values_zero'],examples=x['stores'][:2])))
