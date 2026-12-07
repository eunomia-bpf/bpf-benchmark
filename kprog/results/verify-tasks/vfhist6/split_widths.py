import re
from collections import deque
from verifier_shaping import machine_blocks

def split_width_lifetimes(document):
    head,body=document.split('body:             |',1)
    declarations={int(m[1]):m[0] for m in re.finditer(r'^  - \{ id: (\d+),[^\n]*type: spill-slot, offset: 0, size: 8, alignment: 8,[^\n]*\n(?:[^\n]*\n)*?[^\n]*\}\n',head,re.M)}
    blocks=machine_blocks(body);refs={s:[] for s in declarations};eligible=set(declarations)
    access=re.compile(r'\s*(?:(STD|STW32) (?:killed )?\$[rw]\d+, %stack\.(\d+), 0|(?:dead )?\$[rw]\d+ = (LDD|LDW32) %stack\.(\d+), 0)(?:, debug-location !\d+)?(?: :: .*)?')
    for n,b in blocks.items():
        for i,line in enumerate(b['lines']):
            ss=set(map(int,re.findall(r'%stack\.(\d+)',line))) & eligible
            if not ss:continue
            match=access.fullmatch(line)
            if not match:eligible-=ss;continue
            op=match[1] or match[3];slot=int(match[2] or match[4])
            refs[slot].append((n,i,op))
    eligible={s for s in eligible if {o for _,_,o in refs[s]}=={'STD','LDD','STW32','LDW32'}}
    parents={n:set() for n in blocks}
    for n,b in blocks.items():
        for t in b['successors']:parents[t].add(n)
    additions=[];changes=[];nextid=max(map(int,re.findall(r'^  - \{ id: (\d+),',head,re.M)))+1
    for slot in sorted(eligible):
        operations={}
        for n,i,op in refs[slot]:operations.setdefault(n,[]).append((i,op))
        outgoing=dict.fromkeys(blocks,0);entry=next(iter(blocks));queue=deque(blocks);queued=set(queue)
        while queue:
            n=queue.popleft();queued.remove(n);state=1 if n==entry else 0
            for parent in parents[n]:state|=outgoing[parent]
            for _,op in operations.get(n,[]):
                if op.startswith('ST'):state=2 if op=='STW32' else 4
            if state!=outgoing[n]:
                outgoing[n]=state
                for t in set(blocks[n]['successors'])-queued:queue.append(t);queued.add(t)
        valid=True
        for n,seq in operations.items():
            state=1 if n==entry else 0
            for parent in parents[n]:state|=outgoing[parent]
            for _,op in seq:
                width=2 if op in ('STW32','LDW32') else 4
                if op.startswith('ST'):state=width
                elif state!=width:valid=False
        if not valid:continue
        new=nextid;nextid+=1
        declaration=re.sub(r'id: \d+,',f'id: {new},',declarations[slot],count=1).replace('size: 8,','size: 4,')
        additions.append(declaration)
        for n,i,op in refs[slot]:
            if op in ('STW32','LDW32'):
                blocks[n]['lines'][i]=re.sub(r'%stack\.'+str(slot)+r'(?!\d)',f'%stack.{new}',blocks[n]['lines'][i])
        changes.append(dict(original=slot,narrow=new))
    if not changes:return document,[]
    head=head.replace('stack:\n','stack:\n'+''.join(additions),1)
    return head+'body:             |\n'+'\n'.join(b['label']+'\n'+'\n'.join(b['lines']) for b in blocks.values())+'\n',changes
