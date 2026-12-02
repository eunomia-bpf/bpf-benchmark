"""Count native/B control-flow components and retained B branch source records."""
import collections,hashlib,importlib.util,json,struct,sys
from pathlib import Path
from elftools.elf.elffile import ELFFile
ROOT=Path('/workspaces/repository'); sys.path.insert(0,str(ROOT/'kprog'))
sp=importlib.util.spec_from_file_location('trusted_x86',ROOT/'kprog/x86/trusted_specializer.py')
m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
p=Path(sys.argv[1]);out=Path(sys.argv[2])
ins,functions,exit,ro=m.gen.parse_native_linked_program('trusted_x86',p)
ins=[*ins,*(i for fn in functions.values() for i in fn)]
edges={i.addr:[] for i in ins}
for n,i in enumerate(ins):
    follow=[ins[n+1].addr] if n+1<len(ins) else []
    if i.mnemonic.startswith('ret'):continue
    if i.mnemonic.startswith('j'):
        target=m.gen.branch_target(i.operands[0]) if m.gen.has_direct_branch_target(i.operands[0]) else None
        edges[i.addr]=([target] if target in edges else [])+(follow if i.mnemonic!='jmp' else [])
    else:edges[i.addr]=follow

def cycles(edges):
    reverse={n:[] for n in edges}
    for n,ss in edges.items():
        for t in ss:reverse[t].append(n)
    seen=set();order=[]
    for n in edges:
        todo=[(n,False)]
        while todo:
            at,done=todo.pop()
            if done:order.append(at)
            elif at not in seen:
                seen.add(at);todo.append((at,True));todo.extend((t,False) for t in edges[at] if t not in seen)
    seen=set();result=[]
    for n in reversed(order):
        if n in seen:continue
        component=set();todo=[n]
        while todo:
            at=todo.pop()
            if at in seen:continue
            seen.add(at);component.add(at);todo.extend(reverse[at])
        if len(component)>1 or n in edges[n]:result.append(sorted(component))
    return result

with (p/'trusted_x86.bpf.o').open('rb') as stream:
    elf=ELFFile(stream);progs={s.name:s.data() for s in elf.iter_sections() if s['sh_flags']&4 and s.data()}
    b=elf.get_section_by_name('.BTF').data();x=elf.get_section_by_name('.BTF.ext').data()
h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
def string(n):return strings[n:strings.index(b'\0',n)].decode()
h=struct.unpack_from('<HBBIIIIIII',x);at=h[3]+h[6];end=at+h[7];size=struct.unpack_from('<I',x,at)[0];at+=4;info={}
while at<end:
    sec,n=struct.unpack_from('<II',x,at);at+=8;records={}
    for _ in range(n):
        off,fn,line,col=struct.unpack_from('<IIII',x,at);at+=size
        records[off]=(string(fn),string(line),col>>10)
    info[string(sec)]=records
sources=collections.Counter();bc={};slots=0
for section,code in progs.items():
    context=('','',0);graph={n:[] for n in range(0,len(code),8)};slots+=len(graph)
    for at in graph:
        context=info.get(section,{}).get(at,context)
        op,reg,off,imm=struct.unpack_from('<BBhi',code,at)
        follow=[at+8] if at+8 in graph else []
        if op==0x18:graph[at]=[at+16] if at+16 in graph else [];continue
        if op&7 in (5,6) and op&0xf0 not in (0x80,0x90):
            target=at+8+(imm if op==0x06 else off)*8
            graph[at]=([target] if target in graph else [])+(follow if op&0xf0 else [])
            if op&0xf0:sources[context[1]]+=1
        elif op&7 in (5,6) and op&0xf0==0x90:continue
        else:graph[at]=follow
    bc[section]=cycles(graph)
r=dict(program_dir=str(p),native_proof_sha256=hashlib.sha256((p/'trusted_x86.proof.o').read_bytes()).hexdigest(),
    b_sha256=hashlib.sha256((p/'trusted_x86.bpf.o').read_bytes()).hexdigest(),native_instructions=len(ins),
    native_conditional_branches=sum(i.mnemonic.startswith('j') and i.mnemonic!='jmp' for i in ins),native_cyclic_components=cycles(edges),
    b_instruction_slots=slots,b_conditional_branches=sum(sources.values()),b_cyclic_components=bc,
    b_branches_in_native_jcc_handler=sum(n for s,n in sources.items() if 'X86_SIM_X86_JCC(' in s),
    b_branch_source_counts=[dict(source=s,count=n) for s,n in sources.most_common()])
out.write_text(json.dumps(r,indent=2)+'\n')
print({k:v for k,v in r.items() if k not in ('b_branch_source_counts',)})
