import sys,json
sys.path.insert(0,'kprog/arm64/micro-prog')
import generate_micro_sim_proofs as d,arm64_abi as a
rows=[]
for op,delta in [('add',8),('adds',8),('sub',-8),('subs',-8)]:
 for joined in [False,True]:
  lines=[('sub',('sp','sp','#64')),('add',('x1','sp','#16'))]
  if joined: lines.append(('csel',('x1','x1','x0','eq')))
  lines += [(op,('x2','x1','#8')),('ldr',('x3','[x2]')),('ret',())]
  ins=[d.NativeInsn(n*4,o,args,o+' '+', '.join(args)) for n,(o,args) in enumerate(lines)]
  reads=set();layout=a.collect_layout(ins,{},d,reads,{})
  assert reads=={-48+delta},(op,joined,reads)
  rows.append(dict(op=op,joined=joined,reads=sorted(reads),layout=layout))
lines=[('sub',('sp','sp','#64')),('add',('x1','sp','#16')),('csel',('x1','x1','x0','eq')),('adds',('x1','x1','#8')),('b.ne',('c',)),('ldr',('x3','[x1]')),('ret',())]
ins=[d.NativeInsn(n*4,o,args,o+' '+', '.join(args)) for n,(o,args) in enumerate(lines)]
reads=set();a.collect_layout(ins,{},d,reads,{})
assert None in reads
rows.append(dict(op='loop',widened=None in reads))
print(json.dumps(rows,indent=2))
