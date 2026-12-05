def recompute_frame_bytes(document):
    """Retain private spill provenance for bytes untouched by a partial store."""
    head, body = document.split('body:             |', 1)
    body = re.sub(r'(%stack\.\d+)\.[-\w.]+', r'\1', body)
    access = re.compile(r'\s*(?:(STD|STW32) (?:killed )?\$([rw]\d+), %stack\.(\d+), 0|(STD_imm|STW_imm) (-?\d+), %stack\.(\d+), 0|(?:dead )?\$([rw]\d+) = (LDD|LDW32) %stack\.(\d+), 0)(?:, implicit-def \$r\d+)?(?:, debug-location !\d+)?(?: :: .*)?')
    def parse(line):
        m = access.fullmatch(line)
        if not m: return None
        if m[1]: return 'store', int(m[3]), m[2], 8 if m[1]=='STD' else 4, None
        if m[4]: return 'store', int(m[6]), None, 8 if m[4]=='STD_imm' else 4, int(m[5])
        return 'load', int(m[9]), m[7], 8 if m[8]=='LDD' else 4, None
    eligible = set(int(m[1]) for m in re.finditer(r'^  - \{ id: (\d+),[^\n]*type: (?:default|spill-slot), offset: 0, size: 8, alignment: 8,',head,re.M))
    for line in body.splitlines():
        if not parse(line) or 'volatile' in line:
            eligible -= set(map(int,re.findall(r'%stack\.(\d+)',line)))
    blocks = machine_blocks(body)
    parents = {n:set() for n in blocks}
    for n,b in blocks.items():
        for t in b['successors']: parents[t].add(n)
    zero = ((None,0),)*8
    def constant(value): return tuple((None,(value>>(8*i))&255) for i in range(8))
    def transfer(n,incoming,collect=False):
        state,regs = map(dict,incoming)
        for ix,line in enumerate(blocks[n]['lines']):
            item = parse(line)
            if item:
                kind,slot,reg,width,imm = item
                key = int(reg[1:]) if reg else None
                if kind=='load':
                    regs.pop(key,None)
                    if slot in eligible:
                        values = state.get(slot,(None,)*8)
                        values = tuple(v if v is not None else (slot,i) for i,v in enumerate(values))
                        state[slot] = values
                        regs[key] = values[:width]+zero[:8-width]
                        if collect: candidates[n,ix] = (slot,reg,width,values[:width])
                else:
                    values = regs.get(key,(None,)*8) if reg else constant(imm)
                    if slot in eligible:
                        overwritten = {(slot,i) for i in range(width)}
                        # An equivalent surviving byte is a valid alternate root.
                        alternatives = {}
                        for s,vs in sorted(state.items()):
                            for i,v in enumerate(vs):
                                if v in overwritten and (s!=slot or i>=width): alternatives.setdefault(v,(s,i))
                        def retarget(v): return alternatives.get(v) if v in overwritten else v
                        state = {s:tuple(retarget(v) for v in vs) for s,vs in state.items()}
                        regs = {r:tuple(retarget(v) for v in vs) for r,vs in regs.items()}
                        values = tuple(retarget(v) for v in values[:width])
                        values = tuple(v if v is not None else (slot,i) for i,v in enumerate(values))
                        old = state.get(slot,(None,)*8)
                        state[slot] = values+old[width:]
                        if key is not None: regs[key] = values + regs.get(key,(None,)*8)[width:]
                continue
            move = re.match(r'\s*\$([rw]\d+) = MOV_rr(?:_32)? (?:killed )?\$([rw]\d+)(?:,|$)',line)
            imm = re.match(r'\s*\$([rw]\d+) = MOV_ri(?:_32)? (-?\d+)(?:,|$)',line)
            value = regs.get(int(move[2][1:])) if move else constant(int(imm[2])) if imm else None
            m = move or imm
            _,defined = register_effects(line)
            for r in defined: regs.pop(r,None)
            if m and value:
                width = 4 if m[1][0]=='w' else 8
                regs[int(m[1][1:])] = value[:width]+zero[:8-width]
            if re.search(r'\b(?:CALL|JAL|INLINEASM)\b',line): regs.clear()
        return state,regs
    after = {n:None for n in blocks}
    entry = next(iter(blocks))
    def incoming(n):
        states = [after[p] for p in parents[n] if after[p] is not None]
        if n==entry or not states:return {},{}
        result=[]
        for i in (0,1):
            merged={}
            for k,vs in states[0][i].items():
                vals=tuple(v if all(t[i].get(k,(None,)*8)[j]==v for t in states[1:]) else None for j,v in enumerate(vs))
                if any(v is not None for v in vals):merged[k]=vals
            result.append(merged)
        return tuple(result)
    queue,queued=deque(blocks),set(blocks)
    while queue:
        n=queue.popleft();queued.remove(n)
        result=transfer(n,incoming(n))
        if result!=after[n]:
            after[n]=result
            for t in set(blocks[n]['successors'])-queued:queue.append(t);queued.add(t)
    candidates={}
    for n in blocks:transfer(n,incoming(n),True)
    # Register liveness permits a temporary only when its old value is dead.
    live={n:set() for n in blocks}
    changed=True
    while changed:
        changed=False
        for n,b in reversed(list(blocks.items())):
            cur=set().union(*(live[t] for t in b['successors']))
            for line in reversed(b['lines']):
                used,defined=register_effects(line);cur=(cur-defined)|used
            if cur!=live[n]:live[n]=cur;changed=True
    counts=dict(recomputed=0,composite=0,partial_writes=0)
    def render(values,reg):
        width=len(values)
        if all(v is not None and v[0] is None for v in values):
            val=sum(v[1]<<(8*i) for i,v in enumerate(values))
            if val>=1<<(width*8-1):val-=1<<(width*8)
            if -(1<<31)<=val<1<<31:return [f'    ${reg} = MOV_ri'+('_32' if width==4 else '')+f' {val}']
        if values and values[0] is not None:
            root,offset=values[0]
            if root is not None and offset in (0,4) and values==tuple((root,offset+i) for i in range(width)) and offset+width<=8:
                return [f'    ${reg} = '+('LDD' if width==8 else 'LDW32')+f' %stack.{root}, {offset}']
        return None
    for n,b in blocks.items():
        cur=set().union(*(live[t] for t in b['successors']));out=[]
        for ix in reversed(range(len(b['lines']))):
            line=b['lines'][ix];candidate=candidates.get((n,ix));replacement=None
            if candidate:
                slot,reg,width,values=candidate
                if all(v is not None and v[0]!=slot for v in values):
                    replacement=render(values,reg)
                    if replacement is None and width==8:
                        free=set(range(10))-cur-{int(reg[1:])}
                        if free:
                            tmp=min(free);low=render(values[:4],'w'+reg[1:]);high=render(values[4:],'w'+str(tmp))
                            if low and high:
                                replacement=low+high+[f'    $r{tmp} = LSH_ri killed $r{tmp}, 32',f'    ${reg} = OR_rr killed ${reg}, killed $r{tmp}'];counts['composite']+=1
                    if replacement:counts['recomputed']+=1
            out[0:0]=replacement or [line]
            used,defined=register_effects(line);cur=(cur-defined)|used
        b['lines']=out
    body='\n'.join(b['label']+'\n'+'\n'.join(b['lines']) for b in blocks.values())+'\n'
    return head+'body:             |'+body,counts
