#!/usr/bin/env python3
"""Inventory direct SP uses in retained P; never execute/link P or inspect images."""
from pathlib import Path
from io import BytesIO
from elftools.elf.elffile import ELFFile
import csv, hashlib, json, re, subprocess
OUT = Path(__file__).resolve().parent
SCRATCH = Path('/var/tmp/kprog-tmp/armperf')

def sha(data): return hashlib.sha256(data).hexdigest()
def integer(text): return int(text.strip().removeprefix('#'), 0)
def width(mnemonic, reg):
    if mnemonic in ('ldrb','strb','ldurb','sturb','ldrsb'): return 1
    if mnemonic in ('ldrh','strh','ldurh','sturh','ldrsh'): return 2
    if mnemonic in ('ldrsw','ldursw','ldpsw'): return 4
    return dict(x=8,w=4,q=16,d=8,s=4,h=2,b=1).get(reg[0])

rows = []; refs = []
for record in csv.DictReader((OUT / 'lse-entry-extra-candidates.tsv').open(), delimiter='\t'):
    path = Path(record['object']); raw = path.read_bytes()
    if sha(raw) != record['object_sha256']: raise ValueError('candidate object identity changed: ' + str(path))
    elf = ELFFile(BytesIO(raw)); matches = [s for s in elf.get_section_by_name('.symtab').iter_symbols() if s.name == record['entry'] and s['st_info']['type'] == 'STT_FUNC']
    if len(matches) != 1: raise ValueError('expected one named function: ' + record['entry'])
    sym = matches[0]; section = elf.get_section(sym['st_shndx']); start = sym['st_value']; size = sym['st_size']
    code = section.data()[start - section['sh_addr']:start - section['sh_addr'] + size]
    if sha(code) != record['symbol_sha256']: raise ValueError('candidate function identity changed')
    candidate = {int(v,16) for key in ('candidate_store_offsets','candidate_restore_offsets') for v in record[key].split(',') if v}
    slots = []
    for value in record['candidate_store_offsets'].split(','):
        offset = int(value,16); word = int.from_bytes(code[offset:offset+4], 'little')
        imm = (word >> 15) & 127
        if imm & 64: imm -= 128
        slots.append((imm * 8,imm * 8 + 16))
    data = subprocess.check_output(['aarch64-linux-gnu-objdump','-dr','--disassemble=' + record['entry'],str(path)],stdin=subprocess.DEVNULL)
    if sha(path.read_bytes()) != record['object_sha256']: raise ValueError('object changed during static disassembly')
    dis = SCRATCH / ('step20-' + record['app'] + '-' + path.name + '-' + record['entry'] + '.disassembly')
    dis.write_bytes(data); memory = []; overlaps = []; addresses = []; sp_changes = []; unresolved = []; parsed = 0
    for line in data.decode().splitlines():
        match = re.match(r'^\s*([0-9a-f]+):\s+([0-9a-f]{8})\s+(\S+)\s*(.*)$',line)
        if not match: continue
        pc = int(match[1],16)
        if not start <= pc < start + size: continue
        offset = pc-start; word = int(match[2],16); mnemonic = match[3]; operands = match[4].split('//')[0].strip()
        if word != int.from_bytes(code[offset:offset+4], 'little'): raise ValueError('disassembly bytes differ from snapshot')
        parsed += 1
        if not re.search(r'\b(?:sp|wsp)\b',operands): continue
        kind = 'other SP reference'; begin = end = None
        if '[sp' in operands:
            kind = 'direct SP memory'
            m = re.search(r'\[sp(?:,\s*#(-?(?:0x[0-9a-f]+|[0-9]+)))?\]',operands)
            regs = operands.split('[',1)[0].strip(' ,').split(',')
            access = width(mnemonic,regs[0].strip())
            if m and access is not None and mnemonic.startswith(('ld','st')):
                begin = integer(m[1]) if m[1] else 0
                end = begin + access * (2 if mnemonic.startswith(('ldp','stp')) else 1)
                if '!' in operands or re.search(r'\],',operands):
                    unresolved.append(hex(offset) + ':writeback memory')
                memory.append(offset)
                if offset not in candidate and any(begin < hi and lo < end for lo,hi in slots): overlaps.append(offset)
            else: unresolved.append(hex(offset) + ':unclassified SP memory')
        elif re.match(r'^(?:w?sp),',operands):
            kind = 'SP assignment'; sp_changes.append((offset,mnemonic,operands))
        elif mnemonic in ('add','sub','mov') and re.search(r',\s*(?:sp|wsp)(?:,|$)',operands):
            kind = 'SP-derived address'; addresses.append((offset,mnemonic,operands))
        else: unresolved.append(hex(offset) + ':other SP instruction')
        refs.append(dict(app=record['app'],entry=record['entry'],relative_offset=hex(offset),object_pc=hex(pc),word=hex(word),mnemonic=mnemonic,operands=operands,kind=kind,direct_SP_begin=begin if begin is not None else '',direct_SP_end_exclusive=end if end is not None else '',candidate_NOP=offset in candidate,object_sha256=record['object_sha256'],symbol_sha256=record['symbol_sha256']))
    if parsed != size // 4: raise ValueError('incomplete static function disassembly: ' + record['entry'])
    derived_offsets = []
    for offset,mnemonic,operands in addresses:
        m = re.search(r',\s*(?:sp|wsp)(?:,\s*#(0x[0-9a-f]+|[0-9]+))?$',operands)
        if not m:
            unresolved.append(hex(offset) + ':unclassified SP-derived address')
            continue
        value = int(m[1],0) if m[1] else 0
        derived_offsets.append(-value if mnemonic == 'sub' else value)
    derived_hits = sorted({x for x in derived_offsets if any(lo <= x < hi for lo,hi in slots)})
    rows.append(dict(app=record['app'],entry=record['entry'],object=str(path),object_sha256=record['object_sha256'],symbol_sha256=record['symbol_sha256'],candidate_slot_ranges=json.dumps(slots),candidate_NOP_words=record['candidate_NOP_words'],direct_SP_memory_sites=len(memory),other_direct_memory_overlap_sites=','.join(hex(x) for x in overlaps),SP_changes=json.dumps(sp_changes),SP_derived_address_sites=len(addresses),SP_derived_offsets=json.dumps(sorted(set(derived_offsets))),SP_derived_starts_inside_candidate_slots=json.dumps(derived_hits),unclassified_SP_uses=json.dumps(unresolved),disassembly=str(dis),disassembly_sha256=sha(data),scope='original-P direct SP references only; no indirect-alias/callee/reachability proof, final kernel output or runtime acceptance'))
reference_path = SCRATCH / 'step20-slot-references.tsv'
with reference_path.open('w') as f:
    writer=csv.DictWriter(f,refs[0].keys(),delimiter='\t',lineterminator='\n'); writer.writeheader();writer.writerows(refs)
for row in rows:
    row['all_SP_references'] = str(reference_path)
    row['all_SP_references_sha256'] = sha(reference_path.read_bytes())
for name, records in [('lse-entry-slot-uses.tsv',rows)]:
    with (OUT / name).open('w') as f:
        writer=csv.DictWriter(f,records[0].keys(),delimiter='\t',lineterminator='\n'); writer.writeheader();writer.writerows(records)
for r in rows: print(r['app'],r['entry'],'overlaps',r['other_direct_memory_overlap_sites'],'unknown',r['unclassified_SP_uses'],'address-formations',r['SP_derived_address_sites'])
