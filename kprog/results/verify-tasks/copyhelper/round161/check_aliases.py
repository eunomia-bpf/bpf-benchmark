"""Check each captured write against the three measured private regions."""
import collections
import hashlib
import json
from pathlib import Path

R = Path('/workspaces/kprog-raw/copyhelper161')
data = json.loads((R/'alias-probe.json').read_text())
regions = {'base':(-232,8), 'cursor':(-200,8), 'remaining':(-192,4)}
main_updates = {
    'base': {0xc0c},
    'cursor': {0xc2c,0xfce,0xfe5,0x1000,0x103f},
    'remaining': {0xc35,0xf5f},
}
def overlaps(a,n,b,m):
    return a < b+m and a+n > b
main = []
for w in data['main_writes']:
    pc=int(w['pc'],16)
    hits=[]
    if type(w['offset']) is int:
        hits=[name for name,(start,size) in regions.items() if overlaps(w['offset'],w['size'],start,size)]
        for name in hits:
            assert pc in main_updates[name],w
            assert (w['offset'],w['size'])==regions[name],w
    else:
        assert w['offset'] is False,w
    main.append(dict(pc=w['pc'],writes_regions=hits,kind='external' if w['offset'] is False else 'private'))
calls=[]
for c in data['main_calls']:
    if c['symbol']=='bpf_loop':
        calls.append(dict(pc=c['pc'],kind='requires_callback_summary'))
        continue
    assert c['symbol'] in {'bpf_probe_read_user','memset'},c
    if c['destination'] is False:
        kind='external'
    else:
        assert type(c['destination']) is int,c
        for args in c['arguments']:
            size_reg='X86_RDX' if c['symbol']=='memset' else 'X86_RSI'
            n=args[size_reg]['constant']
            assert type(n) is int and n>=0,c
            assert all(not overlaps(c['destination'],n,start,size) for start,size in regions.values()),c
        kind='disjoint_private'
    calls.append(dict(pc=c['pc'],kind=kind))
callback=data['callbacks'][0]
cb_updates={'cursor':{0x4be8,0x4c31,0x4c7c},'remaining':{0x4b6e}}
cb=[]
for w in callback['writes']:
    hits=[]
    for kind,off in w['destinations']:
        if kind=='context':
            assert w['size']>=0,w
            # RSI points at private offset -248 in the main frame.
            hits=[name for name,(start,size) in regions.items() if overlaps(-248+off,w['size'],start,size)]
            for name in hits:
                assert name in cb_updates and int(w['pc'],16) in cb_updates[name],w
                assert (-248+off,w['size'])==regions[name],w
        elif kind=='local':
            assert w['size']>=0 and -304+off+w['size']<=min(start for start,size in regions.values()),w
        else:
            assert kind=='external',w
    cb.append(dict(pc=w['pc'],kind=w['kind'],writes_regions=hits,destinations=w['destinations']))
assert next(c for c in data['callbacks'] if c['slot']==-232)['result'] is True
summary=dict(task='copyhelper161',alias_probe_sha256=hashlib.sha256((R/'alias-probe.json').read_bytes()).hexdigest(),
    regions=regions,main_writes=main,main_calls=calls,callback_writes=cb,
    counts=dict(main_writes=len(main),main_external_writes=sum(w['kind']=='external' for w in main),
        main_cell_writes=sum(bool(w['writes_regions']) for w in main),main_calls=len(calls),
        callback_writes=len(cb),callback_context_writes=sum(any(k=='context' for k,n in w['destinations']) for w in cb),
        callback_pair_writes=sum(bool(w['writes_regions']) for w in cb)),
    scope='Write-region classification using the existing source provenance analysis. Pair updates require the separate bounded recurrence and commit-path proof.')
(R/'alias-proof.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary['counts'],sort_keys=True))
