"""Check the boundary of a proposed cursor/count reconstruction proof.

These are local region inputs, not a full-program reachability claim.
"""
MASK=(1<<64)-1

def advance(cursor, length, budget):
    used=min(length,budget) if budget else length
    return (cursor+used)&MASK, budget-used if budget else 0

cases=0
for cursor in (0,2304,2312,16380,MASK-4):
    for budget in (1,2,7,8,4094):
        for length in (0,1,2,7,8,4094):
            new_cursor,new_budget=advance(cursor,length,budget)
            assert (new_cursor+new_budget)&MASK == (cursor+budget)&MASK
            cases+=1
# A zero budget is a source sentinel, not a bound of zero bytes.
assert advance(2304,8,0)==(2312,0)
assert sum(advance(2304,8,0)) != 2304
# The residual proof knows the count and disjointness. Those local facts
# alone do not determine either the raw cursor or its masked destination.
current_count=5
states=[dict(cursor=c,previous_length=8,count=current_count,budget=64) for c in (2304,2312)]
raw=[(s['cursor']+s['previous_length'])&MASK for s in states]
assert raw[0]!=raw[1] and raw[0]&16383 != raw[1]&16383
assert len({s['count'] for s in states})==1
print(f'{cases} counted-path conservation cases; zero-sentinel and local count-only counterexamples passed')
