"""Independently replay constant branch certificates with modular integers."""
import argparse,hashlib,json,re
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--source',type=Path,required=True);ap.add_argument('--evidence',type=Path,nargs='+',required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
J=json.loads(a.source.read_text());D=J['defs'];B=J['blocks'];checked=[];seen=set();open_cores=[]
for evidence in a.evidence:
 data=json.loads(evidence.read_text())
 for row in data['candidates']:
  for record in row['iterations']:
   c=record.get('constraints',{})
   if c.get('status')!='unsat':continue
   edges=c['excluded_edge_conjunction'];key=json.dumps(edges)
   if key in seen:continue
   seen.add(key)
   if len(c['core'])!=1:open_cores.append(edges);continue
   core=c['core'][0];incoming={};conflict=False
   for p,n in edges:
    if n in incoming and incoming[n]!=p:conflict=True
    incoming[n]=p
   assert not conflict
   used=set();active=set();definitions=set()
   def val(v,w):
    full=(1<<w)-1
    def const(x):return x&full,full
    if v in ['true','false']:return const(int(v=='true'))
    if v=='null':return const(0)
    if re.fullmatch(r'-?\d+',v):return const(int(v))
    m=re.fullmatch(r'inttoptr \(i64 (-?\d+) to ptr\)',v)
    if m:return const(int(m[1]))
    if v not in D:return (0,0)
    assert v not in active
    active.add(v);definitions.add(v);s=D[v]['operation'].split(', !')[0]
    def sub(x,width=w):return val(x.strip(),width)
    out=None
    m=re.fullmatch(r'phi (i\d+|ptr) (.*)',s)
    if m:
     n=D[v]['block'];p=incoming[n];arms={int(p):x for x,p in re.findall(r'\[ (.*?), %(\d+) \]',m[2])};used.add((p,n));out=sub(arms[p])
    m=re.fullmatch(r'freeze (?:i\d+|ptr) (.+)',s)
    if m:out=sub(m[1])
    m=re.fullmatch(r'(ptrtoint|inttoptr|trunc|zext|sext) (i\d+|ptr) (.+) to (?:i\d+|ptr)',s)
    if m:
     sw=64 if m[2]=='ptr' else int(m[2][1:]);x,k=sub(m[3],sw);out=x&full,k&full
     if w>sw:
      high=full^((1<<sw)-1)
      if m[1]!='sext':out=x,k|high
      elif k&(1<<(sw-1)):out=(x|high if x&(1<<(sw-1)) else x),k|high
    m=re.fullmatch(r'(add|sub|mul|and|or|xor|shl|lshr|ashr|urem) (?:(?:nuw|nsw|exact) )*i\d+ ([^,]+), (.+)',s)
    if m:
     x,kx=sub(m[2]);y,ky=sub(m[3]);kind=m[1];out=(0,0)
     if kind=='and':out=(x&y,(kx&ky)|(~x&kx)|(~y&ky))
     elif kind=='or':out=(x|y,(kx&ky)|(x&kx)|(y&ky))
     elif kind=='xor':out=(x^y,kx&ky)
     elif kind in ['shl','lshr','ashr'] and ky==full and y<w:
      if kind=='shl':out=x<<y,(kx<<y)|((1<<y)-1)
      elif kind=='lshr':out=x>>y,(kx>>y)|(full^((1<<(w-y))-1))
      elif kx==full:out=const((x-(1<<w) if x&(1<<(w-1)) else x)>>y)
     elif kx==ky==full:
      out=const({'add':lambda:x+y,'sub':lambda:x-y,'mul':lambda:x*y,'urem':lambda:x%y}[kind]())
    m=re.fullmatch(r'icmp (\w+) (i\d+|ptr) ([^,]+), (.+)',s)
    if m:
     sw=64 if m[2]=='ptr' else int(m[2][1:]);x,kx=sub(m[3],sw);y,ky=sub(m[4],sw);out=(0,0)
     if m[1] in ['eq','ne'] and (x^y)&kx&ky:out=const(int(m[1]=='ne'))
     elif kx==ky==(1<<sw)-1:
      sx=x-(1<<sw) if x&(1<<(sw-1)) else x;sy=y-(1<<sw) if y&(1<<(sw-1)) else y
      out=const(int({'eq':lambda:x==y,'ne':lambda:x!=y,'ult':lambda:x<y,'ule':lambda:x<=y,'ugt':lambda:x>y,'uge':lambda:x>=y,'slt':lambda:sx<sy,'sle':lambda:sx<=sy,'sgt':lambda:sx>sy,'sge':lambda:sx>=sy}[m[1]]()))
    m=re.fullmatch(r'select i1 ([^,]+), (?:i\d+|ptr) ([^,]+), (?:i\d+|ptr) (.+)',s)
    if m:
     c,k=sub(m[1],1)
     if k:out=sub(m[2] if c else m[3])
     else:
      x,kx=sub(m[2]);y,ky=sub(m[3]);out=x,kx&ky&~(x^y)
    if out is None:out=(0,0)
    active.remove(v);return out[0]&out[1]&full,out[1]&full
   try:
    actual,known=val(core['value'],1);assert known==1 and actual!=int(core['truth']);used.add((core['block'],core['target']));assert used<=set(map(tuple,edges))
    for p,n in edges:assert any(re.search(r'label %'+str(n)+r'\b',s) for s in B['null' if p is None else str(p)])
    checked.append(dict(block=core['block'],condition=core['value'],actual=actual,required=int(core['truth']),edges=edges,definitions=sorted(definitions)))
   except (KeyError,AssertionError) as exc:open_cores.append(dict(edges=edges,reason=str(exc)))
result=dict(source_sha256=hashlib.sha256(a.source.read_bytes()).hexdigest(),unique_certificates=len(seen),checked=len(checked),certificates=checked,open_cores=open_cores)
a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(unique=len(seen),checked=len(checked),open=len(open_cores))))
assert not open_cores
