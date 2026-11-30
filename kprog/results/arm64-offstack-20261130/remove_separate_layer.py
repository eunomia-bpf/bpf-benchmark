"""Remove the withdrawn verification entry from the sole ARM root/image.

Offline package maintenance only: Docker containers are created/exported, never
started. Preserve ordinary image configuration and every other exported file.
"""
import contextlib
import fcntl
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
from datetime import datetime, timezone
import subprocess
import sys
import tarfile
import traceback

ROOT = Path('/workspaces/repository')
HERE = ROOT/'kprog/results/arm64-offstack-20261130'
QROOT = ROOT/'.cache/qemu-arm64-root'
OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=False)
record = dict(pid=os.getpid(), status=None, phase='image-arm64-lock',
    scope='Remove05:37Z withdrawn entry only; no ARM execution or framework change')
excluded = {'qemu-verify-init', 'workspaces/repository/kprog/results/arm64-offstack-20261130/Spark.mk'}
excluded.update('workspaces/repository/'+p for p in json.loads((HERE/'separate-layer-removal.json').read_text())['removed_source_paths'])

def run(command):
    record.setdefault('commands', []).append(command)
    return subprocess.check_output(command, text=True).strip()

def scan(container, destination=None):
    process = subprocess.Popen(['docker','export',container], stdout=subprocess.PIPE)
    result = {}
    with tarfile.open(fileobj=process.stdout, mode='r|') as source:
        with (tarfile.open(fileobj=destination, mode='w|') if destination else contextlib.nullcontext()) as target:
            for member in source:
                name = member.name.removeprefix('./').rstrip('/')
                if destination and name in excluded:
                    record.setdefault('removed_image_paths', []).append(name)
                    continue
                data = source.extractfile(member).read() if member.isfile() else None
                result[name] = [member.type.decode(), member.mode, member.uid, member.gid,
                    member.linkname, member.size, hashlib.sha256(data).hexdigest() if data is not None else None]
                if target is not None:
                    target.addfile(member, io.BytesIO(data) if data is not None else None)
    process.stdout.close()
    if process.wait():
        raise RuntimeError('docker export failed: '+container)
    return result

def raw_files():
    result = {}
    for base in (QROOT/'perf-verify', QROOT/'workspaces/repository/corpus/results'):
        if base.exists():
            for path in base.rglob('*'):
                if path.is_file() and not path.is_symlink():
                    result[str(path.relative_to(QROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result

try:
    with open('/workspaces/.agent-state/kprog-lanes/locks/image-arm64','a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        record['source_commit'] = run(['git','rev-parse','HEAD'])
        image = json.loads(run(['docker','image','inspect','bpf-benchmark/runner-runtime:arm64']))[0]
        config = image['Config']
        assert set(config) <= {'Env','Cmd','Entrypoint','WorkingDir','User','Labels','Volumes','ExposedPorts'}, config.keys()
        assert not config.get('Volumes') and not config.get('ExposedPorts')
        record.update(phase='root-cleanup', previous_image=image['Id'], original_config=config)
        before_raw = raw_files()
        for relative in sorted(excluded):
            path = QROOT/relative
            assert path.parent.resolve().is_relative_to(QROOT.resolve()), str(path)
            if path.exists() or path.is_symlink():
                path.unlink()
                record.setdefault('removed_root_paths', []).append(relative)
        assert raw_files() == before_raw
        record['root_raw_files_byte_equal'] = len(before_raw)
        changes = []
        for value in config.get('Env', []):
            changes.extend(['--change','ENV '+value])
        for name in ('Cmd','Entrypoint'):
            if config.get(name) is not None:
                changes.extend(['--change',name.upper()+' '+json.dumps(config[name])])
        for name in ('WorkingDir','User'):
            if config.get(name):
                changes.extend(['--change',('WORKDIR' if name == 'WorkingDir' else 'USER')+' '+config[name]])
        for name, value in config.get('Labels', {}).items():
            changes.extend(['--change','LABEL '+name+'='+json.dumps(value)])
        original = run(['docker','create',image['Id']])
        record.update(phase='image-filter', original_container=original)
        with (OUT/'import.log').open('w') as log:
            importer = subprocess.Popen(['docker','import','--platform','linux/arm64',*changes,
                '-','bpf-benchmark/runner-runtime:arm64'], stdin=subprocess.PIPE, stdout=log, stderr=subprocess.STDOUT)
            preserved = scan(original, importer.stdin)
            importer.stdin.close()
            if importer.wait():
                raise RuntimeError('docker import failed')
        current = json.loads(run(['docker','image','inspect','bpf-benchmark/runner-runtime:arm64']))[0]
        assert current['Architecture'] == 'arm64' and current['Os'] == 'linux'
        assert all(current['Config'].get(k) == v for k,v in config.items())
        rebuilt = run(['docker','create',current['Id']])
        record.update(phase='image-compare', image=current['Id'], rebuilt_container=rebuilt)
        actual = scan(rebuilt)
        assert actual == preserved, 'Preserved image files/links/modes/owners differ'
        assert not excluded.intersection(actual), 'Withdrawn image entry remains'
        with gzip.open(OUT/'preserved-image-files.json.gz','wt') as evidence:
            json.dump(preserved, evidence, sort_keys=True)
        record['image_files_preserved'] = len(preserved)
        run(['docker','rm',original,rebuilt])
        export = ROOT/'.cache/container-images/arm64-runner-runtime.image.tar'
        run(['docker','save','-o',str(export.resolve()),'bpf-benchmark/runner-runtime:arm64'])
        digest = hashlib.file_digest(export.open('rb'), 'sha256').hexdigest()
        record['export'] = dict(path=str(export), bytes=export.stat().st_size, sha256=digest)
        old = subprocess.run(['docker','image','inspect',image['Id']],capture_output=True,text=True)
        if old.returncode == 0:
            run(['docker','image','rm','--no-prune',image['Id']])
        else:
            assert old.returncode == 1 and old.stdout.strip() == '[]' and old.stderr.strip() == 'Error response from daemon: No such image: '+image['Id']
        frozen = json.loads(Path('/workspaces/kprog-raw/perf/remove-verification-layer-20261130/frozen-before.json').read_text())
        assert all(hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest for name,digest in frozen.items())
        record['frozen_source_files_byte_equal'] = len(frozen)
        record.update(phase='withdrawn-layer-removed', status=0)
except Exception:
    record.update(status=1, error=traceback.format_exc())
finally:
    record['finished'] = datetime.now(timezone.utc).isoformat()
    (OUT/'result.json').write_text(json.dumps(record,indent=2)+'\n')
    (OUT/'exit-code').write_text(str(record['status'])+'\n')
print(json.dumps(record,indent=2))
raise SystemExit(record['status'])
