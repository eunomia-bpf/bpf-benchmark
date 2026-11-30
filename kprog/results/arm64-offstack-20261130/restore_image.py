"""Recover the lost ARM image from its retained filesystem, without execution.

Compare against the archived 05:48 image manifest and preserve that image's
configuration. This is artifact recovery, not an application entry or overlay.
"""
import fcntl
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import traceback
from datetime import datetime, timezone

ROOT = Path('/workspaces/repository')
BASE = Path('/workspaces/kprog-raw/perf/remove-verification-layer-20261130/artifacts-20261130T054648Z')
QROOT = ROOT/'.cache/qemu-arm64-root'
TAG = 'bpf-benchmark/runner-runtime:arm64'
OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=False)
record = dict(pid=os.getpid(), started=datetime.now(timezone.utc).isoformat(), status=None,
              phase='offline-recovery', scope='No ARM execution; no x86 image/global image lock/framework change')
container = None

def save():
    (OUT/'result.json').write_text(json.dumps(record, indent=2)+'\n')

def run(command):
    record.setdefault('commands', []).append(command)
    return subprocess.check_output(command, text=True).strip()

def digest(path):
    with path.open('rb') as source:
        return hashlib.file_digest(source, 'sha256').hexdigest()

try:
    # The ARM artifact has its own lock; the x86 frozen check keeps image SH.
    with open('/workspaces/.agent-state/kprog-lanes/locks/image-arm64', 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        with gzip.open(BASE/'preserved-image-files.json.gz', 'rt') as source:
            expected = json.load(source)
        original = json.loads((BASE/'result.json').read_text())
        record.update(original_image=original['image'], original_config=original['original_config'],
                      original_manifest_sha256=digest(BASE/'preserved-image-files.json.gz'))
        absent = subprocess.run(['docker','image','inspect',TAG], capture_output=True, text=True)
        assert absent.returncode == 1 and 'No such image:' in absent.stderr
        export = ROOT/'.cache/container-images/arm64-runner-runtime.image.tar'
        assert export.is_symlink() and not export.exists()
        record['lost_export'] = dict(target=os.readlink(export), original=original['export'])
        replacements = {'etc/hosts': b''}
        for suffix in ('', '_skb', '_xdp'):
            name = 'features'+suffix+'.h'
            replacements['var/lib/cilium/bpf/include/bpf/'+name] = (ROOT/'vendor/repos/cilium/bpf/include/bpf'/name).read_bytes()
        for name, value in replacements.items():
            assert hashlib.sha256(value).hexdigest() == expected[name][6], name
        record['exact_recovered_overrides'] = {name:hashlib.sha256(data).hexdigest() for name,data in replacements.items()}
        # Validate every retained file before importing anything. The four
        # replacements recover recorded bytes, without editing the live root.
        for name, entry in expected.items():
            path = QROOT/name
            if entry[0] == '0':
                actual = hashlib.sha256(replacements[name]).hexdigest() if name in replacements else digest(path)
                assert actual == entry[6], name
            elif entry[0] == '2': assert os.readlink(path) == entry[4], name
            elif entry[0] == '5': assert path.is_dir(), name
            elif entry[0] == '1': assert digest(path) == digest(QROOT/entry[4]), name
            else: raise ValueError('Unsupported archived member: '+name)
        changes = []
        config = original['original_config']
        for value in config.get('Env', []): changes += ['--change','ENV '+value]
        for name in ('Cmd','Entrypoint'):
            if config.get(name) is not None: changes += ['--change',name.upper()+' '+json.dumps(config[name])]
        for name, key in (('WorkingDir','WORKDIR'),('User','USER')):
            if config.get(name): changes += ['--change',key+' '+config[name]]
        for name, value in config.get('Labels', {}).items(): changes += ['--change','LABEL '+name+'='+json.dumps(value)]
        record['phase'] = 'import-validated-files';save()
        with (OUT/'import.log').open('w') as log:
            importer = subprocess.Popen(['docker','import','--platform','linux/arm64',*changes,'-',TAG],
                stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT)
            with tarfile.open(fileobj=importer.stdin,mode='w|') as target:
                # Archived hardlink targets must exist before hardlink members.
                for name, entry in sorted(expected.items(), key=lambda item:(item[1][0]=='1',item[0])):
                    member = tarfile.TarInfo(name)
                    member.type=entry[0].encode();member.mode=entry[1];member.uid=entry[2];member.gid=entry[3]
                    member.linkname=entry[4];member.size=entry[5];member.mtime=int((QROOT/name).lstat().st_mtime)
                    if member.isfile():
                        if name in replacements: target.addfile(member,io.BytesIO(replacements[name]))
                        else:
                            with (QROOT/name).open('rb') as source: target.addfile(member,source)
                    else: target.addfile(member)
            importer.stdin.close()
            assert importer.wait() == 0, 'docker import failed'
        current = json.loads(run(['docker','image','inspect',TAG]))[0]
        assert current['Architecture']=='arm64' and current['Os']=='linux'
        assert all(current['Config'].get(k)==v for k,v in config.items())
        container = run(['docker','create','--platform','linux/arm64',TAG])
        process = subprocess.Popen(['docker','export',container],stdout=subprocess.PIPE)
        actual = {}
        with tarfile.open(fileobj=process.stdout,mode='r|') as source:
            for member in source:
                data = source.extractfile(member).read() if member.isfile() else None
                actual[member.name.removeprefix('./').rstrip('/')] = [member.type.decode(),member.mode,member.uid,
                    member.gid,member.linkname,member.size,hashlib.sha256(data).hexdigest() if data is not None else None]
        process.stdout.close();assert process.wait()==0
        assert actual == expected, 'Restored image file/link/mode/owner/size/hash records differ'
        run(['docker','rm',container]);container=None
        temporary = export.with_name(export.name+'.recovering')
        assert not temporary.exists() and not temporary.is_symlink()
        run(['docker','save','-o',str(temporary),TAG]);os.replace(temporary,export)
        assert export.is_file() and not export.is_symlink()
        record.update(status=0,phase='regular-export-and-arm-tag-restored',image=current['Id'],
            architecture=current['Architecture'],matched_image_records=len(actual),config_equal=True,
            export=dict(path=str(export),bytes=export.stat().st_size,sha256=digest(export)),
            provenance='Filesystem records match old image; import creation/layer metadata and image ID are new. Original tar was lost; no byte-identity claim for that tar.')
except Exception:
    record.update(status=1,error=traceback.format_exc())
finally:
    if container:
        try: run(['docker','rm',container])
        except Exception: record['container_cleanup_error']=traceback.format_exc()
    record['finished']=datetime.now(timezone.utc).isoformat();save()
    (OUT/'exit-code').write_text(str(record['status'])+'\n')
print(json.dumps(record,indent=2))
raise SystemExit(record['status'])
