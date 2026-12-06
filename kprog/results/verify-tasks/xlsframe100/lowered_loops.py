"""Find natural loops in retained B using CFG dominance, then count visits."""
import bisect
import collections
import gzip
import json
from pathlib import Path
import struct
import sys
from elftools.elf.elffile import ELFFile

R = Path(sys.argv[1])
O = Path('/workspaces/kprog-raw/xlsframe97/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v/trusted_x86.bpf.o')
with O.open('rb') as f:
    elf = ELFFile(f)
    raw = elf.get_section_by_name('kprobe/trusted').data()
    rel = elf.get_section_by_name('.relkprobe/trusted')
    syms = elf.get_section(rel['sh_link'])
    relocated = {r['r_offset']//8: syms.get_symbol(r['r_info_sym']).name
        for r in rel.iter_relocations()}
code = list(struct.iter_unpack('<BBhi', raw))
count = len(code)
leaders = {0}
branches = {}
calls = []
n = 0
while n < count:
    op, regs, off, imm = code[n]
    size = 2 if op == 0x18 else 1
    if op & 7 in (5, 6):
        kind = op & 0xf0
        if kind == 0x80:
            assert regs >> 4 != 1 or n in relocated, 'handle local call graph explicitly'
            calls.append(n)
            if n + 1 < count:
                leaders.add(n + 1)
        elif kind == 0x90:
            branches[n] = []
            if n + 1 < count:
                leaders.add(n + 1)
        else:
            target = n + 1 + (imm if op == 0x06 else off)
            assert 0 <= target < count
            branches[n] = [target]
            leaders.add(target)
            if kind != 0:
                branches[n].append(n + 1)
            if n + 1 < count:
                leaders.add(n + 1)
    n += size
starts = sorted(leaders)
N = len(starts)
ends = starts[1:] + [count]
lasts = [b-2 if b>=2 and code[b-2][0]==0x18 else b-1 for b in ends]
succ = [[] for _ in starts]
pred = [[] for _ in starts]
for p, (a, b) in enumerate(zip(starts, ends)):
    last = b - 1
    if last and code[last - 1][0] == 0x18:
        last -= 1
    dests = branches.get(last, [b] if b < count else [])
    succ[p] = sorted({bisect.bisect_right(starts, d) - 1 for d in dests})
    for q in succ[p]:
        pred[q].append(p)
# Iterative depth-first postorder avoids recursion limits on the large CFG.
seen = {0}
post = []
stack = [(0, iter(succ[0]))]
while stack:
    p, it = stack[-1]
    q = next(it, None)
    if q is None:
        post.append(p)
        stack.pop()
    elif q not in seen:
        seen.add(q)
        stack.append((q, iter(succ[q])))
rpo = list(reversed(post))
rank = {p: n for n, p in enumerate(rpo)}
idom = {0: 0}
def intersect(a, b):
    while a != b:
        while rank[a] > rank[b]:
            a = idom[a]
        while rank[b] > rank[a]:
            b = idom[b]
    return a
rounds = 0
while True:
    changed = False
    rounds += 1
    for p in rpo[1:]:
        known = [q for q in pred[p] if q in idom]
        assert known
        d = known[0]
        for q in known[1:]:
            d = intersect(d, q)
        if idom.get(p) != d:
            idom[p] = d
            changed = True
    if not changed:
        break
def dominates(a, b):
    while rank[b] > rank[a]:
        b = idom[b]
    return a == b
loops = {}
for tail in rpo:
    for head in succ[tail]:
        if dominates(head, tail):
            body = {head, tail}
            pending = [tail] if tail != head else []
            while pending:
                p = pending.pop()
                for q in pred[p]:
                    if q in seen and q not in body:
                        body.add(q)
                        pending.append(q)
            loop = loops.setdefault(head, dict(body=set(), tails=[]))
            loop['body'].update(body)
            loop['tails'].append(tail)
with gzip.open('/workspaces/kprog-raw/xlsframe99/btf-native-map.json.gz', 'rt') as f:
    mappings = json.load(f)
indices = [r['BTF_B'] for r in mappings]
def site(n):
    at = bisect.bisect_right(indices, n) - 1
    return mappings[at] if at >= 0 else None
counts = {}
with gzip.open('/workspaces/kprog-raw/xlsframe99/diagnostic/complete-counts.tsv.gz', 'rt') as f:
    next(f)
    for line in f:
        n, c = map(int, line.split())
        if c:
            counts[n] = c
bc = collections.Counter()
for n, c in counts.items():
    bc[bisect.bisect_right(starts, n) - 1] += c
rows = []
loops_at = collections.defaultdict(list)
for head, loop in loops.items():
    for p in loop['body']:
        loops_at[p].append(head)
loop_native = collections.defaultdict(collections.Counter)
for n, c in counts.items():
    p = bisect.bisect_right(starts, n) - 1
    source = (site(n) or {}).get('P') or 'unmapped'
    for head in loops_at[p]:
        loop_native[head][source] += c
for head, loop in loops.items():
    visits = sum(bc[p] for p in loop['body'])
    rows.append(dict(head_B=starts[head], tail_B=[starts[p] for p in loop['tails']],
        backedge_B=[lasts[p] for p in loop['tails']],
        iterator_next_B=[n for n in calls if relocated.get(n)=='bpf_iter_num_next'
            and bisect.bisect_right(starts,n)-1 in loop['body']],
        grouped_visits=visits, head_visits=counts.get(starts[head], 0),
        blocks=len(loop['body']), mapping=site(starts[head]),
        predecessor_B=[starts[p] for p in pred[head]],
        native_visit_groups=loop_native[head].most_common(),
        instructions=[dict(B=n, op=code[n][0], regs=code[n][1], off=code[n][2], imm=code[n][3])
            for n in range(starts[head], min(ends[head], starts[head]+10))]))
rows.sort(key=lambda r: -r['grouped_visits'])
calls_by_P = collections.defaultdict(lambda: dict(visits=0, sites=[]))
for n in calls:
    if counts.get(n):
        s = site(n)
        key = (s or {}).get('P') or 'unmapped'
        r = calls_by_P[key]
        r['visits'] += counts[n]
        r.setdefault('call_block_visits', 0)
        r['call_block_visits'] += bc[bisect.bisect_right(starts,n)-1]
        r['sites'].append(dict(B=n, visits=counts[n], imm=code[n][3], src=code[n][1]>>4,
            symbol=relocated.get(n)))
report = dict(total_B_slots=count, basic_blocks=N, reachable_blocks=len(seen),
    idom_rounds=rounds, natural_loops=len(loops), loops=rows,
    loop_union_visits=sum(c for p,c in bc.items() if loops_at.get(p)),
    outside_loop_visits=sum(c for p,c in bc.items() if not loops_at.get(p)),
    calls_by_native_source=sorted([dict(P=k, **v) for k,v in calls_by_P.items()], key=lambda r:-r['visits']),
    caveats=['Loop visit totals overlap when loops nest.',
        'head_visits counts processing at the actual CFG head; no post-prune interpretation is inferred.',
        'Calls include ISA-lowering helpers and iterator kfuncs, grouped by lexical native source.'])
(R/'lowered-loops.json').write_text(json.dumps(report, indent=2)+'\n')
print('blocks',N,'reachable',len(seen),'idom rounds',rounds,'loops',len(loops))
for r in rows[:8]:
    print('loop B',r['head_B'],'visits',r['grouped_visits'],'head visits',r['head_visits'],'P',(r['mapping'] or {}).get('P'))
