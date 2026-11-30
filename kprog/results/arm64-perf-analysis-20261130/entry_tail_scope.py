#!/usr/bin/env python3
"""Read retained ARM ELF call edges and entry pairs; never link or execute P."""
from pathlib import Path
from elftools.elf.elffile import ELFFile
import csv, hashlib, struct
OUT = Path(__file__).resolve().parent
BASE = Path('/var/tmp/kprog-tmp/coord-arm-natives/root.run11-20261129/artifacts/user/native-bpf/arm64')

def write(name, rows):
    with (OUT / name).open('w') as f:
        w = csv.DictWriter(f, rows[0].keys(), delimiter='\t', lineterminator='\n')
        w.writeheader(); w.writerows(rows)

def read_object(path):
    raw = path.read_bytes()
    with path.open('rb') as f:
        elf = ELFFile(f); tab = elf.get_section_by_name('.symtab')
        funcs = {}; names = {}; calls = {}; jumps = {}
        for s in tab.iter_symbols():
            idx = s['st_shndx']
            if s['st_info']['type'] != 'STT_FUNC' or not s['st_size'] or not isinstance(idx, int):
                continue
            sec = elf.get_section(idx); start = s['st_value']; at = start - sec['sh_addr']
            key = (idx, start); code = sec.data()[at:at + s['st_size']]
            funcs.setdefault(key, (s.name, code)); names[s.name] = key
        for sec in elf.iter_sections():
            if sec['sh_type'] != 'SHT_RELA': continue
            for r in sec.iter_relocations():
                if r['r_info_type'] not in (282, 283): continue
                s = tab.get_symbol(r['r_info_sym']); idx = s['st_shndx']
                target = (idx, s['st_value'] + r['r_addend']) if isinstance(idx, int) and elf.get_section(idx)['sh_flags'] & 4 else None
                table = calls if r['r_info_type'] == 283 else jumps
                table[(sec['sh_info'], elf.get_section(sec['sh_info'])['sh_addr'] + r['r_offset'])] = (s.name, target)
    return hashlib.sha256(raw).hexdigest(), funcs, names, calls, jumps

