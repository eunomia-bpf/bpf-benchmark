"""Archive closed raw captures and PMU data, then verify bytes without extraction."""
from pathlib import Path
import datetime
import hashlib
import json
import os
import subprocess
import tarfile

HERE = Path(__file__).resolve().parent
WORKSPACES = Path('/workspaces')
OUT = HERE / 'evidence'


def digest(stream):
    result = hashlib.sha256()
    while chunk := stream.read(1024 * 1024):
        result.update(chunk)
    return result.hexdigest()


def main():
    os.sched_setaffinity(0, {16, 18})
    first = json.loads((HERE / 'tetragon-once/controller.json').read_text())
    fixed = json.loads((HERE / 'tetragon-work-fixed/controller.json').read_text())
    if first['status'] != 'complete' or fixed['status'] != 'complete':
        raise ValueError('A recorder is still running')
    roots = [HERE / 'tetragon-once', HERE / 'tetragon-work-fixed',
             Path(first['raw']), Path(fixed['raw']), Path(first['run']), Path(fixed['run'])]
    records = {}
    for root in roots:
        if not root.is_dir():
            raise ValueError(('Raw root is absent', root))
        for path in sorted(root.rglob('*')):
            name = str(path.relative_to(WORKSPACES))
            if path.is_symlink():
                records[name] = dict(kind='symlink', target=os.readlink(path))
            elif path.is_file():
                with path.open('rb') as stream:
                    records[name] = dict(kind='file', bytes=path.stat().st_size, sha256=digest(stream))
            elif not path.is_dir():
                raise ValueError(('Unsupported raw record type', path))
    OUT.mkdir(exist_ok=False)
    (OUT / 'manifest.json').write_text(json.dumps(records, indent=2) + '\n')
    with (OUT / 'archive.log').open('wb') as log:
        compressor = subprocess.Popen(['zstd', '-T1', '-3', '-c'], stdin=subprocess.PIPE,
                                      stdout=subprocess.PIPE, stderr=log)
        splitter = subprocess.Popen(['split', '-b', '48000000', '-', str(OUT / 'evidence.tar.zst.part-')],
                                    stdin=compressor.stdout, stderr=log)
        compressor.stdout.close()
        with tarfile.open(fileobj=compressor.stdin, mode='w|') as archive:
            for name in sorted(records):
                archive.add(WORKSPACES / name, arcname=name, recursive=False)
        compressor.stdin.close()
        codes = [compressor.wait(), splitter.wait()]
    if codes != [0, 0]:
        raise RuntimeError(('Archive pipeline failed', codes))
    parts = sorted(OUT.glob('evidence.tar.zst.part-*'))
    with (OUT / 'verify.log').open('wb') as log:
        concatenator = subprocess.Popen(['cat', *map(str, parts)], stdout=subprocess.PIPE, stderr=log)
        decompressor = subprocess.Popen(['zstd', '-dc'], stdin=concatenator.stdout,
                                        stdout=subprocess.PIPE, stderr=log)
        concatenator.stdout.close()
        actual = {}
        with tarfile.open(fileobj=decompressor.stdout, mode='r|') as archive:
            for member in archive:
                if member.name in actual:
                    raise ValueError(('Duplicate archived record', member.name))
                if member.issym():
                    actual[member.name] = dict(kind='symlink', target=member.linkname)
                elif member.isfile():
                    actual[member.name] = dict(kind='file', bytes=member.size,
                                               sha256=digest(archive.extractfile(member)))
                else:
                    raise ValueError(('Unexpected archive entry', member.name))
        decompressor.stdout.close()
        verify_codes = [concatenator.wait(), decompressor.wait()]
    if verify_codes != [0, 0] or actual != records:
        raise ValueError(('Archive verification failed', verify_codes))
    report = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        roots=list(map(str, roots)), records=len(records),
        raw_bytes=sum(row['bytes'] for row in records.values() if row['kind'] == 'file'),
        archive_returncodes=codes, verify_returncodes=verify_codes,
        all_archived_records_equal=True, originals_kept=True, parts=[])
    for path in parts:
        with path.open('rb') as stream:
            report['parts'].append(dict(path=str(path), bytes=path.stat().st_size, sha256=digest(stream)))
    (OUT / 'verification.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report), flush=True)


if __name__ == '__main__':
    main()
