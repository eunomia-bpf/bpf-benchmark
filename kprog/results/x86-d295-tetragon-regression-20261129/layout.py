"""Read actual x86 functional-capture control flow, map operands and tail slots."""
from pathlib import Path
import datetime
import hashlib
import json
import os
import re
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def components(edges):
    """Iterative Kosaraju, including unreachable captured instruction blocks."""
    seen, order = set(), []
    for start in edges:
        if start in seen:
            continue
        todo = [(start, False)]
        while todo:
            node, done = todo.pop()
            if done:
                order.append(node)
            elif node not in seen:
                seen.add(node)
                todo.append((node, True))
                todo.extend((dest, False) for dest in edges[node] if dest not in seen)
    reverse = {node: [] for node in edges}
    for node, targets in edges.items():
        for target in targets:
            reverse[target].append(node)
    result, seen = [], set()
    for start in reversed(order):
        if start in seen:
            continue
        todo, group = [start], []
        while todo:
            node = todo.pop()
            if node not in seen:
                seen.add(node)
                group.append(node)
                todo.extend(reverse[node])
        result.append(sorted(group))
    return result


def code(folder, program_id, destination):
    files = list(folder.glob(f'prog-{program_id}-*.jited.bin'))
    if len(files) != 1:
        raise ValueError(('Captured code identity ambiguous or absent', folder, program_id))
    source = files[0]
    raw = source.read_bytes()
    funcs = source.with_name(source.name.replace('.jited.bin', '.funcs.txt'))
    functions = [(int(a, 16), int(size)) for a, size in
                 (line.split() for line in funcs.read_text().splitlines())]
    command = ['objdump', '-D', '-b', 'binary', '-m', 'i386:x86-64', '--insn-width=16', str(source)]
    proc = subprocess.run(command, capture_output=True)
    (destination / f'prog-{program_id}.stdout').write_bytes(proc.stdout)
    (destination / f'prog-{program_id}.stderr').write_bytes(proc.stderr)
    proc.check_returncode()
    insns = {}
    for line in proc.stdout.decode().splitlines():
        match = re.match(r'^\s*([0-9a-f]+):\s*((?:[0-9a-f]{2} )+)\s*([^\s]+)(?:\s+(.*))?$', line)
        if match:
            ip = int(match[1], 16)
            insns[ip] = dict(offset=ip, size=len(match[2].split()),
                             mnemonic=match[3], operands=match[4] or '')
    if sum(i['size'] for i in insns.values()) != len(raw):
        raise ValueError(('Disassembly did not cover captured bytes', source))
    edges = {ip: [] for ip in insns}
    branches, indirect = [], []
    for ip, insn in insns.items():
        mnemonic, operands = insn['mnemonic'], insn['operands']
        while mnemonic in ('bnd', 'notrack', 'rep', 'repz', 'repnz', 'data16',
                           'addr32', 'cs', 'ds', 'ss', 'es', 'rex.W', 'rex') and operands:
            words = operands.split(None, 1)
            mnemonic, operands = words[0], words[1] if len(words) > 1 else ''
        next_ip = ip + insn['size']
        if mnemonic.startswith('j') or mnemonic.startswith('loop'):
            target = re.match(r'^(?:0x)?([0-9a-f]+)(?:\s|$)', operands)
            if target:
                target = int(target[1], 16)
                branches.append(dict(**insn, target=target, backward=target <= ip))
                if target in insns:
                    edges[ip].append(target)
            else:
                indirect.append(insn)
            if mnemonic != 'jmp' and next_ip in insns:
                edges[ip].append(next_ip)
        elif not mnemonic.startswith('ret') and mnemonic not in ('ud2', 'int3', 'hlt'):
            if next_ip in insns:
                edges[ip].append(next_ip)
    cycles = [group for group in components(edges)
              if len(group) > 1 or group[0] in edges[group[0]]]
    reachable, pending = set(), [0]
    while pending:
        node = pending.pop()
        if node in edges and node not in reachable:
            reachable.add(node)
            pending.extend(edges[node])
    result = dict(program_id=program_id, source=str(source), sha256=hashlib.sha256(raw).hexdigest(),
        bytes=len(raw), command=command, returncode=proc.returncode,
        functions=[dict(address=hex(a), bytes=size, offset64=a % 64, offset4096=a % 4096)
                   for a, size in functions],
        branches=branches, indirect_jumps=indirect,
        cycles=[dict(instruction_offsets=group, start=min(group), end=max(group),
                     reachable_from_first_entry=bool(set(group) & reachable),
                     instruction_bytes=sum(insns[ip]['size'] for ip in group),
                     backward_branches=[b for b in branches if b['backward']
                                        and b['offset'] in group and b['target'] in group])
                for group in cycles])
    if len(functions) == 1:
        base = functions[0][0]
        for cycle in result['cycles']:
            cycle['start_address'] = hex(base + cycle['start'])
            cycle['start_mod64'] = (base + cycle['start']) % 64
            cycle['start_mod4096'] = (base + cycle['start']) % 4096
    return result


def main():
    os.sched_setaffinity(0, {16, 18})
    destination = HERE / 'layout-disassembly'
    destination.mkdir(exist_ok=False)
    capture = HERE / 'late-d295-hot/capture'
    snapshot = json.loads((capture / 'maps/snapshot.json').read_text())
    installed = json.loads((HERE / 'installed-review.json').read_text())
    programs = {p['id']: p for p in snapshot['programs']}
    arrays = [m for m in snapshot['maps'] if m['name'] == 'tp_calls']
    targets = {int.from_bytes(bytes.fromhex(q['value']), 'little')
               for m in arrays for q in m['queries'] if q['returncode'] == 0}
    ids = sorted(targets | {707, 708})
    report = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
        order='Coordinator17:17Z native-only variation; retained captures only',
        capture=str(capture), root_original_id=707, root_native_id=708,
        arrays=arrays, program_counters={i: programs[i] for i in ids},
        code={i: code(capture / 'progs', i, destination) for i in ids},
        map_operands=[dict(label=r['label'], source=r['installed'], maps={
            name: [dict(offset=p['offset'], pointer=hex(p['pointer']),
                        offset64=p['pointer'] % 64, offset4096=p['pointer'] % 4096)
                   for p in patches] for name, patches in r['maps'].items()})
            for r in installed['records']],
        limits=['Functional capture155140_665650, not any of the three timing runs.',
                'Both tp_calls maps retained; truncated name alone does not identify the root binding.',
                'CFG cycles are static, including unreachable cold blocks. Indirect destinations and dynamic iteration counts are unknown.',
                'Calls fall through in this intraprocedural CFG; called kernel routines are not included.',
                'Multi-function concatenated dumps have per-function addresses but no claimed global byte-offset address.',
                'Map pointers identify map objects, not per-CPU element storage or physical placement.',
                'Zero target counters do not prove either execution or non-execution through tail jumps.',
                'No causality claim, guest/compiler run, source/flag/kernel/framework change.'])
    with (HERE / 'layout.json').open('x') as stream:
        stream.write(json.dumps(report, indent=2) + '\n')
    for ident, row in report['code'].items():
        print(ident, row['bytes'], 'cycles', len(row['cycles']),
              'entry_reachable', sum(c['reachable_from_first_entry'] for c in row['cycles']),
              'backedges', sum(len(c['backward_branches']) for c in row['cycles']),
              'counters', programs[ident]['run_count'], programs[ident]['run_time_ns'])


if __name__ == '__main__':
    main()