def words(code):
    if len(code) % 4: raise ValueError('unaligned ARM function')
    return struct.unpack('<' + 'I' * (len(code) // 4), code)

def entry_pairs(code):
    saves = [0] * 4; loads = [0] * 4; positions = []
    for i, u in enumerate(words(code)):
        if u & 0x7c000000 != 0x28000000 or u & 0xc0000000 != 0x80000000 or (u >> 5) & 31 != 31:
            continue
        regs = [u & 31, (u >> 10) & 31]
        if not all(19 <= r <= 22 or r == 30 for r in regs) or not any(19 <= r <= 22 for r in regs):
            continue
        positions.append(hex(i * 4)); counts = loads if (u >> 22) & 1 else saves
        for r in regs:
            if 19 <= r <= 22: counts[r - 19] += 1
    # This describes the current entry-pair matcher, not final proof ABI output.
    valid = all((s == 0 and l == 0) or (s == 1 and l > 0) for s, l in zip(saves, loads))
    mask = sum(1 << i for i, (s, l) in enumerate(zip(saves, loads)) if s or l) if valid else 0
    return hex(mask), len(positions) if valid else 0, ','.join(positions), valid

def kernel_extra_pairs(code):
    """Source candidate only: offset higher-register prologue pairs."""
    ws = words(code); pairs = []; saves = [0] * 6; loads = [0] * 6
    def pair(u):
        if u & 0x7c000000 != 0x28000000 or u & 0xc0000000 != 0x80000000 or (u >> 5) & 31 != 31:
            return None
        return bool((u >> 22) & 1), u & 31, (u >> 10) & 31
    def reg(r): return 19 <= r <= 30
    prefix = 0; prefix_writeback = False
    for i, u in enumerate(ws):
        v = pair(u)
        if v is not None and not v[0] and reg(v[1]) and reg(v[2]):
            prefix_writeback |= ((u >> 23) & 3) != 2
        elif u == 0xd503201f or u & 0xff8003ff == 0xd10003ff:
            pass
        elif u & 0xffc00000 == 0xf9000000 and (u >> 5) & 31 == 31 and reg(u & 31):
            pass
        elif u & 0xff8003ff == 0x910003fd:
            return dict(prefix_words=prefix,higher_pair_stores='',higher_pair_loads='',candidate_store_offsets='',candidate_restore_offsets='',candidate_NOP_words=0,classification='frame-pointer prologue; preserve existing entry',scope='retained original P source candidate only')
        else:
            break
        prefix = i + 1
    for i, u in enumerate(ws):
        v = pair(u)
        if v is None: continue
        load, a, b = v; pairs.append((i, u, load, a, b))
        for r in [a, b]:
            if 23 <= r <= 28: (loads if load else saves)[r - 23] += 1
    def terminal_restore(i):
        for u in ws[i + 1:]:
            if u & 0xfffffc1f == 0xd65f0000:
                return (u >> 5) & 31 == 30
            if u == 0xd503201f or u & 0xff8003ff == 0x910003ff: continue
            v = pair(u)
            if v is not None and v[0] and (u >> 23) & 3 == 2 and reg(v[1]) and reg(v[2]): continue
            if u & 0xffc00000 == 0xf9400000 and (u >> 5) & 31 == 31 and reg(u & 31): continue
            return False
        return False
    candidate_stores = []; candidate_loads = []
    regular = all((a == 0 and b == 0) or (a == 1 and b > 0) for a, b in zip(saves, loads))
    reason = 'no matching higher prologue pair'
    if prefix_writeback: reason = 'non-offset prologue pair; preserve existing frame'
    elif not regular: reason = 'additional/unmatched higher-register pair accesses; preserve body spills'
    else:
        for i, u, load, a, b in pairs:
            if i >= prefix or load or (u >> 23) & 3 != 2: continue
            if not all(23 <= r <= 28 for r in [a, b]): continue
            matching = [j for j, v, is_load, _, _ in pairs if is_load and (v & ~(1 << 22)) == u]
            if not matching or not all(terminal_restore(j) for j in matching):
                candidate_stores = []; candidate_loads = []; reason = 'nonterminal or unmatched restore; preserve existing entry'
                break
            candidate_stores.append(i); candidate_loads.extend(matching)
        if candidate_stores: reason = 'full-kernel-frame-bound extra-entry save candidate only'
    return dict(prefix_words=prefix,higher_pair_stores=','.join(map(str,saves)),higher_pair_loads=','.join(map(str,loads)),candidate_store_offsets=','.join(hex(i * 4) for i in candidate_stores),candidate_restore_offsets=','.join(hex(i * 4) for i in candidate_loads),candidate_NOP_words=len(candidate_stores)+len(set(candidate_loads)),classification=reason,scope='retained original P only; not proof-mode modification, final link output or memory-op timing')

cache = {}; result = []; sites = []; extra_results = []
for metric in csv.DictReader((OUT / 'static-P-metrics.tsv').open(), delimiter='\t'):
    path = BASE / metric['app'] / metric['object']
    if path not in cache: cache[path] = read_object(path)
    digest, funcs, names, calls, jumps = cache[path]
    if digest != metric['P_sha256']: raise ValueError('retained object identity changed: ' + str(path))
    entry = names[metric['symbol']]; queue = [entry]; seen = set(); tails = []; blrs = []; brs = []; unresolved = []; external = []; exits = []; direct_calls = 0
    while queue:
        key = queue.pop()
        if key in seen: continue
        seen.add(key); name, code = funcs[key]
        for i, u in enumerate(words(code)):
            pc = key[1] + i * 4; reloc = calls.get((key[0], pc))
            if reloc is not None:
                direct_calls += 1
                target_name, target = reloc
                if target is not None:
                    if target in funcs: queue.append(target)
                    else: unresolved.append((name, hex(pc), target_name))
                else:
                    external.append(target_name)
                    if target_name == 'bpf_tail_call': tails.append((name, hex(pc), target_name))
            elif u & 0xfc000000 == 0x94000000:
                direct_calls += 1
                imm = u & 0x03ffffff
                if imm & (1 << 25): imm -= 1 << 26
                target = (key[0], pc + imm * 4)
                if target in funcs: queue.append(target)
                else: unresolved.append((name, hex(pc), 'raw BL to ' + hex(target[1])))
            elif (key[0], pc) in jumps:
                exits.append((name, hex(pc), 'JUMP26; not followed as an ordinary call'))
            elif u & 0xfc000000 == 0x14000000:
                imm = u & 0x03ffffff
                if imm & (1 << 25): imm -= 1 << 26
                target_pc = pc + imm * 4
                if not key[1] <= target_pc < key[1] + len(code):
                    exits.append((name, hex(pc), 'B exits function to ' + hex(target_pc)))
            elif u & 0xfffffc1f == 0xd63f0000: blrs.append((name, hex(pc), 'BLR; target not classified'))
            elif u & 0xfffffc1f == 0xd61f0000: brs.append((name, hex(pc), 'BR; target not classified'))
    mask, nops, offsets, pair_valid = entry_pairs(funcs[entry][1])
    ordinary_seed = direct_calls == 0 and not (tails or blrs or brs or unresolved or exits)
    if tails: verdict = 'named tail in direct-call closure: preserve full tail frame'
    elif blrs or brs or unresolved or exits: verdict = 'no named tail found; opaque control flow prevents a no-tail conclusion'
    else: verdict = 'no named tail/opaque branch in retained direct-call closure; candidate only, not final-P eligibility proof'
    result.append(dict(app=metric['app'],entry=metric['symbol'],object=str(path),object_sha256=digest,reachable_functions=len(seen),direct_call_sites=direct_calls,call_free_seed_candidate=ordinary_seed,named_tail_sites=len(tails),indirect_BLR_sites=len(blrs),indirect_BR_sites=len(brs),unresolved_direct_calls=len(unresolved),direct_branch_exit_sites=len(exits),external_call_names=','.join(sorted(set(external))),entry_pair_matcher_mask=mask,entry_pair_matcher_nop_words=nops,entry_pair_offsets=offsets,entry_pair_matcher_valid=pair_valid,classification=verdict,scope='retained run11 P before final LTO; not loaded B metadata, installed bytes, dynamic reachability or time'))
    extra_results.append(dict(app=metric['app'],entry=metric['symbol'],object=str(path),object_sha256=digest,symbol_sha256=hashlib.sha256(funcs[entry][1]).hexdigest(),**kernel_extra_pairs(funcs[entry][1])))
    for kind, records in [('named tail', tails), ('indirect BLR', blrs), ('indirect BR', brs), ('unresolved direct call', unresolved), ('direct branch exit', exits)]:
        for caller, pc, detail in records:
            sites.append(dict(app=metric['app'],entry=metric['symbol'],caller=caller,object_pc=pc,kind=kind,detail=detail,object_sha256=digest))
write('entry-tail-scope.tsv', result)
write('entry-tail-boundaries.tsv', sites)
write('entry-extra-save-scope.tsv', extra_results)
for r in extra_results: print('EXTRA',r['app'],r['entry'],r['candidate_NOP_words'],r['classification'])
for r in result:
    print(r['app'], r['entry'], 'functions', r['reachable_functions'], 'calls', r['direct_call_sites'], 'call-free seed', r['call_free_seed_candidate'], 'tail', r['named_tail_sites'], 'BLR/BR', r['indirect_BLR_sites'], r['indirect_BR_sites'], 'mask', r['entry_pair_matcher_mask'])

# Audit only manifest rows with explicit full symbols. Truncated program-only
# rows are counted separately and are never guessed into function identities.
import json
catalog = []; writebacks = []
for manifest in sorted(BASE.glob('*/manifest.json')):
    entries = json.loads(manifest.read_text())['objects']
    seen = set(); no_symbol = 0; missing = 0; matched = 0; accepted = 0; wb_entries = 0
    for item in entries:
        if 'symbol' not in item:
            no_symbol += 1
            continue
        identity = (item['native_object'], item['symbol'])
        if identity in seen: continue
        seen.add(identity); path = manifest.parent / identity[0]
        if not path.is_file():
            missing += 1
            continue
        if path not in cache: cache[path] = read_object(path)
        digest, funcs, names, _, _ = cache[path]
        if identity[1] not in names:
            missing += 1
            continue
        matched += 1; key = names[identity[1]]; code = funcs[key][1]
        mask, nop_count, positions, valid = entry_pairs(code)
        if not valid or not nop_count: continue
        accepted += 1; wb = []
        for value in positions.split(','):
            offset = int(value, 16); u = int.from_bytes(code[offset:offset + 4], 'little')
            mode = (u >> 23) & 3
            if mode not in (1, 3): continue
            imm = (u >> 15) & 127
            if imm & 64: imm -= 128
            wb.append(dict(app=manifest.parent.name,object=str(path),object_sha256=digest,symbol=identity[1],symbol_sha256=hashlib.sha256(code).hexdigest(),symbol_object_address=hex(key[1]),relative_offset=hex(offset),object_pc=hex(key[1] + offset),word=hex(u),operation='load' if (u >> 22) & 1 else 'store',registers=','.join('x'+str(r) for r in [u & 31, (u >> 10) & 31]),mode='post-index' if mode == 1 else 'pre-index',SP_delta=imm * 8,predicted_entry_mask=mask,scope='retained P matcher acceptance only; not a demonstrated stack corruption or installed code'))
        if wb: wb_entries += 1; writebacks.extend(wb)
    catalog.append(dict(app=manifest.parent.name,manifest=str(manifest),manifest_sha256=hashlib.sha256(manifest.read_bytes()).hexdigest(),manifest_rows=len(entries),rows_without_explicit_symbol=no_symbol,unique_explicit_entries=len(seen),matched_entries=matched,missing_object_or_symbol=missing,accepted_nonempty_pair_plans=accepted,accepted_writeback_entries=wb_entries,scope='explicit-symbol manifest catalog only; selector duplicates deduplicated, program-only rows not resolved'))
write('entry-pair-catalog.tsv', catalog)
write('entry-pair-writeback-sites.tsv', writebacks)
print('Explicit manifest entries', sum(r['matched_entries'] for r in catalog), 'writeback entries', sum(r['accepted_writeback_entries'] for r in catalog), 'writeback sites', len(writebacks))
