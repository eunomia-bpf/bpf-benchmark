from pathlib import Path
from elftools.elf.elffile import ELFFile
import bisect, gzip, hashlib, json, re, struct, subprocess

R = Path('/workspaces/kprog-raw/arange105')
OLD = Path('/workspaces/kprog-raw/arange104')
REPO = Path('/workspaces/repository')
DEST = REPO / 'kprog/results/verify-tasks/arange105'
DEST.mkdir(parents=True, exist_ok=True)
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def run(args):
    return subprocess.check_output(args, cwd=REPO, stdin=subprocess.DEVNULL, text=True)

records = []
evidence = []
for verdict_file in sorted(OLD.glob('arange104-00*-verdicts.json')):
    for row in json.loads(verdict_file.read_text()):
        if 'verdict' not in row:
            continue
        key = row['request']
        B = OLD / 'gen' / key / 'trusted_arm64.bpf.o'
        proof = B.with_name('trusted_arm64.proof.o')
        phase = verdict_file.name.removesuffix('-verdicts.json')
        remote = json.loads((OLD / 'results' / phase / (phase + '-spark-identity.json')).read_text())
        local = json.loads((OLD / (phase + '-identity.json')).read_text())
        assert remote['input_archive_sha256'] == sha(OLD / (phase + '-input.tar.gz'))
        assert remote['verified_members'] == len(local['files'])
        for name, digest in remote['files'].items():
            assert sha(OLD / 'results' / phase / name) == digest
        guest_source = subprocess.check_output(['git', 'show', '77d98816de:kprog/verify/verify_guest.py'], cwd=REPO, stdin=subprocess.DEVNULL)
        assert hashlib.sha256(guest_source).hexdigest() == remote['verify_guest_sha256']
        log = Path(row['log'])
        summary = run(['python3', '/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py', str(log)]).strip().split('\t')
        target = int(summary[2][1:])
        assert row['verdict'] == 'refused' and target == 161639
        text = gzip.open(log, 'rt', errors='replace').read()
        assert 'BPF program is too large. Processed 16777217 insn' in text
        with B.open('rb') as fd:
            elf = ELFFile(fd)
            btf = elf.get_section_by_name('.BTF').data()
            h = struct.unpack_from('<HBBIIIII', btf)
            strings = btf[h[3]+h[6]:h[3]+h[6]+h[7]]
            def name(off):
                return strings[off:strings.index(b'\0', off)].decode(errors='replace')
            ext = elf.get_section_by_name('.BTF.ext').data()
            h = struct.unpack_from('<HBBIIIIIII', ext)
            pos = h[3]+h[6]
            end = pos+h[7]
            size = struct.unpack_from('<I', ext, pos)[0]
            pos += 4
            rows = []
            while pos < end:
                no, count = struct.unpack_from('<II', ext, pos)
                pos += 8
                for _ in range(count):
                    off, file, line, lc = struct.unpack_from('<IIII', ext, pos)
                    pos += size
                    if name(no) == 'kprobe/trusted':
                        rows.append(dict(B=off//8, line=lc>>10, source=name(line)))
            j = bisect.bisect_right([x['B'] for x in rows], target)-1
            selected = rows[j]
            assert selected['source'].strip() == '__a64_store_offset += ARM64_SIM_L_READ_REG(ARM64_X10);'
            instruction = elf.get_section_by_name('kprobe/trusted').data()[target*8:target*8+8]
            assert instruction[:2] == bytes([0x0c, 0x18])
        with proof.open('rb') as fd:
            elf = ELFFile(fd)
            symbol = next(s for s in elf.get_section_by_name('.symtab').iter_symbols() if s.name == 'generic_kprobe_process_event')
            base = symbol['st_value']
            section = elf.get_section(symbol['st_shndx']).name
        native = run(['/usr/bin/llvm-objdump-18', '-d', '--no-show-raw-insn', '--section='+section,
                      '--start-address='+str(base+0xbe8), '--stop-address='+str(base+0xc10), str(proof)])
        native_rows = []
        for line in native.splitlines():
            match = re.match(r'\s*([0-9a-f]+):\s+(.+)', line)
            if match:
                native_rows.append(dict(P=hex(int(match[1],16)-base), instruction=match[2]))
        assert any(x['P']=='0xbec' and 'str\tw8, [x0, w10, uxtw]' in x['instruction'] for x in native_rows)
        result = dict(request=key, source_commit=row['source_commit'], verdict=row['verdict'],
                      B=str(B), B_sha256=sha(B), log=str(log), log_sha256=sha(log),
                      processed=16777217, first_refusal_B=target, source_line=selected['line'],
                      source=selected['source'], native_P='0xbec', native_instruction='str w8, [x0, w10, uxtw]',
                      mapping='BTF destination-offset expression for 32-bit store; operand/width match in native proof disassembly',
                      instruction_hex=instruction.hex(), native_proof_sha256=sha(proof),
                      context=row['context'], index_key=row['index']['key'], claim_state='reserved',
                      verify_source_commit='c65d03ba6587a59916d4e33853e8757c12664b10',
                      verify_guest_sha256=remote['verify_guest_sha256'], phase=phase)
        records.append(result)
        evidence.append(dict(request=key, BTF_rows=rows[j-2:j+4], native=native_rows))
        for filename in [key+'.json', key+'.log.gz', phase+'-spark-identity.json']:
            src = OLD / 'results' / phase / filename
            (DEST / filename).write_bytes(src.read_bytes())
        (DEST / (key+'-context.json')).write_bytes(Path(row['context']).read_bytes())
        (DEST / (phase+'-identity.json')).write_bytes((OLD/(phase+'-identity.json')).read_bytes())

assert len(records) == 2
for filename, value in [('records.json', records), ('instruction-evidence.json', evidence)]:
    encoded = json.dumps(value, indent=2)+'\n'
    (R/filename).write_text(encoded)
    (DEST/filename).write_text(encoded)
for filename in ['candidate-comparison.json', 'load-records.json']:
    (DEST/filename).write_bytes((OLD/filename).read_bytes())
(DEST/'counts.tsv').write_text('application\tbefore_accepted\tafter_accepted\trequests\ntetragon\t0\t0\t15\ntracee\t0\t0\t6\n')
(DEST/'record.py').write_bytes(Path(__file__).read_bytes())
print('Recorded two indexed refusals: B161639, processed=16777217; native P0xbec. Identity and BTF checks passed.')
