import sys,json
sys.path.insert(0,'kprog/arm64/micro-prog')
import generate_micro_sim_proofs as d, arm64_abi as a
rows=[]
watch=next(i+1 for i,l in enumerate(open(a.__file__)) if l.strip().startswith('if type(aliases[31]) is int:'))
for case in ['external','same-stack','different-stack','unknown','partial']:
 lines=[('sub',('sp','sp','#96')),('mov',('x19','x0')),('add',('x3','sp','#64')),('str',('x19','[sp, #16]')),('str',('x19','[sp, #24]'))]
 if case in ['same-stack','different-stack','partial']:
  lines += [('str',('x3','[sp, #16]')),('str',('x3','[sp, #24]'))]
 if case=='different-stack':lines += [('add',('x3','sp','#72')),('str',('x3','[sp, #24]'))]
 if case=='unknown':lines += [('str',('x4','[sp, #24]'))]
 lines += [('add',('x2','sp','#17' if case=='partial' else '#16')),('add',('x3','sp','#24')),('csel',('x2','x2','x19' if case=='external' else 'x3','eq')),('add',('x0','sp','#40')),('mov',('w1','#8')),('bl',('0',)),('ldr',('x20','[sp, #40]')),('ret',())]
 ins=[d.NativeInsn(n*4,o,args,o+' '+', '.join(args),'bpf_probe_read_user' if o=='bl' else None) for n,(o,args) in enumerate(lines)]
 seen=[]
 def trace(f,e,arg):
  if f.f_code.co_filename!=a.__file__:return None
  if e=='line' and f.f_code.co_name=='collect_layout' and f.f_lineno==watch and f.f_locals['op']=='ldr':seen.append(f.f_locals['aliases'][20])
  return trace
 try:
  sys.settrace(trace);a.collect_layout(ins,{},d,set(),{})
 finally:sys.settrace(None)
 value=seen[-1]
 if case=='external':assert value is False,value
 elif case=='same-stack':assert type(value) is int and value==-32,value
 elif case=='different-stack':assert isinstance(value,a.PointerAlternatives) and value.offsets=={-32,-24} and not value.external,value
 else:assert value is None,value
 rows.append(dict(case=case,result=repr(value)))
print(json.dumps(rows,indent=2))
