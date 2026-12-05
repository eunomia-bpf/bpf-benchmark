"""Trace the retained offset and its tag together, without rewriting either."""
from pathlib import Path
from collections import deque, Counter
import json
import re
import hashlib

raw = Path('/workspaces/kprog-raw/xlsframe44')
scratch = Path('/var/tmp/kprog-tmp/xlsframe44')
whole = (scratch / 'input.mir').read_bytes()
input_sha256 = hashlib.sha256(whole).hexdigest()
text = whole.decode().split('\n---\n')[0]
start = re.search(r'^  define .*?@trusted_x86_x86_sim_xdp\(', text, re.M).start()
end = re.search(r'^  }$', text[start:], re.M).end() + start
text = text[start:end]
del whole
definitions = {}
blocks = {}
block = None
for line in text.splitlines():
    line = line.strip()
    match = re.match(r'(\d+):', line)
    if match:
        block = int(match[1])
    blocks.setdefault(block, []).append(line)
    match = re.match(r'(%[\w.]+) = (.*)', line)
    if match:
        definitions[match[1]] = dict(block=block, operation=match[2])

def operation(value):
    return definitions.get(value, {}).get('operation', '')

def unfreeze(value):
    seen = set()
    while operation(value).startswith('freeze '):
        assert value not in seen
        seen.add(value)
        value = operation(value).split()[2].rstrip(',')
    return value

def incoming(value):
    op = operation(value)
    if not op.startswith('phi '):
        return None
    return {int(pred): val.strip() for val, pred in
            re.findall(r'\[ (.*?), %(\d+) \]', op)}

# The stack tag is 4. The default predecessor of the final tag phi supplies
# zero, so its payload (the bb30103 COPY) cannot reach the guarded shift.
assert incoming('%60785') == {60783: '0', 60782: '%60774'}
assert incoming('%60786') == {60783: '%60780', 60782: '%60775'}
assert '%60809 = icmp eq i8 %60785, 4' in '\n'.join(blocks[60807])
assert 'br i1 %60809, label %60811, label %60998' in '\n'.join(blocks[60807])
assert operation('%60813').startswith('ashr i64 %60812, 3')
assert operation('%60812').startswith('add i64 %.fr122639, 406')
assert operation('%60814').startswith('add i64 %.fr122639, 4502')

# At the remaining merge, tag 4 selects one of two offset sums. Keep all
# operands in the report: replacing a ptrtoint by a truncated word would
# require an independent interval proof, which this trace does not assume.
branches = [
    dict(machine_block=30094, predecessor=60762,
         required_tags={'%60500': 4}, tag='%60500',
         payload='%60765', expression='%60763 + ptrtoint(%60501)',
         conditional_operand=dict(tag='%43959', when_stack='%1270 + ptrtoint(%.fr122623)',
                                  otherwise='ptrtoint(%.fr122623)')),
    dict(machine_block=30097, predecessor=60769,
         required_tags={'%60500': 0, '%43959': 4}, tag='%43959',
         payload='%60772', expression='ptrtoint(%60501) + ptrtoint(%.fr122623)'),
]
assert incoming('%60774') == {60762: '%60500', 60769: '%43959', 60767: '0'}
assert incoming('%60775') == {60762: '%60765', 60769: '%60772', 60767: '%60765'}
assert operation('%60766').startswith('icmp eq i8 %60500, 0')
assert operation('%60765').startswith('add i64 %register_bits297, %60764')
assert operation('%60772').startswith('add i64 %60770, %60771')

# Expand matching tag/payload phis together. Unknown terminals are evidence
# obligations, not permission to invent a scalar value or a new guard.
queue = deque([('%60500', '%60501'), ('%43959', '%.fr122623')])
seen = set()
nodes = []
terminals = []
while queue:
    tag, payload = queue.popleft()
    tag, payload = unfreeze(tag), unfreeze(payload)
    key = (tag, payload)
    if key in seen:
        continue
    seen.add(key)
    tag_phi, payload_phi = incoming(tag), incoming(payload)
    row = dict(tag=tag, payload=payload,
               tag_definition=definitions.get(tag),
               payload_definition=definitions.get(payload))
    select = re.fullmatch(r'select i1 (%[\w.]+), i8 0, i8 (%[\w.]+)(?:,.*)?', operation(tag))
    if tag.isdigit() and int(tag) != 4:
        row['status'] = 'other tag excluded'
    elif select:
        row['status'] = 'tag select nonzero arm'
        row['required_false_condition'] = select[1]
        queue.append((select[2], payload))
    elif tag_phi and payload_phi and tag_phi.keys() == payload_phi.keys():
        row['status'] = 'paired phi'
        queue.extend((tag_phi[pred], payload_phi[pred]) for pred in tag_phi)
    elif payload.startswith('inttoptr (i64 ') and tag == '4':
        row['status'] = 'constant integer offset'
        terminals.append(row)
    elif tag_phi and not payload_phi:
        row['status'] = 'tag phi with invariant payload'
        queue.extend((value, payload) for value in tag_phi.values())
    else:
        row['status'] = 'offset provenance unresolved'
        terminals.append(row)
    nodes.append(row)

