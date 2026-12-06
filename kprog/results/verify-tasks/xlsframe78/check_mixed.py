from pathlib import Path
import sys,re,random,json
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xlsframe78/kprog')
from scalar_payload_layout import layout_scalar_payloads
from verifier_shaping import machine_blocks,register_effects

def document(body):
 return "  @__x86_sim_stack_arena = internal global [8 x i64] zeroinitializer\n---\nname: test\nstack:\n  - { id: 0, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,\n      stack-id: default, callee-saved-register: '', callee-saved-restored: true,\n      debug-info-variable: '', debug-info-expression: '', debug-info-location: '' }\nbody:             |\n"+body+'\n'
cases={
'mixed-lifetimes': '''  bb.0:
    STW32 $w1, %stack.0, 0
    $w2 = LDW32 %stack.0, 0
    STD $r8, %stack.0, 0
    $r3 = LDD %stack.0, 0
    $r0 = XOR_rr $r3, $r2
    RET''',
'join': '''  bb.0:
    successors: %bb.1, %bb.2
    JEQ_ri $r7, 0, %bb.1
    JMP %bb.2
  bb.1:
    successors: %bb.3
    STW32 $w1, %stack.0, 0
    JMP %bb.3
  bb.2:
    successors: %bb.3
    STW32 $w2, %stack.0, 0
    JMP %bb.3
  bb.3:
    $w0 = LDW32 %stack.0, 0
    RET''',
'partial-full': '''  bb.0:
    STD $r8, %stack.0, 0
    STW32 $w1, %stack.0, 0
    $r0 = LDD %stack.0, 0
    RET''',
'address-observed': '''  bb.0:
    $r4 = MOV_rr %stack.0
    STW32 $w1, %stack.0, 0
    $w0 = LDW32 %stack.0, 0
    RET''',
'uninitialized-edge': '''  bb.0:
    successors: %bb.1, %bb.2
    JEQ_ri $r7, 0, %bb.1
    JMP %bb.2
  bb.1:
    successors: %bb.2
    STW32 $w1, %stack.0, 0
    JMP %bb.2
  bb.2:
    $w0 = LDW32 %stack.0, 0
    RET'''}

def execute(doc,initial):
 body=doc.split('body:             |')[1];lines=body.splitlines();labels={int(m[1]):i for i,l in enumerate(lines) if (m:=re.match(r'  bb\.(\d+):',l))};regs=dict(enumerate(initial));memory={};pc=0
 def write(addr,value,width):
  for i in range(width):memory[addr+i]=(value>>(8*i))&255
 def read(addr,width):return sum(memory.get(addr+i,0)<<(8*i) for i in range(width))
 while pc<len(lines):
  l=lines[pc].strip().replace('killed ','');pc+=1
  if not l or l.startswith(('bb.','successors:')):continue
  if l=='RET':return regs[0]
  m=re.fullmatch(r'JMP %bb\.(\d+)',l)
  if m:pc=labels[int(m[1])];continue
  m=re.fullmatch(r'JEQ_ri \$r(\d+), 0, %bb\.(\d+)',l)
  if m:
   if regs[int(m[1])]==0:pc=labels[int(m[2])]
   continue
  m=re.fullmatch(r'\$r(\d+) = LD_imm64 @__kprog_scalar_spills',l)
  if m:regs[int(m[1])]=1<<32;continue
  m=re.fullmatch(r'\$r(\d+) = MOV_rr %stack\.(\d+)',l)
  if m:regs[int(m[1])]=int(m[2])*16;continue
  m=re.fullmatch(r'\$r(\d+) = XOR_rr \$r(\d+), \$r(\d+)',l)
  if m:regs[int(m[1])]=regs[int(m[2])]^regs[int(m[3])];continue
  m=re.fullmatch(r'(?:(STD|STW32) \$[rw](\d+), |\$[rw](\d+) = (LDD|LDW32) )(%stack\.(\d+)|\$r(\d+)), (\d+)',l)
  if not m:raise ValueError(l)
  op=m[1] or m[4];addr=(int(m[6])*16 if m[6] else regs[int(m[7])])+int(m[8]);width=8 if op in ('STD','LDD') else 4
  if m[1]:write(addr,regs[int(m[2])],width)
  else:regs[int(m[3])]=read(addr,width)
 raise ValueError('missing exit')

cases['live-temporary'] = '''  bb.0:
    STW32 $w1, %stack.0, 0
    $r0 = XOR_rr $r0, $r1
    $w1 = LDW32 %stack.0, 0
    $r0 = XOR_rr $r0, $r1
''' + ''.join(f'    $r0 = XOR_rr $r0, $r{r}\n' for r in range(2,10)) + '    RET'
rng=random.Random(74);result=[]
for name,body in cases.items():
 original=document(body);docs,rows=layout_scalar_payloads(original.split('\n---\n'),machine_blocks,register_effects);changed='\n---\n'.join(docs)
 assert bool(rows)==(name in ('mixed-lifetimes','join','live-temporary')), (name,rows)
 for n in range(512):
  initial=[rng.getrandbits(64) for _ in range(11)];initial[7]=n%2
  assert execute(original,initial)==execute(changed,initial),name
 result.append(dict(case=name,executions=512,scalar_components=sum(r['scalar_components'] for r in rows)))
print(json.dumps(dict(status='passed',cases=result,total_executions=len(cases)*512),indent=2))
