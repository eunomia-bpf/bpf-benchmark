"""Record candidate frame extents, retained comparisons, and load contexts."""
import csv
import hashlib
import json
from pathlib import Path
import struct
import sys
from elftools.elf.elffile import ELFFile
sys.path.insert(0, '/workspaces/.agent-state/kprog-lanes/coordinator/tools')
import vindex
RAW = Path('/workspaces/kprog-raw/cxa-signedrange')
index = list(csv.DictReader(vindex.INDEX.open(), delimiter='\t'))
binary = Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b')
summary = []
for row in csv.reader((RAW / 'requests.tsv').open(), delimiter='\t'):
    key = row[0] + '-' + row[2]
    directory = RAW / 'gen' / key
    generation = json.loads((directory / 'gen.json').read_text())
    if generation['status'] != 'generated':
        summary.append(dict(request=key, generation=generation))
        continue
    obj = directory / 'trusted_arm64.bpf.o'
    prior = [r for r in index if r['request'] == key]
    reference = json.loads(prior[-1]['context'])
    artifact = json.loads((directory / 'artifacts.json').read_text())
    context = vindex.request_context(row, artifact, hashlib.sha256(binary.read_bytes()).hexdigest(), reference['inner_shapes'], reference['globals'])
    (RAW / (key + '.context.json')).write_text(json.dumps(context, indent=2) + '\n')
    retained = vindex.lookup(obj, context)
    (RAW / (key + '.lookup.json')).write_text(json.dumps(retained, indent=2) + '\n')
    comparison = ('same ' + vindex.digest(obj) if vindex.digest(obj) == prior[-1]['B_digest'] else 'different: canonical B digest')
    (RAW / (key + '.comparison.txt')).write_text(comparison + '\n')
    frames = []
    with obj.open('rb') as f:
        elf = ELFFile(f)
        for symbol in elf.get_section_by_name('.symtab').iter_symbols():
            if symbol['st_info']['type'] != 'STT_FUNC':
                continue
            data = elf.get_section(symbol['st_shndx']).data()
            code = data[symbol['st_value']:symbol['st_value'] + symbol['st_size']]
            extent = 0
            for offset in range(0, len(code), 8):
                op, regs, off, imm = struct.unpack_from('<BBhi', code, offset)
                if op & 7 in (1, 2, 3) and ((regs >> 4) if op & 7 == 1 else regs & 15) == 10:
                    extent = max(extent, -off)
                if op == 0xbf and regs >> 4 == 10 and offset + 16 <= len(code):
                    nxt, nr, _, ni = struct.unpack_from('<BBhi', code, offset + 8)
                    if nxt == 7 and nr & 15 == regs & 15:
                        extent = max(extent, -ni)
            frames.append(dict(function=symbol.name, instructions=len(code) // 8, direct_extent=extent, rounded_direct_extent=(extent + 31) // 32 * 32))
    measurement = dict(frames=frames, combined_bytes=sum(item['rounded_direct_extent'] for item in frames), method='sum of all emitted function frame extents')
    (RAW / (key + '.frame.json')).write_text(json.dumps(measurement, indent=2) + '\n')
    if row[2] == 'post-1DUesK':
        (RAW / 'accepted-control.json').write_text(json.dumps(dict(request=key, comparison=comparison, retained=retained), indent=2) + '\n')
    summary.append(dict(request=key, seconds=generation['seconds'], frames=measurement, retained_match=retained.get('match'), verdict=retained.get('verdict'), comparison=comparison))
(RAW / 'prepared.json').write_text(json.dumps(summary, indent=2) + '\n')
print(json.dumps(summary))
