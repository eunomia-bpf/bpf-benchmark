"""Conservative paired reaching-store evidence for retained private-cell reads."""
from pathlib import Path
from functools import lru_cache
from collections import Counter, deque
import json, re, hashlib, argparse
ap=argparse.ArgumentParser()
ap.add_argument('--source',type=Path,required=True)
ap.add_argument('--output',type=Path,required=True)
ap.add_argument('--graph',type=Path,required=True)
ap.add_argument('--all-loads',action='store_true')
ap.add_argument('--tag-only',action='store_true')
ap.add_argument('--open-loads',action='store_true')
a=ap.parse_args()
J=json.loads(a.source.read_text()); D=J['defs']
B={int(k) if k!='null' else None:v for k,v in J['blocks'].items()}
def op(v):
    return D.get(v, {}).get('operation', '').split(', !')[0]

@lru_cache(None)
def bits(v, lo=0, width=4):
    mask = (1 << width) - 1
    if re.fullmatch('-?\\d+', v):
        return ('constant', int(v) >> lo & mask)
    s = op(v)
    m = re.fullmatch('(and|or|xor)(?: disjoint)? i\\d+ (.*), (.*)', s)
    if m:
        a, b = (bits(m[2], lo, width), bits(m[3], lo, width))
        if a[0] == 'constant' and b[0] == 'constant':
            return ('constant', {'and': a[1] & b[1], 'or': a[1] | b[1], 'xor': a[1] ^ b[1]}[m[1]])
        if a[0] == 'constant':
            a, b = (b, a)
        if b[0] == 'constant':
            if m[1] == 'and' and b[1] == mask or (m[1] in ('or', 'xor') and b[1] == 0):
                return a
            if m[1] == 'and' and b[1] == 0:
                return ('constant', 0)
            if m[1] == 'or' and b[1] == mask:
                return ('constant', mask)
        return (m[1], a, b)
    m = re.fullmatch('(lshr|shl)(?: nuw| nsw| exact)* i\\d+ (%[\\w.]+), (\\d+)', s)
    if m:
        origin = lo + (int(m[3]) if m[1] == 'lshr' else -int(m[3]))
        if origin >= 0:
            return bits(m[2], origin, width)
        if origin + width <= 0:
            return ('constant', 0)
    m = re.fullmatch('(trunc|zext|sext)(?: nneg)? i(\\d+) (%[\\w.]+) to i\\d+', s)
    if m:
        if lo + width <= int(m[2]):
            return bits(m[3], lo, width)
        if m[1] == 'zext' and lo >= int(m[2]):
            return ('constant', 0)
    m = re.fullmatch('freeze i\\d+ (%[\\w.]+)', s)
    if m:
        return bits(m[1], lo, width)
    m = re.fullmatch('select i1 (%[\\w.]+), i\\d+ (.*), i\\d+ (.*)', s)
    if m:
        a, b = (bits(m[2], lo, width), bits(m[3], lo, width))
        if a == b:
            return a
    m = re.fullmatch('load volatile i\\d+, ptr (%[\\w.]+), align \\d+', s)
    if m:
        return ('load', m[1], lo, width, v)
    return ('value', v, lo, width)

parents={n:set() for n in B}
for block,lines in B.items():
    for line in lines:
        if line.startswith(('br ','switch ','i64 ','i32 ','i16 ','i8 ')):
            for target in re.findall(r'label %(\d+)',line): parents[int(target)].add(block)

@lru_cache(None)
def events(cell,packed,shift):
    ps={}; ts={}; uses=Counter(); escapes=[]
    for block,lines in B.items():
        for i,line in enumerate(lines):
            if re.search(re.escape(cell)+r'(?![\w.])',line):
                m=re.fullmatch(r'store volatile ptr (.*), ptr '+re.escape(cell)+r', align 8(?:,.*)?',line)
                if m:
                    ps.setdefault(block,[]).append((i,m[1])); uses['stores']+=1
                elif re.fullmatch(r'%[\w.]+ = load volatile ptr, ptr '+re.escape(cell)+r', align 8(?:,.*)?',line): uses['loads']+=1
                elif line.startswith((cell+' = alloca ','call void @llvm.lifetime.')): uses['lifetime_or_alloca']+=1
                else: escapes.append([block,i,line])
            m=re.fullmatch(r'store(?: volatile)? i64 (.*), ptr '+re.escape(packed)+r', align 8(?:,.*)?',line)
            if m:
                nibble=bits(m[1],shift,4)
                if nibble[:4]!=('load',packed,shift,4):
                    ts.setdefault(block,[]).append((i,m[1],nibble))
    return ps,ts,uses,escapes

