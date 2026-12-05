"""Check the original source edge and the modular sum identities it bounds."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

ap = argparse.ArgumentParser()
ap.add_argument('--source', type=Path, required=True)
ap.add_argument('--output', type=Path, required=True)
a = ap.parse_args()
raw = a.source.read_bytes()
j = json.loads(raw)
d = j['defs']
b = {int(k) if k != 'null' else None: v for k, v in j['blocks'].items()}

def op(v):
    return d[v]['operation'].split(', !')[0]

expected = {
    '%60748': 'icmp eq i8 %60500, 4',
    '%60749': 'ptrtoint ptr %60501 to i64',
    '%60751': 'ptrtoint ptr %60501 to i64',
    '%60752': 'call i64 asm sideeffect "$0 += $1", "=r,r,0"(i64 %1270, i64 %60751) #7',
    '%60754': 'phi i64 [ %60752, %60750 ], [ %60749, %60747 ]',
    '%60755': 'icmp ult i64 %60754, 27900',
    '%60757': 'ptrtoint ptr %.fr122623 to i64',
    '%60758': 'icmp eq i8 %43959, 4',
    '%60760': 'ptrtoint ptr %.fr122623 to i64',
    '%60761': 'call i64 asm sideeffect "$0 += $1", "=r,r,0"(i64 %1270, i64 %60760) #7',
    '%60763': 'phi i64 [ %60761, %60759 ], [ %60757, %60756 ]',
    '%register_bits297': 'freeze i64 %60763',
    '%60764': 'ptrtoint ptr %60501 to i64',
    '%60765': 'add i64 %register_bits297, %60764',
    '%60770': 'ptrtoint ptr %60501 to i64',
    '%60771': 'ptrtoint ptr %.fr122623 to i64',
    '%60772': 'add i64 %60770, %60771',
    '%60775': 'phi i64 [ %60765, %60762 ], [ %60772, %60769 ], [ %60765, %60767 ]',
    '%60786': 'phi i64 [ %60780, %60783 ], [ %60775, %60782 ]',
    '%.fr122639': 'freeze i64 %60786',
    '%60812': 'add i64 %.fr122639, 406',
    '%60813': 'ashr i64 %60812, 3',
    '%60814': 'add i64 %.fr122639, 4502',
}
for v, s in expected.items():
    assert op(v) == s, (v, op(v))
branches = {
    60747: 'br i1 %60748, label %60750, label %60753',
    60753: 'br i1 %60755, label %60756, label %64865',
    60756: 'br i1 %60758, label %60759, label %60762',
}
for block, line in branches.items():
    assert line in [s.split(', !')[0] for s in b[block]]

successors = {n: set(int(v) for line in lines for v in re.findall(r'label %(\d+)', line)) for n, lines in b.items()}
todo = [None]
seen = set()
while todo:
    n = todo.pop()
    if n in seen:
        continue
    seen.add(n)
    todo.extend(v for v in successors[n] if (n, v) != (60753, 60756))
assert not {60762, 60769, 60811} & seen

# Integer polynomials denote the source's wrapping i64 arithmetic, in Z/2^64.
base = {'%.fr122623': Counter(A=1), '%60501': Counter(C=1), '%1270': Counter(U=1)}

def poly(value, predecessors):
    if value in base:
        return base[value].copy()
    s = op(value)
    cast = re.fullmatch(r'(?:ptrtoint ptr|freeze i64) (%[\w.]+)(?: to i64)?', s)
    if cast:
        return poly(cast[1], predecessors)
    phi = re.fullmatch(r'phi i64 (.*)', s)
    if phi:
        choices = {int(p): v for v, p in re.findall(r'\[ (%[\w.]+), %(\d+) \]', phi[1])}
        return poly(choices[predecessors[d[value]['block']]], predecessors)
    add = re.fullmatch(r'add i64 (%[\w.]+), (%[\w.]+)', s)
    if not add:
        add = re.fullmatch(r'call i64 asm sideeffect "\$0 \+= \$1", "=r,r,0"\(i64 (%[\w.]+), i64 (%[\w.]+)\) #7', s)
    assert add, (value, s)
    return poly(add[1], predecessors) + poly(add[2], predecessors)

cases = []
for name, predecessors, atag, ctag, expected_sum in [
    ('C-stack A-non-stack', {60753:60750, 60762:60756, 60773:60762}, 'ne4', 4, Counter(A=1,C=1)),
    ('both-stack', {60753:60750, 60762:60759, 60773:60762}, 4, 4, Counter(A=1,C=1,U=1)),
    ('A-stack C-scalar', {60753:60747, 60762:60759, 60773:60769}, 4, 0, Counter(A=1,C=1)),
]:
    sum_poly = poly('%60775', predecessors)
    bounded_poly = poly('%60754', predecessors)
    assert sum_poly == expected_sum
    r = dict(name=name, A_tag=atag, C_tag=ctag, sum_polynomial=dict(sum_poly), bounded_polynomial=dict(bounded_poly), bounded_unsigned_interval=[0,27899])
    if atag == 4:
        assert sum_poly == base['%.fr122623'] + bounded_poly
        r.update(equality='sum = A + D modulo 2^64; D = %60754',
                 A_interval=[0,4328], sum_interval=[0,32227],
                 shift_input_interval=[406,32633], shift_result_interval=[50,4079],
                 sum_plus_4502_interval=[4502,36729], wrap=False)
    else:
        r.update(equality='sum = A + C modulo 2^64', sum_interval=None,
                 open='non-stack A value and joint guard feasibility')
    cases.append(r)

c_values = [-224,-192,-172,-88,-80]
u_intervals = [[-c,27899-c] for c in c_values]
assert min(lo for lo, hi in u_intervals) == 80
assert max(hi for lo, hi in u_intervals) == 28123
for c, (lo, hi) in zip(c_values, u_intervals):
    assert lo+c == 0 and hi+c == 27899 and 0 <= lo <= hi < (1<<63)

result = dict(request='post-LSEu4v', source_sha256=hashlib.sha256(raw).hexdigest(),
              checked_source_definitions=len(expected), checked_source_branches=len(branches),
              required_edge=[60753,60756], dominated_targets=[60762,60769,60811],
              cases=cases, C_stack_values=c_values, conditional_U_intervals=u_intervals,
              conditional_U_union_interval=[80,28123],
              preserved=['%1270','private %2 load','sum + 4502'],
              full_replacement_proved=False,
              residual='A != 4, C == 4 predecessor 60762; non-stack A and joint source guards')
a.output.write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps(dict(checked_definitions=len(expected), required_edge=[60753,60756], proven_A_stack_cases=2,
                      conditional_U_interval=[80,28123], shift_interval=[50,4079], remaining_cases=1)))
