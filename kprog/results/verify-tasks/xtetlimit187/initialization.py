"""Explore the native initialization region with exact affine constants.

The entry identifies the buffer and data maps and the native stack. Unknown
branches explore both edges; exact comparisons select their native successor.
This local analysis supplies no fact to the production lowering state.
"""
import json, re, sys
from collections import deque
from pathlib import Path
ROOT=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit187')
RAW=Path('/workspaces/kprog-raw/xtetlimit187')
sys.path.insert(0,str(ROOT/'kprog/x86'))
import trusted_specializer as sp
isa=sp.gen
program=json.loads(Path('/workspaces/kprog-raw/xtetlimit185/native-program.json').read_text())
body={int(r['pc'],16):r for r in program}
following={int(a['pc'],16):int(b['pc'],16) for a,b in zip(program,program[1:])}
FULL=(1<<64)-1

def reg(arg):
    return isa.reg_info(arg)
def read(arg, registers, memory):
    parsed=reg(arg)
    if parsed:
        name,width,shift=parsed; value=registers.get(name)
        if value is None:return None
        root,n=value
        if width<64:
            if root is not None:return None
            n=n>>shift & ((1<<width)-1)
        return root,n
    if isa.is_int(arg):return None,isa.parse_int(arg)&FULL
    if isa.is_mem(arg):
        at=address(arg,registers)
        width=isa.operand_width(arg,64)
        return memory.get((*at,width)) if at else None
    return None

def address(arg,registers):
    base,index,scale,disp=isa.parse_mem_terms(arg)
    if disp>=1<<63:disp-=1<<64
    value=registers.get(base)
    if value is None:return None
    root,n=value
    if index!='X86_REG_NONE':
        ix=registers.get(index)
        if ix is None or ix[0] is not None:return None
        n+=ix[1]<<scale
    return root,n+disp

def plus(a,b,subtract=False):
    if a is None or b is None:return None
    if b[0] is None:return a[0],(a[1]+(-b[1] if subtract else b[1]))&FULL
    if subtract and a[0]==b[0]:return None,(a[1]-b[1])&FULL
    return None

def invalidate(memory,at,size):
    if at is None:memory.clear();return
    root,start=at
    for key in list(memory):
        kroot,kstart,width=key
        if kroot==root and kstart<start+size and start<kstart+width//8:del memory[key]

def write(arg,value,registers,memory):
    parsed=reg(arg)
    if parsed:
        name,width,shift=parsed
        if width<64:
            value=(None,value[1]&((1<<width)-1)) if value is not None and value[0] is None and shift==0 and width==32 else None
        registers[name]=value;return
    if isa.is_mem(arg):
        at=address(arg,registers);width=isa.operand_width(arg,64)
        invalidate(memory,at,width//8)
        if at is not None and value is not None:memory[(*at,width)]=value

queue=deque([(0x45b,{'X86_R13':('buffer',0),'X86_R14':('data',0),'X86_RSP':('stack',0)}, {},None)])
seen=set();final=[];exits=[];helper_writes=[]
while queue:
    pc,regs,mem,comparison=queue.popleft()
    key=(pc,repr(sorted(regs.items())),repr(sorted(mem.items())),repr(comparison))
    if key in seen:continue
    seen.add(key)
    if pc==0x62f:
        final.append(dict(pointer=mem.get(('stack',0x70,64)),count=mem.get(('stack',0x78,32)),base=mem.get(('stack',0x50,64))));continue
    if pc<0x45b or pc>0x62b or pc not in body:
        exits.append(hex(pc));continue
    row=body[pc];op=row['op'];args=row['args'];regs=dict(regs);mem=dict(mem)
    nxt=following[pc]
    if op in ('mov','movabs'):write(args[0],read(args[1],regs,mem),regs,mem)
    elif op=='lea':write(args[0],address(args[1],regs),regs,mem)
    elif op in ('add','sub'):
        write(args[0],plus(read(args[0],regs,mem),read(args[1],regs,mem),op=='sub'),regs,mem);comparison=None
    elif op=='xor' and len(args)==2 and args[0]==args[1]:write(args[0],(None,0),regs,mem);comparison=None
    elif op in ('cmp','test'):
        a,b=(read(arg,regs,mem) for arg in args)
        comparison=(op,a,b,reg(args[0])[1] if reg(args[0]) else 64)
    elif op=='call':
        at=regs.get('X86_RDI');size=regs.get('X86_RSI')
        if row['helper']=='bpf_probe_read_user':
            if size is not None and size[0] is None:
                invalidate(mem,at,size[1]);helper_writes.append((hex(pc),at,size[1]))
            else:mem.clear()
        elif row['helper']!='bpf_get_current_task':mem.clear()
        for name in ('RAX','RCX','RDX','RSI','RDI','R8','R9','R10','R11'):regs['X86_'+name]=None
        comparison=None
    elif op.startswith('j'):
        target=int(args[0].split()[0],16);take=None
        if op=='jmp':take=True
        elif comparison:
            kind,a,b,width=comparison
            if a is not None and b is not None and a[0] is None and b[0] is None:
                mask=(1<<width)-1;x=a[1]&mask;y=b[1]&mask
                sx=x-(1<<width) if x>>(width-1) else x
                sy=y-(1<<width) if y>>(width-1) else y
                if kind=='cmp':take={'je':x==y,'jne':x!=y,'jg':sx>sy,'jge':sx>=sy,'jl':sx<sy,'jle':sx<=sy,'ja':x>y,'jae':x>=y,'jb':x<y,'jbe':x<=y}.get(op)
                elif op in ('je','jne'):take=((x&y)==0) == (op=='je')
        if take is not False:queue.append((target,regs,mem,comparison))
        if take is not True:queue.append((nxt,regs,mem,comparison))
        continue
    elif args and reg(args[0]):write(args[0],None,regs,mem);comparison=None
    else:comparison=None
    queue.append((nxt,regs,mem,comparison))
unique={json.dumps(row,sort_keys=True) for row in final}
report=dict(entry_assumptions={'r13':'buffer_heap_map value','r14':'data map value','rsp':'native stack'},
            explored_states=len(seen),initialization_states=[json.loads(v) for v in sorted(unique)],
            exits=sorted(set(exits)),helper_output_ranges=sorted(set(helper_writes)),
            scope='Local initialization analysis only; no fact exported to State or lowering.')
(RAW/'initialization.json').write_text(json.dumps(report,indent=2)+'\n')
print('initialization states:',len(unique),'explored:',len(seen),'other exits:',sorted(set(exits)))
for value in sorted(unique):print(value)
