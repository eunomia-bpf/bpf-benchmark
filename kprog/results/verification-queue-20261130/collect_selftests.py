"""Preserve completed stock/native selftests and report their actual coverage."""
from pathlib import Path
import hashlib
import json
import subprocess
import tarfile

HERE = Path(__file__).resolve().parent
STOCK = Path('/workspaces/kprog-raw/perf/kernel-selftests-20261130/setup-retry-0449')
NATIVE = Path('/workspaces/kprog-raw/perf/five-step-selftests-20261130/setup-retry-0449')
OUT = HERE / 'selftests-completed'
OUT.mkdir(exist_ok=True)
records = {}
for name, path in [('stock', STOCK), ('native', NATIVE)]:
    records[name] = dict(path=str(path), controller_exit=int((path/'controller-exit-code').read_text()),
        finished=(path/'controller-finished').read_text().strip(),
        files=[dict(path=str(p.relative_to(path)),bytes=p.stat().st_size,
                    sha256=hashlib.sha256(p.read_bytes()).hexdigest())
               for p in sorted(path.rglob('*')) if p.is_file()])
    command = ('set -euo pipefail; tar -C "$1" -cf - . | zstd -q -T2 -3 | '
               'split -b 48000000 - "$2"')
    if not list(OUT.glob(name+'.tar.zst.part-*')):
        subprocess.run(['bash','-c',command,'bash',str(path),str(OUT/(name+'.tar.zst.part-'))],check=True)
    parts = sorted(OUT.glob(name+'.tar.zst.part-*'))
    concatenate = subprocess.Popen(['cat', *map(str,parts)], stdout=subprocess.PIPE)
    decompress = subprocess.Popen(['zstd','-q','-dc'], stdin=concatenate.stdout, stdout=subprocess.PIPE)
    concatenate.stdout.close()
    archived = {}
    with tarfile.open(fileobj=decompress.stdout, mode='r|') as archive:
        for member in archive:
            if member.isfile():
                archived[str(Path(member.name))] = hashlib.sha256(archive.extractfile(member).read()).hexdigest()
    decompress.stdout.close()
    if decompress.wait() or concatenate.wait():
        raise RuntimeError('Archive decoding failed')
    expected = {row['path']:row['sha256'] for row in records[name]['files']}
    if archived != expected:
        raise RuntimeError('Archived files differ from original raw files')
    records[name]['archive_byte_comparison'] = 'all files equal'

    hashes = []
    for part in sorted(OUT.glob(name+'.tar.zst.part-*')):
        hashes.append(dict(path=part.name,bytes=part.stat().st_size,
                           sha256=hashlib.sha256(part.read_bytes()).hexdigest()))
    records[name]['parts'] = hashes
native = json.loads((NATIVE/'submissions/submissions.json').read_text())
catalog = json.loads(Path('/workspaces/.agent-state/kprog-ck/kernel-native-selftests/programs.json').read_text())
rows = catalog['programs']
summary = dict(collected_at=subprocess.check_output(['date','-u','+%FT%TZ'],text=True).strip(),
    stock_summary=next(line.decode('ascii') for line in reversed((STOCK/'run/test_progs.log').read_bytes().splitlines()) if line.startswith(b'Summary: ')),
    stock_exit=int((STOCK/'run/test_progs.exit-code').read_text()), native_counts=native['counts'],
    native_candidate_rows=sum(r['body']=='c' and r.get('compiled',False) and r.get('entry',False) for r in rows),
    catalog_rows=len(rows), c_rows=sum(r['body']=='c' for r in rows),
    asm_rows=sum(r['body']=='asm' for r in rows),
    negative_installed=[dict(file=r['file'],program=r['program'],request_id=r['request_id'],prog_id=r['prog_id'])
        for r in native['programs'] if r['expect']=='failure' and r['stage']=='installed'],
    native_executions=[dict(file=r['file'],program=r['program'],execution=r['execution'])
        for r in native['programs'] if r.get('native_executed')],
    scope='Completed finite sweeps, not all-pass. Native exit0 describes collection; 345 compiled C entries were attempted, not all 1917 catalog entries. Negative installation and generation/resource failures remain findings.')
records['summary'] = summary
(OUT/'collection.json').write_text(json.dumps(records,indent=2)+'\n')
(OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
negative=HERE.parent/'five-step-selftests-20261130/negative-acceptance'
with tarfile.open(NATIVE/'submissions/service-prulhwyb/251.success.tar.gz') as source:
    obj=Path('/var/tmp/kprog-tmp/perf/negative-251.bpf.o')
    obj.write_bytes(source.extractfile('request/generated/trusted_x86.bpf.o').read())
with (negative/'251.bpf.disassembly.txt').open('w') as output:
    subprocess.run(['llvm-objdump-20','-dr',str(obj)],stdout=output,stderr=subprocess.STDOUT,check=True)
print(json.dumps(summary,indent=2))
