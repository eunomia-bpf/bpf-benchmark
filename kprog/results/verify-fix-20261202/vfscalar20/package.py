from pathlib import Path
import csv, gzip, hashlib, json, re, shutil, subprocess, sys

root = Path('/workspaces/repository')
kind = sys.argv[1]
raw = Path('/workspaces/kprog-raw/verify-fix-scalar20-' + kind + '-20261202')
dst = root / 'kprog/results/verify-fix-20261202/vfscalar20' / ('context' if kind == 'context' else 'filter-argument/trial')
dst.mkdir(parents=True, exist_ok=True)
assert (raw/'exit-code.txt').exists(), 'Writer window is still running'
names = ('source-commit.txt', 'verify-commit.txt', 'compiler-sha256.txt',
         'candidate-compiler-sha256.txt', 'candidate.patch', 'hunk-state.txt',
         'exit-code.txt', 'ended.txt', 'affected.tsv', 'affected-verdicts.json',
         'baseline-path.txt', 'counts.tsv', 'all-verdicts.json', 'window.log')
for name in names:
    if (raw/name).is_file():
        shutil.copyfile(raw/name, dst/name)
source = (raw/'source-commit.txt').read_text().strip()
tool = (raw/'verify-commit.txt').read_text().strip()
records = []
if (raw/'affected.tsv').exists():
    for row in csv.reader((raw/'affected.tsv').open(), delimiter='\t'):
        run, app, post, entry, native, meta = row[:6]
        key = run + '-' + post
        generated = raw/'gen'/key
        obj = generated/'trusted_x86.bpf.o'
        verdict = raw/'verdicts'/(key+'.json')
        rec = dict(run=run, app=app, post=post, entry=entry,
                   source_commit=source, verify_commit=tool,
                   native_sha256=hashlib.sha256(Path(native).read_bytes()).hexdigest())
        if (generated/'gen.json').exists():
            rec['generation'] = json.loads((generated/'gen.json').read_text())
        if verdict.exists():
            rec['verdict'] = json.loads(verdict.read_text())
        if obj.exists():
            rec['bpf_sha256'] = hashlib.sha256(obj.read_bytes()).hexdigest()
            asm = subprocess.check_output(['llvm-objdump-18','-d',str(obj)], text=True)
            offsets = [abs(int(x, 0)) for x in re.findall(r'r10([+-](?:0x[0-9a-fA-F]+|[0-9]+))', asm.replace(' ',''))]
            rec['max_direct_stack_offset'] = max(offsets, default=0)
            (dst/(key+'.disassembly.txt.gz')).write_bytes(gzip.compress(asm.encode(), mtime=0))
        log = raw/'verdicts'/(key+'.log.gz')
        if log.exists():
            content = gzip.decompress(log.read_bytes())
            (dst/(key+'.log.gz')).write_bytes(gzip.compress(content, mtime=0))
            lines = content.decode(errors='replace').splitlines()
            errors = [line for line in lines if re.search(r'invalid|unbounded|expected=|stack depth|processed .* insns|too large', line)]
            rec['checker_lines'] = errors[-10:]
        records.append(rec)
(dst/'programs.json').write_text(json.dumps(records, indent=2)+'\n')
print(json.dumps(dict(kind=kind, source_commit=source, verify_commit=tool, records=records), indent=2))
