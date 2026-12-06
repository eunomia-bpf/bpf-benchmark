"""Group retained instruction counters by native CFG; never load a program."""
import bisect
import collections
import gzip
import json
from pathlib import Path
import re
import sys

W = Path(sys.argv[1])
R = Path(sys.argv[2])
sys.path.insert(0, str(W / 'kprog/x86'))
import trusted_specializer as t

OLD = Path('/workspaces/kprog-raw/xlsframe99')
OBJ = Path('/workspaces/kprog-raw/xlsframe97/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v')
ins, functions, end, _ = t.gen.parse_native_linked_program('trusted_x86', OBJ)
assert not functions, 'report native function partition before grouping'
by_addr = {i.addr: i for i in ins}
leaders = {ins[0].addr}
for n, i in enumerate(ins):
    if i.mnemonic.startswith('j'):
        if t.gen.has_direct_branch_target(i.operands[0]):
            target = t.gen.branch_target(i.operands[0])
            if target in by_addr:
                leaders.add(target)
    if i.mnemonic.startswith('j') or i.mnemonic in ('call', 'ret'):
        if n + 1 < len(ins):
            leaders.add(ins[n + 1].addr)
leaders = sorted(leaders)
blocks = {p: [] for p in leaders}
owner = {}
for i in ins:
    p = leaders[bisect.bisect_right(leaders, i.addr) - 1]
    blocks[p].append(i)
    owner[i.addr] = p
succ = {p: set() for p in leaders}
pred = {p: set() for p in leaders}
calls = []
for n, p in enumerate(leaders):
    i = blocks[p][-1]
    if i.mnemonic.startswith('j') and t.gen.has_direct_branch_target(i.operands[0]):
        target = t.gen.branch_target(i.operands[0])
        if target in owner:
            succ[p].add(owner[target])
    if i.mnemonic not in ('jmp', 'ret') and n + 1 < len(leaders):
        succ[p].add(leaders[n + 1])
    if i.mnemonic == 'call':
        calls.append(dict(P=hex(i.addr), block=hex(p), target=i.raw,
            reloc_symbol=i.reloc_symbol))
    for q in succ[p]:
        pred[q].add(p)
reachable = set()
pending = [leaders[0]]
while pending:
    p = pending.pop()
    if p not in reachable:
        reachable.add(p)
        pending.extend(succ[p])
order = sorted(reachable)
bits = {p: 1 << n for n, p in enumerate(order)}
full = (1 << len(order)) - 1
dom = {p: full for p in order}
dom[order[0]] = bits[order[0]]
while True:
    changed = False
    for p in order[1:]:
        d = full
        for q in pred[p] & reachable:
            d &= dom[q]
        d |= bits[p]
        if d != dom[p]:
            dom[p] = d
            changed = True
    if not changed:
        break
loops = {}
for tail in order:
    for head in succ[tail]:
        if dom[tail] & bits[head]:
            body = {head, tail}
            pending = [tail] if tail != head else []
            while pending:
                p = pending.pop()
                for q in pred[p] & reachable:
                    if q not in body:
                        body.add(q)
                        pending.append(q)
            loop = loops.setdefault(head, dict(body=set(), tails=[]))
            loop['body'].update(body)
            loop['tails'].append(tail)
with gzip.open(OLD / 'btf-native-map.json.gz', 'rt') as f:
    rows = json.load(f)
indices = [r['BTF_B'] for r in rows]
counts = {}
with gzip.open(OLD / 'diagnostic/complete-counts.tsv.gz', 'rt') as f:
    next(f)
    for line in f:
        n, c = map(int, line.split())
        if c:
            counts[n] = c
native_counts = collections.Counter()
block_counts = collections.Counter()
unmapped = 0
bm = {}
for n, c in counts.items():
    at = bisect.bisect_right(indices, n) - 1
    row = rows[at] if at >= 0 else {}
    m = re.search(r'/\* 0x([0-9a-f]+):', row.get('P') or '')
    p = int(m[1], 16) if m else None
    bm[n] = p
    if p not in owner:
        unmapped += c
    else:
        native_counts[p] += c
        block_counts[owner[p]] += c
