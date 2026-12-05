"""Conservative scalar provenance for physical registers and spill components."""
import re
from collections import deque, Counter
def classify(lines, blocks, events, root, examples, parent):
    deps=[]; relations=[]; good=[]; reasons=[]; tag_seeds=[]; alignment_masks=[]; zero_tests=[]
    def node(safe=True, ds=(), reason='', rel=None):
        n=len(good);good.append(safe);deps.append(list(ds));relations.append(list(ds if rel is None else rel));reasons.append(reason);return n
    roots={root(e['node']) for e in events}
    memory={rt:node() for rt in roots}
    parents={n:[] for n in blocks}
    for n,b in blocks.items():
        for target in b['succ']:parents[target].append(n)
    for n,example in enumerate(examples):
        if 'entry_lane' in example and not parents[example['block']] and root(n) in memory:
            good[memory[root(n)]]=False;reasons[memory[root(n)]]='undefined entry spill'
    nregs=1+max(map(int,re.findall(r'\$[rw](\d+)',chr(10).join(lines))))
    entry={n:[node(bool(parents[n]), reason='entry register') for r in range(nregs)] for n in blocks}
    outgoing={};byline={e['line']:e for e in events};current=None;state=None
    scalar_ops={'ADD_ri','SUB_ri','AND_ri','OR_ri','XOR_ri','SLL_ri','SRL_ri','SRA_ri','NEG_rr','MOVSX_rr_8','MOVSX_rr_16','MOVSX_rr_32','ADD_rr','SUB_rr','AND_rr','OR_rr','XOR_rr','SLL_rr','SRL_rr','SRA_rr','MUL_rr','MUL_ri','DIV_rr','DIV_ri','MOD_rr','MOD_ri'}
    for lineno,line in enumerate(lines):
        label=re.match(r'  bb\.(\d+)[^:]*:',line)
        if label:
            if current is not None:outgoing[current]=state
            current=int(label[1]);state=list(entry[current]);continue
        if current is None:continue
        event=byline.get(lineno)
        if event and event['store']:
            rr=int(re.search(r'\$[rw](\d+)',line)[1])
            relations[memory[root(event['node'])]].append(state[rr])
            if event['width']==8:deps[memory[root(event['node'])]].append(state[rr])
        branch=re.match(r'\s*J(?:EQ|NE)_ri(?:_32)? (?:killed )?\$[rw](\d+), 4,',line)
        if branch:tag_seeds.append(state[int(branch[1])])
        zero_branch=re.match(r'\s*J(?:EQ|NE)_ri(?:_32)? (?:killed )?\$[rw](\d+), 0,',line)
        if zero_branch:zero_tests.append(state[int(zero_branch[1])])
        definition=re.match(r'\s*(?:dead )?\$([rw])(\d+) = (?:(?:nuw|nsw|exact) )*(\w+)(?: (.*))?',line)
        if definition:
            lane,rr,op,operands=definition.groups();rr=int(rr);operands=operands or ''
            args=operands.split(', debug-location')[0].split(' :: ')[0];src=list(map(int,re.findall(r'\$[rw](\d+)',args)))
            ds=[];safe=False
            if lane=='w' and (op.endswith('_32') or op in {'LDW32','LDB32','LDH32'}):safe=True
            elif op in {'COPY','MOV_rr'} and src:safe=True;ds=[state[src[0]]]
            elif op in {'MOV_ri','LD_imm64'}:safe=re.match(r'-?\d+(?:,|\s*$)',args) is not None
            elif op in scalar_ops and src:safe=True;ds=[state[r] for r in src]
            elif op=='LDD' and event and not event['store']:safe=True;ds=[memory[root(event['node'])]]
            elif op=='LDD' and 'from @kprog_unspecified_input' in operands:safe=True
            if 'undef ' in args:safe=False
            rel=ds
            if event and not event['store']:rel=[memory[root(event['node'])]]
            elif lane=='w' and src and op not in {'MOV_ri_32','LDW32','LDB32','LDH32'}:rel=[state[r] for r in src]
            state[rr]=node(safe,ds,op,rel)
            if op=='AND_ri' and re.search(r', 15(?:,|$)',args) and src:alignment_masks.append(state[rr])
        for rr in re.findall(r'(?:implicit-def|\bdef|early-clobber) (?:dead )?\$[rw](\d+)',line):
            state[int(rr)]=node(False,reason='implicit definition')
    if current is not None:outgoing[current]=state
    for n in blocks:
        for r in range(nregs):
            ds=[outgoing[p][r] for p in parents[n]];deps[entry[n][r]].extend(ds);relations[entry[n][r]].extend(ds)
    reverse=[[] for _ in good]
    for n,ds in enumerate(deps):
        for d in ds:reverse[d].append(n)
    queue=deque(i for i,ok in enumerate(good) if not ok)
    while queue:
        for n in reverse[queue.popleft()]:
            if good[n]:good[n]=False;queue.append(n)
    reverse_rel=[[] for _ in good]
    for n,ds in enumerate(relations):
        for d in ds:reverse_rel[d].append(n)
    influenced=set();queue=deque(alignment_masks)
    while queue:
        n=queue.popleft()
        if n in influenced:continue
        influenced.add(n);queue.extend(reverse_rel[n])
    alignment_predicates=[n for n in zero_tests if n in influenced]
    alignment_seeds=alignment_masks+alignment_predicates
    alignment_seen=set();queue=deque(alignment_seeds)
    while queue:
        n=queue.popleft()
        if n in alignment_seen:continue
        alignment_seen.add(n);queue.extend(relations[n])
    seen=set();queue=deque(tag_seeds+alignment_seeds)
    while queue:
        n=queue.popleft()
        if n in seen:continue
        seen.add(n);queue.extend(relations[n])
    context_components=sorted(rt for rt,n in memory.items() if n in seen)
    result={rt:good[n] for rt,n in memory.items()}
    return result,dict(context_components=context_components,alignment_components=sorted(rt for rt,n in memory.items() if n in alignment_seen),alignment_seeds=len(alignment_masks),alignment_predicates=len(alignment_predicates),tag_seeds=len(tag_seeds),nodes=len(good),scalar_components=sum(result.values()),components=len(result),unknown_ops=Counter(reasons[n] for n in range(len(good)) if not good[n]).most_common(10))
