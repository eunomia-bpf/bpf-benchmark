"""Execute each native update over affine intervals of every u32 name."""
import hashlib
import json
from pathlib import Path

R=Path('/workspaces/kprog-raw/copyhelper161')
P=Path('/workspaces/kprog-raw/copyhelper159')
aliases={}
for q,d,b in [('rax','eax','al'),('rcx','ecx','cl'),('rdx','edx','dl'),('rsi','esi','sil'),('rdi','edi','dil'),('rbp','ebp','bpl'),('r8','r8d','r8b'),('r9','r9d','r9b'),('r12','r12d','r12b'),('r13','r13d','r13b'),('r15','r15d','r15b')]:
    aliases.update({q:(q,64),d:(q,32),b:(q,8)})
def plus(a,b,sign=1):return (a[0]+sign*b[0],a[1]+sign*b[1])
class Machine:
    def __init__(self,lo,hi,remaining,kind):
        self.lo,self.hi=lo,hi
        self.reg={}
        self.remaining=remaining
        self.stored=None
        self.flags=None
        self.kind=kind
        if kind=='main':self.reg.update(rbp=(1,0),r13=(0,remaining),r15=(0,remaining),r12=(0,0))
        else:self.reg.update(r15=(1,0),r8=(0,remaining),rdi=(0,0))
    def bounds(self,v):return tuple(sorted([v[0]*self.lo+v[1],v[0]*self.hi+v[1]]))
    def normalize(self,v,width):
        lo,hi=self.bounds(v);mod=1<<width
        assert lo//mod==hi//mod,('interval crosses modular boundary',v,width,self.lo,self.hi)
        return (v[0],v[1]-(lo//mod)*mod)
    def read(self,operand):
        if operand.startswith('DWORD PTR'):
            assert operand=='DWORD PTR [rbx+0x38]'
            return (0,self.remaining)
        if operand in aliases:
            reg,width=aliases[operand]
            return self.normalize(self.reg[reg],width)
        return (0,int(operand,0))
    def write(self,dst,value):
        if dst.startswith('DWORD PTR'):
            assert dst in {'DWORD PTR [rbx+0x38]','DWORD PTR [rsp+0x68]'}
            self.stored=self.normalize(value,32)
            return
        reg,width=aliases[dst]
        v=self.normalize(value,width)
        if width==8:
            old=self.reg[reg]
            low=self.normalize(old,8)
            self.reg[reg]=plus(plus(old,low,-1),v)
        else:self.reg[reg]=v
    def branch(self,condition):
        raw,kind,width=self.flags
        lo,hi=self.bounds(raw)
        if condition=='a' and kind=='sub':
            assert hi<=0 or lo>0,('split required for zero',raw,self.lo,self.hi)
            return lo>0
        if kind=='add':
            assert hi<(1<<width) and lo>=0
            carry=False
        else:
            assert hi<0 or lo>=0,('split required',raw,self.lo,self.hi)
            carry=hi<0
        if condition=='b':return carry
        assert condition=='a'
        assert hi==0 or lo>0
        return not carry and lo>0
    def execute(self,body):
        at={int(i['pc'],16):n for n,i in enumerate(body)}
        n=0
        while n<len(body):
            i=body[n];op=i['op'];a=i['args'];n+=1
            if op=='mov':self.write(a[0],self.read(a[1]))
            elif op=='xor':
                assert a[0]==a[1]
                self.write(a[0],(0,0));self.flags=((0,0),'add',aliases[a[0]][1])
            elif op in {'sub','add','cmp'}:
                raw=plus(self.read(a[0]),self.read(a[1]),-1 if op in {'sub','cmp'} else 1)
                width=aliases[a[0]][1]
                self.flags=(raw,'sub' if op in {'sub','cmp'} else 'add',width)
                if op!='cmp':self.write(a[0],raw)
            elif op=='cmovb':
                if self.branch('b'):self.write(a[0],self.read(a[1]))
            elif op=='setb':self.write(a[0],(0,int(self.branch('b'))))
            elif op in {'ja','jb'}:
                if self.branch(op[1:]):
                    dest=int(a[0].split()[0],16)
                    assert dest in at,('native error edge reached',i,self.lo,self.hi,self.remaining)
                    n=at[dest]
            else:raise AssertionError(i)
        return self.reg['r15' if self.kind=='main' else 'r8'],self.stored

cases={}
inputs={}
for kind,file,lo,hi in [('main','native-instructions.json',0xf38,0xf63),('callback','native-functions.json',0x4b46,0x4b86)]:
    raw=(P/file).read_bytes()
    inputs[file]=hashlib.sha256(raw).hexdigest()
    body=[i for i in json.loads(raw) if lo<=int(i['pc'],16)<=hi]
    if kind=='main':
        assert next(i for i in body if i['pc']=='0xf52')['args']==['r15','r12']
    else:assert body[0]['args']==['r8','rdi']
    count=coverage=0
    for remaining in range(4097):
        for a,b in [(0,remaining-1),(remaining,remaining),(remaining+1,(1<<32)-1)]:
            if a>b:continue
            machine=Machine(a,b,remaining,kind)
            offset,length=machine.execute(body)
            expect=(-1,remaining-1) if b<remaining else (0,0)
            assert machine.bounds(plus(offset,expect,-1))==(0,0),(kind,remaining,a,b,offset,length,expect)
            assert machine.bounds(plus(length,expect,-1))==(0,0),(kind,remaining,a,b,offset,length,expect)
            lower,upper=machine.bounds(offset)
            assert 0<=lower<=upper<=4095
            coverage+=b-a+1;count+=1
    assert coverage==4097*(1<<32)
    cases[kind]=dict(affine_regions=count,u32_name_remaining_pairs=coverage,native_instructions=len(body))
report=dict(task='copyhelper161',input_sha256=inputs,checks=cases,
    pointer_cancellation='((base+remaining) mod 2^64 - base) mod 2^64 == remaining for 0<=remaining<=4096',
    scope='Update arithmetic with bounded input relation. Memory identity, initialization and CFG entry/exit are separate obligations.')
(R/'symbolic-update-proof.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(cases,sort_keys=True))