report = dict(request='post-LSEu4v', retained_verdict_task='xlsframe43',
              input_mir_sha256=input_sha256,
              function_sha256=hashlib.sha256(text.encode()).hexdigest(),
              first_refusal_instruction=139065, processed=9434,
              source_mir_commit='319e44c1fe761d51f2c91a1fc41f5b74979a23fc',
              source_operation='helper-write stack-value interval erasure',
              source_header='kprog/x86/x86_sim_local_bpf.h',
              source_macro='X86_SIM_L_HELPER_WRITE_SCALAR_RESULT',
              excluded_definition=dict(machine_block=30103, tag=0),
              stack_reaching_definitions=branches,
              shift_input='(%60775 + 406) modulo 2^64',
              other_bound='(%60775 + 4502) modulo 2^64',
              truncation_interval_proved=False, nodes=nodes, terminals=terminals,
              summary=dict(Counter(row['status'] for row in nodes)))

parents = {n: [] for n in blocks}
for n, lines in blocks.items():
    for line in lines:
        for target in re.findall(r'label %(\d+)', line):
            parents[int(target)].append(n)
frontiers = []
for terminal in terminals:
    if terminal['status'] != 'offset provenance unresolved':
        continue
    definition = terminal['payload_definition']
    match = re.match(r'load volatile ptr, ptr (%[\w.]+),', definition['operation'])
    if not match:
        continue
    address = match[1]
    load_block = definition['block']
    load_name = terminal['payload']
    load_index = next(i for i, line in enumerate(blocks[load_block])
                      if line.startswith(load_name + ' = '))
    todo = deque([(load_block, load_index)])
    visited = set()
    stores = {}
    uninitialized = []
    while todo:
        n, end = todo.popleft()
        if (n, end) in visited:
            continue
        visited.add((n, end))
        found = False
        for line in reversed(blocks[n][:end]):
            store = re.fullmatch(r'store volatile ptr (.*), ptr ' + re.escape(address)
                                 + r', align 8(?:,.*)?', line)
            if store:
                stores[(n, line)] = store[1]
                found = True
                break
        if not found:
            if not parents[n]:
                uninitialized.append(n)
            for pred in parents[n]:
                todo.append((pred, len(blocks[pred])))
    frontiers.append(dict(load=load_name, block=load_block, address=address,
                          backward_blocks=len({n for n, end in visited}),
                          stores=[dict(block=n, instruction=line, value=val,
                                       definition=definitions.get(val))
                                  for (n, line), val in stores.items()],
                          entries_without_store=uninitialized))
report['volatile_payload_frontiers'] = frontiers
cells = sorted({row['address'] for row in frontiers})
for address in cells:
    for line in text.splitlines():
        if not re.search(re.escape(address) + r'(?!\d)', line):
            continue
        assert (address + ' = alloca ptr' in line
                or 'load volatile ptr, ptr ' + address + ',' in line
                or re.search(r'store volatile ptr .*, ptr ' + re.escape(address) + ',', line)
                or re.search(r'@llvm.lifetime.(?:start|end).p0\(i64 8, ptr nonnull '
                             + re.escape(address) + r'\)', line)), line
report['private_cells_nonescape_checked'] = cells
report['unique_store_frontier'] = {
    address: len({(row['block'], row['instruction'])
                  for frontier in frontiers if frontier['address'] == address
                  for row in frontier['stores']})
    for address in cells}
(raw / 'offset-proof.json').write_text(json.dumps(report, indent=2) + '\n')
print('post-LSEu4v: retained refused; processed 9434; instruction 139065')
print('Guarded definitions: 2; excluded tag-zero definition: bb30103')
print('Paired trace:', report['summary'])
print('Terminals:', len(terminals), '; scalar interval proof remains open')
print('Volatile frontiers:', len(frontiers), '; cells:',
      sorted({row['address'] for row in frontiers}), '; reaching stores:',
      [len(row['stores']) for row in frontiers])
print('Unique reaching stores per private cell:', report['unique_store_frontier'])