def frontier(value,tag):
    cell=re.fullmatch(r'load volatile ptr, ptr (%[\w.]+), align 8',op(value))[1]
    assert tag[0]=='load'
    packed,shift,_,tag_value=tag[1:]
    block=D[value]['block']; lines=B[block]
    pi=next(i for i,l in enumerate(lines) if l.startswith(value+' ='))
    ti=next(i for i,l in enumerate(lines) if l.startswith(tag_value+' ='))
    assert D[tag_value]['block']==block and ti<pi
    ps,ts,uses,escapes=events(cell,packed,shift)
    assert not escapes
    assert not any(ti<i<pi for i,_ in ps.get(block,[]))
    # Explore one shared CFG path while finding the latest payload and tag.
    # The chosen stores remain paired; no cross product of separate frontiers.
    todo=deque([(block,ti,None,None)]); seen=set(); pairs=set(); gaps=[]
    while todo:
        node,limit,p,t=todo.popleft(); key=(node,limit,p,t)
        if key in seen: continue
        seen.add(key)
        pe=[(i,v) for i,v in ps.get(node,[]) if i<limit]
        te=[(i,v,n) for i,v,n in ts.get(node,[]) if i<limit]
        if p is None and pe: p=(node,pe[-1][0])
        if t is None and te: t=(node,te[-1][0])
        if p is not None and t is not None: pairs.add((p,t)); continue
        if not parents[node]: gaps.append((node,p,t))
        for prev in parents[node]: todo.append((prev,len(B[prev]),p,t))
    rows=[]
    for p,t in sorted(pairs,key=str):
        payload=next(v for i,v in ps[p[0]] if i==p[1])
        tv,nibble=next((v,n) for i,v,n in ts[t[0]] if i==t[1])
        rows.append(dict(payload_store=p,payload=payload,tag_store=t,tag_value=tv,nibble=nibble,
                         same_block=p[0]==t[0],payload_definition=D.get(payload)))
    return dict(value=value,cell=cell,tag=tag,block=block,uses=dict(uses),escapes=escapes,
                visited=len(seen),entries_without_pair=gaps,pairs=rows,
                tag_counts=dict(Counter(str(r['nibble']) for r in rows)))

prior=json.loads(a.graph.read_text())
if a.tag_only:
    tags={tuple(n['tag']) for n in prior['nodes'] if n['tag'][0]=='load'}
    rows=[]
    for tag in sorted(tags,key=str):
        _,packed,shift,width,value=tag
        _,ts,_,_=events('%unused',packed,shift)
        block=D[value]['block']; limit=next(i for i,l in enumerate(B[block]) if l.startswith(value+' ='))
        todo=deque([(block,limit)]);seen=set();reached={};gaps=[]
        while todo:
            n,lim=todo.popleft()
            if (n,lim) in seen: continue
            seen.add((n,lim)); stores=[r for r in ts.get(n,[]) if r[0]<lim]
            if stores:
                i,v,nibble=stores[-1];reached[(n,i)]=dict(block=n,index=i,value=v,nibble=nibble)
            else:
                if not parents[n]:gaps.append(n)
                todo.extend((p,len(B[p])) for p in parents[n])
        rows.append(dict(tag=tag,stores=list(reached.values()),entries_without_store=gaps,visited=len(seen)))
    a.output.write_text(json.dumps(dict(source_sha256=hashlib.sha256(a.source.read_bytes()).hexdigest(),tags=rows),indent=2)+'\n')
    print('tag frontiers',len(rows),'gaps',sum(bool(r['entries_without_store']) for r in rows))
    raise SystemExit(0)
wanted=['%.0..0..0..0.613','%.0..0..0..0.1401']
if a.all_loads or a.open_loads:
    wanted=sorted({n['payload'] for n in prior['nodes'] if (not a.open_loads or n['status']=='open full-width value') and re.fullmatch(r'load volatile ptr, ptr (%[\w.]+), align 8',op(n['payload']))})
rows=[]
unsupported=[]
for value in wanted:
    tags={tuple(n['tag']) for n in prior['nodes'] if n['payload']==value}
    tag_blocks={D[t[4]]['block'] for t in tags if t[0]=='load'}
    if len(tags)!=1 or tag_blocks!={D[value]['block']}:
        unsupported.append(dict(value=value,tags=sorted(tags,key=str))); continue
    f=frontier(value,tags.pop()); rows.append(f)
    if len(rows)%100==0 or len(wanted)<10:
        print('frontiers',len(rows),'of',len(wanted),flush=True)
a.output.write_text(json.dumps(dict(request='post-LSEu4v',source_sha256=hashlib.sha256(a.source.read_bytes()).hexdigest(),frontiers=rows,unsupported=unsupported,equality_proved=False,interval_proved=False),indent=2)+'\n')
