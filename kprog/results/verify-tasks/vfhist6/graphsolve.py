import random,json
from pathlib import Path

def place(slots,sizes,neighbors):
    rng=random.Random(613);n=len(slots);width=[sizes[s]//4 for s in slots]
    adjacent=[[j for j in range(n) if neighbors[i] & (1<<j)] for i in range(n)]
    best=None;bestsize=999
    for attempt in range(300):
        masks={};positions={};remaining=set(range(n));rank=[rng.random() for _ in slots]
        while remaining:
            forbidden={i:0 for i in remaining}
            for i in remaining:
                for j in adjacent[i]:forbidden[i]|=masks.get(j,0)
            def priority(i):
                m=forbidden[i]
                saturation=(m | (m>>1)) & sum(1<<k for k in range(0,200,2)) if width[i]==2 else m
                if attempt%3==0:return saturation.bit_count(),width[i],len(adjacent[i]),rank[i]
                if attempt%3==1:return saturation.bit_count(),len(adjacent[i]),width[i],rank[i]
                return saturation.bit_count()+rank[i]*3,len(adjacent[i]),width[i]
            i=max(remaining,key=priority);remaining.remove(i);start=0;mask=(1<<width[i])-1
            while (mask<<start) & forbidden[i]:start+=width[i]
            positions[i]=start*4;masks[i]=mask<<start
        size=max(positions[i]+sizes[slots[i]] for i in positions)
        if size<bestsize:best,bestsize=positions,size
        if bestsize<=488:break
    Path('/workspaces/kprog-raw/vfhist6/graph-placement.json').write_text(json.dumps(dict(bytes=bestsize,attempts=attempt+1,slots=slots,widths=[sizes[s] for s in slots],neighbors=neighbors,placement=best),indent=2)+'\n')
    return best
