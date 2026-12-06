"""Attribute retained diagnostic scalar intervals to emitted and native code."""
from pathlib import Path
from collections import Counter, defaultdict, deque
import bisect
import gzip
import hashlib
import json
import re
import struct
import subprocess

RAW = Path('/workspaces/kprog-raw/arange137')
OLD = Path('/workspaces/kprog-raw/arange136')
GEN = Path('/workspaces/kprog-raw/arange134/gen')
OP = re.compile(r'^(\d+): \(([0-9a-f]{2})\) (.*)')
TOKEN = re.compile(r'(?<!\w)(R\d+(?:_w)?|fp-\d+(?:_w)?)=')


def mapping(obj):
    from elftools.elf.elffile import ELFFile
    with obj.open('rb') as f:
        elf = ELFFile(f)
        labels = []
        for cu in elf.get_dwarf_info().iter_CUs():
            for die in cu.iter_DIEs():
                a = die.attributes
                if die.tag == 'DW_TAG_label' and 'DW_AT_name' in a and 'DW_AT_decl_line' in a:
                    name = a['DW_AT_name'].value.decode()
                    m = re.fullmatch(r'arm64_l_([0-9a-f]+)(?:_.*)?', name)
                    if m:
                        labels.append((a['DW_AT_decl_line'].value, int(m[1], 16), name))
        labels.sort()
        btf = elf.get_section_by_name('.BTF').data()
        h = struct.unpack_from('<HBBIIIII', btf)
        strings = btf[h[3]+h[6]:h[3]+h[6]+h[7]]
        def string(i):
            return strings[i:strings.index(b'\0', i)].decode(errors='replace')
        ext = elf.get_section_by_name('.BTF.ext').data()
        h = struct.unpack_from('<HBBIIIIIII', ext)
        pos, end = h[3]+h[6], h[3]+h[6]+h[7]
        size = struct.unpack_from('<I', ext, pos)[0]
        pos += 4
        sources = []
        while pos < end:
            sec, count = struct.unpack_from('<II', ext, pos)
            pos += 8
            for _ in range(count):
                offset, file, text, lc = struct.unpack_from('<IIII', ext, pos)
                pos += size
                if string(sec) == 'kprobe/trusted':
                    sources.append(dict(B=offset//8, file=string(file), text=string(text), line=lc>>10))
        code = elf.get_section_by_name('kprobe/trusted').data()
    def describe(pc):
        result = {'B': pc}
        ix = bisect.bisect_right([s['B'] for s in sources], pc)-1
        if ix >= 0:
            s = sources[ix]
            result['source'] = s
            if s['line'] and s['file'].endswith('.bpf.c'):
                j = bisect.bisect_right([x[0] for x in labels], s['line'])-1
                if j >= 0:
                    result['native_P'] = hex(labels[j][1])
                    result['native_label'] = labels[j][2]
        return result
    return code, describe


def analyze(n, suffix, lo, hi, offsets):
    request = 'arm64_qemu_corpus_19700101_000003_665543-post-'+suffix
    base = OLD/f'diagnostic-{n}'
    identity = json.loads((base/'identity.json').read_text())
    obj = GEN/request/'trusted_arm64.bpf.o'
    assert hashlib.sha256(obj.read_bytes()).hexdigest() == identity['B_sha256']
    assert identity['context'] == json.loads((OLD/f'context-{n}.json').read_text())
    code, describe = mapping(obj)
    stores = {}
    for off in range(0, len(code), 8):
        op, regs, disp, imm = struct.unpack_from('<BBhi', code, off)
        if op in {0x63, 0x7b, 0x62, 0x7a} and regs&15 == 10 and disp in offsets:
            stores[off//8] = dict(op=op, register=regs>>4, offset=disp, immediate=imm)
    targets = set(range(lo, hi)) | stores.keys()
    visits, instructions = Counter(), {}
    tokens = defaultdict(lambda: defaultdict(Counter))
    pairs = Counter()
    summaries = []
    terminal = deque(maxlen=80)
    with gzip.open(base/'full-state.log.gz', 'rt', errors='replace') as f:
        for line in f:
            terminal.append(line)
            m = OP.match(line)
            if not m:
                if 'Processed ' in line or line.startswith('processed ') or 'verification time ' in line:
                    summaries.append(line.strip())
                continue
            pc = int(m[1])
            visits[pc] += 1
            if pc not in targets:
                continue
            instructions.setdefault(pc, m[3].split(';', 1)[0].strip())
            if ';' not in line:
                continue
            state = re.sub(r'\bid=\d+', 'id=*', line.split(';', 1)[1].strip())
            matches = list(TOKEN.finditer(state))
            for i, match in enumerate(matches):
                end = matches[i+1].start() if i+1 < len(matches) else len(state)
                tokens[pc][match[1]][state[match.end():end].strip()] += 1
            if pc == 19717:
                pairs[state] += 1
    rows = []
    for pc in sorted(targets & visits.keys()):
        row = describe(pc)
        row.update(instruction=instructions[pc], visits=visits[pc],
                   tokens={k:dict(distinct=len(c), counts=dict(c)) for k,c in tokens[pc].items()})
        if pc in stores:
            row['spill_store'] = stores[pc]
        rows.append(row)
    static = []
    for pc in sorted(stores):
        if lo-5000 <= pc < hi:
            row = describe(pc)
            row['spill_store'] = stores[pc]
            row['captured_visits'] = visits[pc]
            static.append(row)
    proof = GEN/request/'trusted_arm64.proof.o'
    report = dict(request=request, source_commit=identity['source_commit'],
                  B_sha256=identity['B_sha256'], proof_sha256=hashlib.sha256(proof.read_bytes()).hexdigest(),
                  context_sha256=hashlib.sha256((OLD/f'context-{n}.json').read_bytes()).hexdigest(),
                  diagnostic_gzip_sha256=hashlib.sha256((base/'full-state.log.gz').read_bytes()).hexdigest(),
                  log_bytes=identity['log_bytes'], capacity=identity['capacity'],
                  observation_scope='retained rotating log window; only allocation id numbers normalized',
                  instruction_visits=sum(visits.values()), distinct_instructions=len(visits),
                  checker_summary_lines=summaries[-12:], rows=rows, static_spill_stores=static,
                  loop_compare_states=dict(pairs))
    (RAW/f'evidence-{n}.json').write_text(json.dumps(report, indent=2)+'\n')
    (RAW/f'terminal-{n}.log').write_text(''.join(terminal))
    (RAW/f'terminal-{n}.json').write_text(json.dumps(dict(status='refused', diagnostic=True))+'\n')
    result = subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py',
                             'lookup',str(obj),str(OLD/f'context-{n}.json')],capture_output=True,text=True)
    (RAW/f'lookup-{n}.json').write_text(result.stdout)
    assert result.returncode == 0, result.stderr
    print(suffix, 'captured visits', report['instruction_visits'], 'index retained', result.returncode)
    for pc, token in ([(19721,'R1'),(19720,'R7'),(19724,'R0')] if n == 1 else
                      [(37657,'R1'),(37661,'R1'),(37664,'R1'),(37668,'R2')]):
        print('B'+str(pc),token,'variants',len(tokens[pc][token]),'visits',visits[pc])


if __name__ == '__main__':
    RAW.mkdir(parents=True, exist_ok=True)
    analyze(1, '3JT6pR', 19685, 19730, {-320,-416,-432,-440})
    analyze(2, 'fSeJSO', 37635, 37720, {-344,-352,-312,-240})