loop_rows = []
for head, loop in loops.items():
    body = loop['body']
    # The loop-head entry count uses the first BTF-recorded instruction for
    # the native head, rather than summing its lowered implementation.
    sites = [n for n, p in bm.items() if p == head]
    site = min(sites) if sites else None
    loop_rows.append(dict(head=hex(head), tails=[hex(p) for p in loop['tails']],
        blocks=[hex(p) for p in sorted(body)],
        grouped_visits=sum(block_counts[p] for p in body),
        head_first_visited_B=site,
        head_site_visits=counts.get(site, 0),
        head_native_visits=native_counts[head],
        native_instructions=[dict(P=hex(i.addr), op=i.mnemonic, args=list(i.operands))
            for p in sorted(body) for i in blocks[p]]))
loop_rows.sort(key=lambda r: -r['grouped_visits'])
block_rows = [dict(head=hex(p), last=hex(blocks[p][-1].addr),
    visits=c, percent=100*c/sum(counts.values()),
    successors=[hex(q) for q in sorted(succ[p])],
    native=[dict(P=hex(i.addr), op=i.mnemonic, args=list(i.operands)) for i in blocks[p]])
    for p, c in block_counts.most_common()]
for call in calls:
    call['block_visits'] = block_counts[int(call['block'], 16)]
call_at = {int(c['block'],16):c for c in calls}
region_blocks = collections.defaultdict(list)
for p in order:
    candidates = [q for q in call_at if dom[p] & bits[q]]
    nearest = max(candidates, key=lambda q:dom[q].bit_count()) if candidates else None
    region_blocks[nearest].append(p)
call_regions = []
for call, members in region_blocks.items():
    call_regions.append(dict(
        nearest_dominating_call=call_at[call] if call is not None else None,
        visits=sum(block_counts[p] for p in members),
        blocks=[hex(p) for p in members],
        top_blocks=[dict(P=hex(p),visits=block_counts[p])
            for p in sorted(members,key=lambda p:-block_counts[p])[:8]]))
call_regions.sort(key=lambda r:-r['visits'])
report = dict(request='post-LSEu4v', source_commit='f47f805798580cb374e8725aeba0450e66f299af',
    total_visits=sum(counts.values()), unassigned_excess=4,
    mapped_visits=sum(block_counts.values()), unmapped_visits=unmapped,
    native_functions=1, reachable_blocks=len(reachable), all_blocks=len(blocks),
    loops=loop_rows, blocks=block_rows,
    call_regions=call_regions,
    calls=sorted(calls, key=lambda r: -r['block_visits']),
    caveats=['Native loop groups include nested loops and are not additive.',
        'BTF source attribution is lexical; unresolved BTF rows remain unmapped.',
        'A head-site visit counts an executed checker instruction, not every attempted/pruned state.',
        'Call regions partition native blocks by their nearest dominating call block, including call preparation in that block.',
        'Backward address edges alone are not loops: dominance establishes each native loop.'])
R.mkdir(parents=True, exist_ok=True)
(R / 'grouped-visits.json').write_text(json.dumps(report, indent=2)+'\n')
with gzip.open(R / 'B-native.json.gz', 'wt') as f:
    json.dump(bm, f)
print('total', report['total_visits'], 'mapped', report['mapped_visits'], 'unmapped', unmapped)
print('blocks', len(blocks), 'reachable', len(reachable), 'natural loops', len(loops), 'calls', len(calls))
for r in loop_rows[:6]:
    print('loop', r['head'], 'visits', r['grouped_visits'], 'head B',r['head_first_visited_B'], 'head visits',r['head_site_visits'])
for r in block_rows[:5]:
    print('block',r['head'],r['last'],'visits',r['visits'])
