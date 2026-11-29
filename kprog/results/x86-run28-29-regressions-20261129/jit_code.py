"""Compare actual retained kernel JIT dumps for the diagnosed hot programs."""
from pathlib import Path
import datetime
import difflib
import json
import os
import re
import subprocess
import tarfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EXPECTED = {'generic_tracepo': (13625, 13643), 'generic_kprobe_': (1401, 1419),
            'native_tracer_e': (3665, 3665)}


def read(label, parts, predicate, side):
    rows = []
    cat = subprocess.Popen(['cat', *map(str, parts)], stdout=subprocess.PIPE)
    with (HERE / (label+'-jit-archive.stderr')).open('wb') as error:
        decode = subprocess.Popen(['zstd', '-dc'], stdin=cat.stdout, stdout=subprocess.PIPE, stderr=error)
        cat.stdout.close()
        with tarfile.open(fileobj=decode.stdout, mode='r|') as archive:
            for member in archive:
                if not member.isfile() or not predicate(member.name):
                    continue
                match = re.fullmatch(r'prog-(\d+)-(.*)\.jited\.bin', Path(member.name).name)
                if not match or match[2] not in EXPECTED or member.size != EXPECTED[match[2]][side]:
                    continue
                stem = label+'-jit-'+match[1]+'-'+match[2]
                path = HERE / (stem+'.bin')
                path.write_bytes(archive.extractfile(member).read())
                command = ['objdump', '-D', '--no-show-raw-insn', '-b', 'binary', '-m', 'i386:x86-64', str(path)]
                result = subprocess.run(command, text=True, capture_output=True)
                (HERE / (stem+'.dis')).write_text(result.stdout)
                (HERE / (stem+'.stderr')).write_text(result.stderr)
                result.check_returncode()
                lines = [line.split('\t', 1)[-1] for line in result.stdout.splitlines()
                         if re.match(r'^\s*[0-9a-f]+:\t', line)]
                normalized = [re.sub(r'0xffff[0-9a-f]{12}', '<address-like>', x) for x in lines]
                normalized = [re.sub(r'^(j\w+|call)\s+0x[0-9a-f]+', r'\1 <target>', x) for x in normalized]
                rows.append(dict(program_id=int(match[1]), name=match[2], bytes=member.size,
                    archive_member=member.name, output=stem, command=command,
                    returncode=result.returncode, normalized_lines=normalized))
        decode.stdout.close()
        codes = [cat.wait(), decode.wait()]
        if any(codes):
            raise RuntimeError((label, codes))
    return rows


def main():
    os.sched_setaffinity(0, {16, 18})
    old = []
    for folder, label in [('native-ebpf-alignment-20261128/check-20261128T034810Z', 'old-tetragon'),
                          ('x86-otel-perf-20261127/profile-20261128T033629Z', 'old-otel')]:
        receipt = ROOT / 'kprog/results' / folder / 'collection-controller.json'
        parts = [ROOT / p['path'] for p in json.loads(receipt.read_text())['parts']]
        old += read(label, parts, lambda n: n.endswith('.jited.bin') and
                    (label == 'old-otel' or '/tetragon__observer/' in n), 0)
    folder = ROOT / 'kprog/results/native-local-data-20261128/retry-closed'
    runs = [Path(n).parts[2] for n in (folder/'archive-files.txt').read_text().splitlines()
            if n.endswith(('/details/apps/tetragon__observer.json',
                           '/details/apps/otelcol-ebpf-profiler__profiling.json'))]
    new = read('new-4ac', sorted(folder.glob('check.tar.zst.part-*')),
        lambda n: '/post_rejit-start/progs/' in n and any('/'+r+'/' in n for r in runs), 1)
    comparisons = []
    for name in EXPECTED:
        a, b = ([r for r in rows if r['name'] == name] for rows in (old, new))
        if not a or not b:
            comparisons.append(dict(name=name, old_count=len(a), new_count=len(b)))
            continue
        diff = '\n'.join(difflib.unified_diff(a[0]['normalized_lines'], b[0]['normalized_lines']))+'\n'
        (HERE / (name+'-actual-jit-shape.diff')).write_text(diff)
        comparisons.append(dict(name=name, old_count=len(a), new_count=len(b),
            old=a[0]['output'], new=b[0]['output'],
            normalized_instruction_text_equal=a[0]['normalized_lines']==b[0]['normalized_lines']))
    report = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        old=old, new=new, comparisons=comparisons, scope=[
            'Actual kernel JIT captures from functional checks on images6b88c0ba4c22 and4ac11a36f634; separate from rotate executions.',
            'Name and installed length identify candidate groups; runtime policy/map state remains separately scoped.',
            'Normalized text masks address-like high literals and branch/call targets, not a byte/control-flow equivalence proof. Raw binaries/disassemblies retained.'])
    (HERE / 'actual-jit-comparison.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(comparisons, indent=2))


if __name__ == '__main__':
    main()
