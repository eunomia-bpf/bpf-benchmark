import sys,json,importlib.util
from pathlib import Path
root=Path('/var/tmp/kprog-worktrees/kprog-agenerr24')
spec=importlib.util.spec_from_file_location('ts',root/'kprog/arm64/trusted_specializer.py');ts=importlib.util.module_from_spec(spec);spec.loader.exec_module(ts)
records=json.loads(Path('/workspaces/kprog-raw/agenerr22/records.json').read_text())
for r in records.values():
 if r['post']!='post-BYpc61':continue
 directory=Path(r['B']).parent
 a=json.loads((directory/'artifacts.json').read_text());g=json.loads((directory/'gen.json').read_text())
 functions,rodata=ts.gen.parse_native_linked_program(ts.gen.Bench('trusted_arm64',g['entry'],'raw'),directory)
 functions=ts.arm64_section_map_relocations(functions,directory/'trusted_arm64.proof.o',a['maps'],isa=ts.gen)


 import verifier_shaping as vs
 for name, insns in functions.items():
  if any(i.addr==0xc20 for i in insns):
   incoming=set();pred={}
   for i in insns:
    if i.mnemonic=='b' or i.mnemonic.startswith('b.') or i.mnemonic in {'cbz','cbnz','tbz','tbnz'}:
     if not i.reloc_symbol:
      dest=ts.gen.branch_target(i.operands[-1]);incoming.add(dest);pred.setdefault(dest,set()).add(i.addr)
   plan=vs.arm64_counted_region_plan(insns,isa=ts.gen,incoming=incoming,predecessors=pred)
   print('structured_headers', [x for x in plan if isinstance(x,tuple) and x[0]=='header'])
   print('numeric_iterations',[x for x in plan if isinstance(x,str) and 'bpf_for' in x])

   import copy
   checks={}
   for label,pc,operands in [('stride',0xc54,('x8','x8','#0x3')),('bound',0xc30,('w8','#0x3f')),('init',0xc0c,('x8','x1'))]:
    changed=copy.deepcopy(insns)
    item=next(i for i in changed if i.addr==pc)
    object.__setattr__(item,'operands',operands)
    out=vs.arm64_counted_region_plan(changed,isa=ts.gen,incoming=incoming,predecessors=pred)
    checks[label]=not any(isinstance(x,tuple) and x[0]=='header' and x[1]==776 for x in out)
   extra={k:set(v) for k,v in pred.items()};extra.setdefault(0xc38,set()).add(0xbe0)
   out=vs.arm64_counted_region_plan(insns,isa=ts.gen,incoming=incoming|{0xc38},predecessors=extra)
   checks['external_entry']=not any(isinstance(x,tuple) and x[0]=='header' and x[1]==776 for x in out)
   assert all(checks.values()),checks
   Path('/workspaces/kprog-raw/agenerr24/planner-check.json').write_text(json.dumps(checks,indent=2))
   print('planner negative checks',checks)

   body=[i for i in insns if 0xc20<=i.addr<=0xc5c]
   import re
   def execute(a,b,numeric):
    regs={'x0':4096,'x23':8192,'x8':0,'x9':0,'x10':a[0],'x11':0}
    flags=None;loads=[];pc=0xc20;iteration=0
    def get(r):return regs['x'+r[1:]] & (0xffffffff if r.startswith('w') else 0xffffffffffffffff)
    def put(r,v):regs['x'+r[1:]]=v & (0xffffffff if r.startswith('w') else 0xffffffffffffffff)
    while 0xc20<=pc<=0xc5c:
     if numeric and pc==0xc20:
      assert iteration<32
      put('x8',2*iteration)
     i=body[(pc-0xc20)//4];op=i.mnemonic;args=i.operands;dest=pc+4
     if op=='add':put(args[0],get(args[1])+(int(args[2][1:],0) if args[2].startswith('#') else get(args[2])))
     elif op=='ldrb':
      terms=re.fullmatch(r'\[(x[0-9]+)(?:, #([0-9]+))?\]',args[1]);address=get(terms[1])+int(terms[2] or 0)
      value=(a if address<8192 else b)[address-(4096 if address<8192 else 8192)]
      loads.append((address,value));put(args[0],value)
     elif op=='cmp':
      lhs=get(args[0]);rhs=int(args[1][1:],0) if args[1].startswith('#') else get(args[1]);v=(lhs-rhs)&0xffffffff
      flags=(bool(v>>31),v==0,lhs>=rhs,bool(((lhs^rhs)&(lhs^v))>>31))
     elif op in ('b.eq','b.ne'):
      if flags[1] == (op=='b.eq'):dest=ts.gen.branch_target(args[0])
     elif op in ('cbz','cbnz'):
      if (get(args[0])==0)==(op=='cbz'):dest=ts.gen.branch_target(args[1])
     else:raise AssertionError(op)
     if numeric and pc==0xc5c and dest==0xc20:iteration+=1
     pc=dest
    return regs,flags,loads,pc
   cases=0
   for position in range(64):
    for kind in ('zero','mismatch'):
     a=[7]*64;b=[7]*64
     if position==0 and kind=='zero':continue
     (a if kind=='zero' else b)[position]=0 if kind=='zero' else 9
     assert execute(a,b,False)==execute(a,b,True),(position,kind)
     cases+=1
   assert execute([7]*64,[7]*64,False)==execute([7]*64,[7]*64,True)
   cases+=1
   Path('/workspaces/kprog-raw/agenerr24/instruction-check.json').write_text(json.dumps(dict(status='passed',cases=cases,checked=['all loop registers','NZCV flags','ordered byte reads','native exit PC']),indent=2))
   print('instruction equivalence cases',cases)
