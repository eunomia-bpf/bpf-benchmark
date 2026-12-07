import re
from collections import deque
from verifier_shaping import machine_blocks
def reuse_frame_storage(document):
    """Reuse direct private frame cells across disjoint machine lifetimes."""
    head, body = document.split('body:             |', 1)
    declarations = {int(m[1]): m[0] for m in re.finditer(
        r'^  - \{ id: (\d+),[^\n]*type: (?:default|spill-slot), offset: 0, size: [48], alignment: [48],[^\n]*\n(?:[^\n]*\n)*?[^\n]*\}\n',head,re.M)}
    access = re.compile(r'\s*(?:(?:(?:STD|STW32) (?:killed )?\$[rw]\d+|(?:STD_imm|STW_imm) -?\d+), %stack\.(\d+), 0|(?:dead )?\$[rw]\d+ = (?:LDD|LDW32) %stack\.(\d+), 0)(?:, debug-location !\d+)?(?: :: .*)?')
    eligible = set(declarations)
    observed = set()
    sizes={slot:int(re.search(r'size: (\d+)',declaration)[1]) for slot,declaration in declarations.items()}
    for line in body.splitlines():
        refs = set(map(int,re.findall(r'%stack\.(\d+)',line)))
        if not refs:continue
        match = access.fullmatch(line)
        if match and all(sizes.get(slot, 0) >= (8 if re.search(r'\b(?:STD|STD_imm|LDD)\b',line) else 4) for slot in refs):observed |= refs
        else:eligible -= refs
    slots = sorted(eligible & observed)
    if len(slots)<2:return document,[]
    bits={slot:1<<i for i,slot in enumerate(slots)}
    blocks=machine_blocks(body)
    effects={};uses={};kills={};parents={n:set() for n in blocks}
    for number,b in blocks.items():
        sequence=[];read=written=0
        for line in b['lines']:
            match=access.fullmatch(line)
            if not match:continue
            slot=int(match[1] or match[2]);bit=bits.get(slot,0)
            if not bit:continue
            store=match[1] is not None
            full = store and (sizes[slot]==4 or line.lstrip().startswith(('STD ','STD_imm ')))
            sequence.append((store,full,bit))
            if full:written|=bit
            elif not store:read|=bit & ~written
        effects[number]=sequence;uses[number]=read;kills[number]=written
        for target in b['successors']:parents[target].add(number)
    before=dict.fromkeys(blocks,0);after=dict(before);queue=deque(blocks);queued=set(queue)
    while queue:
        number=queue.popleft();queued.remove(number)
        live=0
        for target in blocks[number]['successors']:live|=before[target]
        after[number]=live;incoming=uses[number]|(live & ~kills[number])
        if incoming!=before[number]:
            before[number]=incoming
            for parent in parents[number]-queued:queue.append(parent);queued.add(parent)
    neighbors=[0]*len(slots)
    def connect(bit,others):
        others &= ~bit;neighbors[bit.bit_length()-1]|=others
        while others:
            other=others & -others;others-=other
            neighbors[other.bit_length()-1]|=bit
    for number,sequence in effects.items():
        live=after[number]
        for store,full,bit in reversed(sequence):
            connect(bit,live)
            live=(live & ~bit) if full else live if store else (live|bit)
    # A read without a full reaching definition keeps its original private slot.
    full_mask=(1<<len(slots))-1
    initialized=dict.fromkeys(blocks,full_mask)
    queue=deque(blocks);queued=set(queue)
    entry=next(iter(blocks))
    while queue:
        number=queue.popleft();queued.remove(number)
        incoming=full_mask if parents[number] and number!=entry else 0
        for parent in parents[number]:incoming &= initialized[parent]
        outgoing=incoming|kills[number]
        if outgoing!=initialized[number]:
            initialized[number]=outgoing
            for target in set(blocks[number]['successors'])-queued:queue.append(target);queued.add(target)
    unknown=0
    for number,sequence in effects.items():
        current=full_mask if parents[number] and number!=entry else 0
        for parent in parents[number]:current &= initialized[parent]
        for store,full,bit in sequence:
            if full:current|=bit
            elif not store and not current & bit:unknown|=bit
    while unknown:
        bit=unknown & -unknown;unknown-=bit;connect(bit,full_mask)
    from graphsolve import place
    placed=place(slots,sizes,neighbors)
    nextid=max(map(int,re.findall(r'^  - \{ id: (\d+),',head,re.M)))+1
    cells={off//8:nextid+k for k,off in enumerate(sorted(set(off//8 for off in placed.values())))}
    # Physical cells are whole words; four-byte values may use either half.
    cells={word:nextid+k for k,word in enumerate(sorted({off//8 for off in placed.values()}))}
    template=declarations[slots[0]]
    definitions=[]
    for word,new in cells.items():
        d=re.sub(r'id: \d+,',f'id: {new},',template,count=1)
        d=re.sub(r'size: [48], alignment: [48],','size: 8, alignment: 8,',d)
        definitions.append(d)
    mapping={slots[i]:(cells[off//8],off%8) for i,off in placed.items()}
    for s in slots:head=head.replace(declarations[s],'',1)
    head=head.replace('stack:\n','stack:\n'+''.join(definitions),1)
    body=re.sub(r'%stack\.(\d+), 0',lambda m: '%stack.'+m[1]+', '+str(mapping[int(m[1])][1]) if int(m[1]) in mapping else m[0],body)
    body=re.sub(r'%stack\.(\d+)',lambda m:'%stack.'+str(mapping[int(m[1])][0]) if int(m[1]) in mapping else m[0],body)
    return head+'body:             |'+body,[dict(slot=s,storage=t,offset=o) for s,(t,o) in mapping.items()]
