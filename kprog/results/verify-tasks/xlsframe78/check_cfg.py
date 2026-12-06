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
  m=re.fullmatch(r'\$r(\d+) = (?:MOV_ri|LD_imm64) (-?\d+)',l)
  if m:regs[int(m[1])]=int(m[2])&0xffffffffffffffff;continue
  m=re.fullmatch(r'\$[rw](\d+) = (?:COPY|MOV_rr) \$[rw](\d+)',l)
  if m:regs[int(m[1])]=regs[int(m[2])];continue
  m=re.fullmatch(r'\$w(\d+) = AND_ri_32 \$w(\d+), (-?\d+)',l)
  if m:regs[int(m[1])]=regs[int(m[2])]&int(m[3])&0xffffffff;continue
  m=re.fullmatch(r'\$r(\d+) = (ADD|SUB|MUL|AND|OR|XOR|LSH|RSH|ARSH)_r([ri]) \$r(\d+), (?:\$r)?(-?\d+)',l)
  if m:
   dst,op,kind,left,right=m.groups();a=regs[int(left)];b=regs[int(right)] if kind=='r' else int(right)
   value={'ADD':lambda:a+b,'SUB':lambda:a-b,'MUL':lambda:a*b,'AND':lambda:a&b,'OR':lambda:a|b,'XOR':lambda:a^b,'LSH':lambda:a<<(b&63),'RSH':lambda:a>>(b&63),'ARSH':lambda:((a^(1<<63))-(1<<63))>>(b&63)}[op]()
   regs[int(dst)]=value&0xffffffffffffffff;continue
  m=re.fullmatch(r'JMP %bb\.(\d+)',l)
  if m:pc=labels[int(m[1])];continue
  m=re.fullmatch(r'JEQ_ri \$r(\d+), (-?\d+), %bb\.(\d+)',l)
  if m:
   if regs[int(m[1])]==int(m[2]):pc=labels[int(m[3])]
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


cases={
'constant64': ('    $r1 = LD_imm64 81985529216486895\n    STD $r1, %stack.0, 0\n    $r0 = LDD %stack.0, 0',1),
'negative64': ('    $r1 = MOV_ri -9\n    STD $r1, %stack.0, 0\n    $r0 = LDD %stack.0, 0',1),
'numeric-copy': ('    $w1 = AND_ri_32 $w1, -1\n    $r2 = COPY $r1\n    STD $r2, %stack.0, 0\n    $r0 = LDD %stack.0, 0',1),
'unknown-entry': ('    STD $r1, %stack.0, 0\n    $r0 = LDD %stack.0, 0',0),
'address-redefinition': ('    $r1 = MOV_ri 42\n    $r1 = MOV_rr %stack.0\n    STD $r1, %stack.0, 0\n    $r0 = LDD %stack.0, 0',0),
'copy-redefinition': ('    $r1 = MOV_ri 42\n    $r1 = COPY $r4\n    STD $r1, %stack.0, 0\n    $r0 = LDD %stack.0, 0',0),
'cross-block-known': ('    $r1 = MOV_ri 42\n    successors: %bb.1\n    JMP %bb.1\n  bb.1:\n    STD $r1, %stack.0, 0\n    $r0 = LDD %stack.0, 0',1),
'mixed-width': ('    $r1 = MOV_ri 4294967301\n    STD $r1, %stack.0, 0\n    STW32 $w2, %stack.0, 0\n    $r0 = LDD %stack.0, 0',0)}
for op,operand in [('ADD','1'),('SUB','99'),('MUL','3'),('AND','65535'),('OR','1'),('XOR','-1'),('LSH','5'),('RSH','7'),('ARSH','13')]:
 cases['numeric-'+op]=('    $w1 = AND_ri_32 $w1, -1\n    $r1 = '+op+'_ri $r1, '+operand+'\n    STD $r1, %stack.0, 0\n    $r0 = LDD %stack.0, 0',1)
cases['wrap64']=('    $r1 = MOV_ri -1\n    $r1 = ADD_ri $r1, 1\n    STD $r1, %stack.0, 0\n    $r0 = LDD %stack.0, 0',1)
cases['numeric-rr']=('    $w1 = AND_ri_32 $w1, -1\n    $w2 = AND_ri_32 $w2, -1\n    $r1 = ADD_rr $r1, $r2\n    STD $r1, %stack.0, 0\n    $r0 = LDD %stack.0, 0',1)
cases['unknown-operand']=('    $r1 = MOV_ri 42\n    $r1 = ADD_rr $r1, $r2\n    STD $r1, %stack.0, 0\n    $r0 = LDD %stack.0, 0',0)
rng=random.Random(77);rows=[]
for name,(body,expected) in cases.items():
 original=document('  bb.0:\n'+body+'\n    RET');docs,report=layout_scalar_payloads(original.split('\n---\n'),machine_blocks,register_effects);changed='\n---\n'.join(docs)
 actual=sum(x['full_scalar_components'] for x in report)
 assert actual==expected,(name,report)
 for _ in range(2048):
  initial=[rng.getrandbits(64) for _ in range(11)]
  assert execute(original,initial)==execute(changed,initial),name
 rows.append(dict(case=name,full_scalar_components=actual,executions=2048))
print(json.dumps(dict(status='passed',cases=rows,total_executions=len(rows)*2048)))

for call in ('JAL 1', 'JALX $r5', 'CALL @callee'):
 original=document('  bb.0:\n    $r1 = MOV_ri 42\n    '+call+'\n    STD $r1, %stack.0, 0\n    $r0 = LDD %stack.0, 0\n    RET')
 _,report=layout_scalar_payloads(original.split('\n---\n'),machine_blocks,register_effects)
 assert sum(x['full_scalar_components'] for x in report)==0,call
print('call clobber cases passed: 3')
