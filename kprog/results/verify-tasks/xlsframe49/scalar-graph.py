"""Expand paired private-cell reads without assuming scalar offset bounds."""
from pathlib import Path
from functools import lru_cache
from collections import deque,Counter
import re,json,hashlib,argparse
ap=argparse.ArgumentParser()
ap.add_argument('--source',type=Path,required=True)
ap.add_argument('--frontiers',type=Path,required=True)
ap.add_argument('--output',type=Path,required=True)
ap.add_argument('--tags',type=Path)
a=ap.parse_args()
J=json.loads(a.source.read_text()); D=J['defs']; select_eliminations=set()
F=json.loads(a.frontiers.read_text())
assert F['source_sha256']==hashlib.sha256(a.source.read_bytes()).hexdigest()
frontiers={f['value']:f for f in F['frontiers']}
tag_exclusions=set()
if a.tags:
    T=json.loads(a.tags.read_text()); assert T['source_sha256']==F['source_sha256']
    tag_exclusions={tuple(r['tag']) for r in T['tags'] if not r['entries_without_store'] and all(s['nibble'][0]=='constant' and s['nibble'][1]!=4 for s in r['stores'])}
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

def phi(v):
    return {int(p): x for x, p in re.findall('\\[ (.*?), %(\\d+) \\]', op(v))} if op(v).startswith('phi ') else None

def unf(v):
    while op(v).startswith('freeze '):
        v = op(v).split()[2]
    return v

def canonical(tag, payload):
    if tag[0] == 'value':
        tag = bits(unf(tag[1]), tag[2], tag[3])
    payload = unf(payload)
    select = re.fullmatch('select i1 (%[\\w.]+), ptr (.*), ptr (.*)', op(payload))
    if select:
        condition = re.fullmatch('icmp (ne|eq) i8 (%[\\w.]+), 0', op(select[1]))
        if condition and tag == bits(condition[2], 0, 4):
            chosen = unf(select[2] if condition[1] == 'ne' else select[3])
            select_eliminations.add((payload, condition[2], condition[1], chosen))
            payload = chosen
    return (tag, payload)

def freeze(x):
    return tuple(freeze(v) for v in x) if isinstance(x,(list,tuple)) else x

def key(t,p,o=0): return freeze(t),p,o
# The true predecessor of the scalar-offset diamond carries 3976.
BB={int(k) if k!='null' else None:v for k,v in J['blocks'].items()}
assert op('%1847')=='phi ptr [ null, %1845 ], [ inttoptr (i64 3976 to ptr), %1841 ], [ inttoptr (i64 3976 to ptr), %1835 ]'
assert op('%1848')=='phi i1 [ false, %1845 ], [ true, %1841 ], [ true, %1835 ]'
assert 'br i1 %1848, label %1849, label %2496' in BB[1846][-2]
successors={n:set() for n in BB}
for n,ls in BB.items():
 for line in ls:
  if line.startswith(('br ','switch ','i64 ','i32 ','i16 ','i8 ')):
   successors[n].update(int(v) for v in re.findall(r'label %(\d+)',line))
q=[None];visited=set()
while q:
 n=q.pop()
 if n in visited:continue
 visited.add(n)
 q.extend(v for v in successors[n] if (n,v)!=(1846,1849))
