import csv, gzip, json, re, struct, subprocess
from pathlib import Path
from elftools.elf.elffile import ELFFile

D = Path('/workspaces/kprog-raw/sweeprest1')
INDEX = Path('/workspaces/kprog-raw/coordinator/vindex.tsv')
rows = list(csv.DictReader((D / 'inventory.tsv').open(), delimiter='\t'))
index = list(csv.DictReader(INDEX.open(), delimiter='\t'))

def mapping(obj, instruction):
    with open(obj, 'rb') as stream:
        elf = ELFFile(stream)
        b = elf.get_section_by_name('.BTF').data()
        h = struct.unpack_from('<HBBIIIII', b)
        strings = b[h[3] + h[6]:h[3] + h[6] + h[7]]
        ext = elf.get_section_by_name('.BTF.ext').data()
        h = struct.unpack_from('<HBBIIIIIII', ext)
        pos, end = h[3] + h[6], h[3] + h[6] + h[7]
        size = struct.unpack_from('<I', ext, pos)[0]
        pos += 4
        found = []
        while pos < end:
            section, n = struct.unpack_from('<II', ext, pos)
            pos += 8
            for _ in range(n):
                off, file, line, num = struct.unpack_from('<IIII', ext, pos)
                pos += size
                if off // 8 <= instruction:
                    text = strings[line:strings.find(b'\0', line)].decode(errors='replace')
                    found.append((off // 8, num >> 10, text.strip()))
        return max(found, default=(0, 0, 'missing line record'))

for row in rows:
    req = row['request']
    records = [r for r in index if r['request'] == req and r['verdict'] in ('accepted', 'refused')]
    accepted = [r for r in records if r['verdict'] == 'accepted']
    current = max(accepted or records, key=lambda r: r['time']) if records else None
    if current:
        context = D / (req.split('-')[-1] + '-context.json')
        context.write_text(current['context'])
        command = ['python3', '/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py',
                   'lookup', current['object'], str(context)]
        result = subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True, text=True)
        (D / (req.split('-')[-1] + '-lookup.json')).write_text(json.dumps(
            dict(rc=result.returncode, stdout=result.stdout, stderr=result.stderr), indent=2))
        row.update(current_verdict=current['verdict'], indexed_task=current['task'],
                   current_object=current['object'], current_context=str(context))
        row['latest_index_time'] = current['time']
    else:
        row['latest_index_time'] = ''
    initial = next((r for r in records if r['task'] in ('asweep2', 'asweep3')), None)
    row['first_refusal'] = 'layout-exceeded; no load; combined frame 800 B'
    row['P_mapping'] = 'layout analysis; no checker instruction'
    if initial:
        result = subprocess.run(['python3', '/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',
                                 initial['log']], stdin=subprocess.DEVNULL, capture_output=True, text=True)
        summary = result.stdout.strip()
        row['first_refusal'] = summary
        matched = re.search(r'\tB(\d+)\t', summary)
        if matched:
            try:
                b, line, text = mapping(initial['object'], int(matched[1]))
                row['P_mapping'] = f'BTF C line {line}, B{b}: {text}'
            except (OSError, ValueError) as e:
                row['P_mapping'] = str(e)
        else:
            row['P_mapping'] = 'no instruction index in retained checker summary'
    if req.endswith('post-Z9ztjU'):
        row['P_mapping'] += '; native execve_send+0x7c8 (object 0x15f8): adds x2, x23, x25'
with (D / 'inventory.tsv').open('w') as stream:
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), delimiter='\t')
    writer.writeheader()
    writer.writerows(rows)
print('inventory', len(rows), 'accepted', sum(r['current_verdict'] == 'accepted' for r in rows))
