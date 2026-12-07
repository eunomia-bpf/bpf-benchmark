import json
from pathlib import Path
MASK=(1<<32)-1

def tail(cursor,remaining):
    signed=remaining if remaining<1<<31 else remaining-(1<<32)
    used=(4096-remaining)&MASK if signed>0 else remaining
    kept=min(used,127)
    skip=used-kept
    return (cursor+skip)&((1<<64)-1),used,kept

cases=0
for remaining in range(4097):
    cursor,used,kept=tail(remaining,remaining)
    assert cursor<=4096
    assert cursor==(4096-kept if remaining else 0)
    cases+=1
# These fixtures satisfy the local tail arithmetic only. Reachability in P is
# deliberately not asserted; a global source invariant must exclude them.
fixtures=[]
for cursor,remaining in [(4096,4097),(4096,0x7fffffff),(4096,0xffffffff)]:
    result,used,kept=tail(cursor,remaining)
    fixtures.append(dict(cursor=cursor,remaining=remaining,used=used,kept=kept,
                         result=result,capped_result=min(result,4096),
                         same_result=result==min(result,4096)))
assert all(not f['same_result'] for f in fixtures)
record=dict(conditional_pair_cases=cases,
    premise='cursor_offset = remaining and 0 <= remaining <= 4096',
    conclusion='tail cursor_offset <= 4096, including the zero-count bypass',
    local_fixtures=fixtures,
    scope='The local unsigned cap alone does not establish the premise. The fixtures make no claim of native reachability.')
Path('/workspaces/kprog-raw/xtetlimit153/tail-arithmetic.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({'conditional_pair_cases':cases,'local_cap_alone_preserves_result':False}))