assert 2487 not in visited
assert op('%2490')=='add i64 %2489, %2488'
assert op('%2488')=='ptrtoint ptr %1847 to i64'
assert op('%2489')=='ptrtoint ptr %2485 to i64'
roots=[(('value','%60500',0,4),'%60501'),(('value','%43959',0,4),'%.fr122623')]
roots.extend((tuple(f['tag']),f['value']) for f in F['frontiers'] if f['value'] in ['%.0..0..0..0.15719','%.0..0..0..0.15712','%.0..0..0..0.15708','%.0..0..0..0.15675','%.0..0..0..0.15676','%.0..0..0..0.15678'])
queue=deque((t,p,0) for t,p in roots); seen=set(); nodes=[]
while queue:
    tag,payload,offset=queue.popleft(); tag,payload=canonical(tag,payload)
    k=key(tag,payload,offset)
    if k in seen: continue
    seen.add(k); children=[]; row=dict(tag=tag,payload=payload,offset=offset)
    tp=phi(tag[1]) if tag[0]=='value' else None; pp=phi(payload)
    ts=op(tag[1]) if tag[0]=='value' else ''
    select=re.fullmatch(r'select i1 (%[\w.]+), i8 (.*), i8 (.*)',ts)
    unwrap=re.fullmatch(r'(?:inttoptr i64|ptrtoint ptr) (.*) to (?:ptr|i64)',op(payload))
    add=re.fullmatch(r'add(?: nuw| nsw)* i64 (.*), (-?\d+)',op(payload))
    if (tag[0]=='constant' and tag[1]!=4) or tag in tag_exclusions: row['status']='excluded tag'
    elif unwrap:
        row['status']='full-width cast'; children=[(tag,unwrap[1])]
    elif payload=='%2490':
        row['status']='guarded scalar addition'; children=[(tag,'%2485')]
        offset+=3976
    elif add:
        row['status']='full-width constant addition'; children=[(tag,add[1])]
        offset+=int(add[2])
    elif select:
        row.update(status='tag select arms',condition=select[1])
        children=[(bits(v),payload) for v in select.groups()[1:]]
    elif tp and pp and tp.keys()==pp.keys() and D[tag[1]]['block']==D[payload]['block']:
        row['status']='paired phi'; children=[(bits(tp[p]),pp[p]) for p in tp]
    elif tp and not pp:
        row['status']='tag phi invariant payload'; children=[(bits(v),payload) for v in tp.values()]
    elif re.fullmatch(r'-?\d+',payload) or payload=='null' or re.fullmatch(r'inttoptr \(i64 -?\d+ to ptr\)',payload):
        v=(0 if payload=='null' else int(payload) if re.fullmatch(r'-?\d+',payload) else int(re.search(r'i64 (-?\d+)',payload)[1]))+offset
        v=((v+(1<<63))%(1<<64))-(1<<63)
        row.update(status='full-width constant',expression=v,interval=[v,v])
    elif payload in frontiers and key(frontiers[payload]['tag'],payload,offset)==k:
        f=frontiers[payload]; assert not f['entries_without_pair'] and not f['escapes']
        row.update(status='paired private cell frontier',cell=f['cell'],pairs=len(f['pairs']))
        children=[(freeze(s['nibble']),s['payload']) for s in f['pairs']]
    else:
        row.update(status='open full-width value',definition=D.get(payload))
    children=list(dict.fromkeys(key(*canonical(t,p),offset) for t,p in children))
    row['children']=children; nodes.append(row); queue.extend(children)
index={key(n['tag'],n['payload'],n['offset']):n for n in nodes}
root_summaries=[]
for tag,payload in roots:
    todo=[key(*canonical(tag,payload),0)]; visited=set(); terminals=[]
    while todo:
        k=todo.pop()
        if k in visited: continue
        visited.add(k); n=index[k]
        if n['status']=='open full-width value': terminals.append(dict(tag=n['tag'],payload=n['payload'],offset=n['offset'],definition=n.get('definition')))
        todo.extend(n['children'])
    root_summaries.append(dict(payload=payload,nodes=len(visited),open=terminals))
report=dict(request='post-LSEu4v',source_sha256=F['source_sha256'],nodes=nodes,roots=root_summaries,
            summary=dict(Counter(n['status'] for n in nodes)),select_identities=sorted(select_eliminations),
            guarded_addition=dict(value='%2490',scalar=3976,dominating_edge=[1846,1849],edge_removed_reaches_use=False),equality_proved=False,interval_proved=False)
a.output.write_text(json.dumps(report,indent=2)+'\n')
print('graph',len(nodes),'nodes',report['summary'])
for r in root_summaries:
 print('root',r['payload'],'open pairs',len(r['open']),'distinct values',len({n['payload'] for n in r['open']}))
