"""Offline artifact refresh of the existing ARM runtime's kernel modules.

Match the frozen Dockerfile's modules-install COPY and depmod operations without
executing its ARM RUN steps. Reuse the established Docker create/export/import
path; no new benchmark entry, runtime overlay, container start or kernel build.
"""
from datetime import datetime, timezone
import fcntl
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import traceback
from elftools.elf.elffile import ELFFile

ROOT = Path('/workspaces/repository')
HERE = ROOT/'kprog/results/arm64-offstack-20261130'
KBUILD = Path('/workspaces/.agent-state/kprog-ck/build-arm64')
SOURCE = KBUILD/'modules-install/lib/modules'
QROOT = ROOT/'.cache/qemu-arm64-root'
PREFIX = 'artifacts/lib/modules'
TAG = 'bpf-benchmark/runner-runtime:arm64'
EXPORT = ROOT/'.cache/container-images/arm64-runner-runtime.image.tar'
OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=False)
SCRATCH = Path('/var/tmp/kprog-tmp/perf')/OUT.name
SCRATCH.mkdir(parents=True, exist_ok=False)
record = dict(pid=os.getpid(), started=datetime.now(timezone.utc).isoformat(), status=None,
    phase='image-arm64-lock', scope='Offline modules COPY+host depmod only; no ARM execution, framework/kernel/P producer changes', scratch=str(SCRATCH))
containers = []
original_image = None
export_committed = False

def save():
    (OUT/'result.json').write_text(json.dumps(record, indent=2)+'\n')

def run(command):
    record.setdefault('commands', []).append(command)
    return subprocess.check_output(command, text=True, stderr=subprocess.STDOUT).strip()

def sha(path):
    with path.open('rb') as source:
        return hashlib.file_digest(source, 'sha256').hexdigest()

def btf_sha(path):
    with path.open('rb') as source:
        return hashlib.sha256(ELFFile(source).get_section_by_name('.BTF').data()).hexdigest()

def member_record(member, data):
    return [member.type.decode(), member.mode, member.uid, member.gid, member.linkname,
            member.size, hashlib.sha256(data).hexdigest() if data is not None else None]

def module_name(name):
    return name == PREFIX or name.startswith(PREFIX+'/')

def scan(container, target=None, replacements=None):
    process = subprocess.Popen(['docker','export',container], stdout=subprocess.PIPE)
    result = {}
    with tarfile.open(fileobj=process.stdout, mode='r|') as source:
        for member in source:
            name = member.name.removeprefix('./').rstrip('/')
            data = source.extractfile(member).read() if member.isfile() else None
            result[name] = member_record(member, data)
            if target is not None:
                if module_name(name):
                    if member.isfile():
                        if name.endswith('.ko'):
                            assert hashlib.sha256(data).hexdigest() == old_modules[name]['sha256'], name
                        else:
                            # Every old non-KO module metadata file is retained;
                            # all old KO bytes already exist in coordinator raw.
                            small = OUT/'previous-module-metadata'/Path(name).relative_to(PREFIX)
                            small.parent.mkdir(parents=True, exist_ok=True)
                            small.write_bytes(data)
                    continue
                target.addfile(member, io.BytesIO(data) if data is not None else None)
    process.stdout.close()
    assert process.wait() == 0, 'docker export failed'
    if target is not None:
        with tarfile.open(replacements) as staged:
            for member in staged:
                data = staged.extractfile(member).read() if member.isfile() else None
                target.addfile(member, io.BytesIO(data) if data is not None else None)
    return result

try:
    with open('/workspaces/.agent-state/kprog-lanes/locks/image-arm64','a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        assert EXPORT.is_file() and not EXPORT.is_symlink()
        image = json.loads(run(['docker','image','inspect',TAG]))[0]
        assert image['Id']=='sha256:1a2235fd25d67a2381f54879a968cf9bfe860c046792a8b9795444c15449eccc'
        original_image = image['Id']
        config = image['Config']
        assert set(config) <= {'Env','Cmd','Entrypoint','WorkingDir','User','Labels','Volumes','ExposedPorts'}
        assert not config.get('Volumes') and not config.get('ExposedPorts')
        record.update(source_commit=run(['git','rev-parse','HEAD']), previous_image=original_image,
            original_config=config, previous_export=dict(bytes=EXPORT.stat().st_size, sha256=sha(EXPORT)))
        assert record['previous_export']['sha256']=='ab05bbca6fb8b2079aac325f1175770eaf6b5e39c75bd70f6cd644a8b2bd1717'
        frozen = json.loads(Path('/workspaces/kprog-raw/perf/remove-verification-layer-20261130/frozen-before.json').read_text())
        assert all(sha(ROOT/name)==value for name,value in frozen.items())
        with gzip.open(HERE/'kernel-meta-audit.json.gz','rt') as source:
            audit = json.load(source)
        old_modules = {m['path'].split('/root/',1)[1]:m for m in audit['modules']
                       if '/root/'+PREFIX+'/' in m['path']}
        assert len(old_modules)==787
        staged = SCRATCH/PREFIX
        staged.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(SOURCE, staged, symlinks=True)
        staged_modules = {}
        for name, m in old_modules.items():
            path = SCRATCH/name
            assert path.is_file() and btf_sha(path)==m['current_build']['btf_sha256'], name
            staged_modules[name] = dict(sha256=sha(path), btf_sha256=btf_sha(path))
        assert len(list(staged.rglob('*.ko')))==787
        record.update(phase='host-depmod', kernel_image_sha256=sha(KBUILD/'arch/arm64/boot/Image'),
            module_source=str(SOURCE), staged_modules=staged_modules)
        assert record['kernel_image_sha256']=='0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265'
        save()
        release = (KBUILD/'include/config/kernel.release').read_text().strip()
        record['host_depmod_version'] = run(['depmod','--version'])
        record['host_depmod_output'] = run(['depmod','-b',str(SCRATCH/'artifacts'),release])
        staged_tar = SCRATCH/'modules.tar'
        with tarfile.open(staged_tar,'w') as target:
            target.add(staged,arcname=PREFIX,recursive=True)
        expected_modules = {}
        with tarfile.open(staged_tar) as source:
            for member in source:
                data = source.extractfile(member).read() if member.isfile() else None
                expected_modules[member.name.rstrip('/')] = member_record(member,data)
        original = run(['docker','create','--platform','linux/arm64',original_image])
        containers.append(original)
        changes = []
        for value in config.get('Env',[]): changes += ['--change','ENV '+value]
        for key in ('Cmd','Entrypoint'):
            if config.get(key) is not None:changes += ['--change',key.upper()+' '+json.dumps(config[key])]
        for key, directive in [('WorkingDir','WORKDIR'),('User','USER')]:
            if config.get(key):changes += ['--change',directive+' '+config[key]]
        for key,value in config.get('Labels',{}).items():changes += ['--change','LABEL '+key+'='+json.dumps(value)]
        record['phase']='offline-image-import';save()
        with (OUT/'import.log').open('w') as log:
            importer = subprocess.Popen(['docker','import','--platform','linux/arm64',*changes,'-',TAG],
                stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT)
            with tarfile.open(fileobj=importer.stdin,mode='w|') as target:
                before = scan(original,target,staged_tar)
            importer.stdin.close();assert importer.wait()==0
        expected = {name:value for name,value in before.items() if not module_name(name)}
        expected.update(expected_modules)
        current = json.loads(run(['docker','image','inspect',TAG]))[0]
        assert current['Architecture']=='arm64' and current['Os']=='linux'
        assert all(current['Config'].get(key)==value for key,value in config.items())
        rebuilt = run(['docker','create','--platform','linux/arm64',current['Id']])
        containers.append(rebuilt)
        actual = scan(rebuilt)
        assert actual == expected, 'Module replacement or unrelated image records differ'
        with gzip.open(OUT/'before-image-files.json.gz','wt') as target:json.dump(before,target,sort_keys=True)
        with gzip.open(OUT/'after-image-files.json.gz','wt') as target:json.dump(actual,target,sort_keys=True)
        # The live extracted root's only mutation is this existing artifact
        # subtree. Stage alongside it for an atomic rename, preserving raw apps.
        parent = QROOT/'artifacts/lib'
        old_root = parent/'modules'
        new_root = parent/('modules.refreshing-'+str(os.getpid()))
        backup = parent/('modules.previous-'+str(os.getpid()))
        assert old_root.is_dir() and not old_root.is_symlink()
        assert old_root.resolve().is_relative_to(QROOT.resolve())
        assert not new_root.exists() and not backup.exists()
        root_raw = {str(p):sha(p) for base in [QROOT/'perf-verify',QROOT/'workspaces/repository/corpus/results']
                    if base.exists() for p in base.rglob('*') if p.is_file() and not p.is_symlink()}
        shutil.copytree(staged,new_root,symlinks=True)
        for name,value in expected_modules.items():
            path = new_root/Path(name).relative_to(PREFIX)
            if value[0]=='0':assert sha(path)==value[6],name
            elif value[0]=='2':assert os.readlink(path)==value[4],name
        record.update(phase='root-module-replacement', image=current['Id'],
            unchanged_image_records=len(before)-sum(module_name(n) for n in before),
            replaced_module_records=len(expected_modules), root_backup=str(backup))
        save()
        os.rename(old_root,backup)
        try:os.rename(new_root,old_root)
        except BaseException:
            os.rename(backup,old_root)
            raise
        assert all(sha(Path(name))==value for name,value in root_raw.items())
        assert all(sha(ROOT/name)==value for name,value in frozen.items())
        temporary = EXPORT.with_name(EXPORT.name+'.tmp')
        assert not temporary.exists()
        run(['docker','save','-o',str(temporary),TAG])
        assert temporary.is_file() and not temporary.is_symlink()
        export_sha = sha(temporary)
        os.replace(temporary,EXPORT);export_committed=True
        # Previous module KOs are preserved by verified coordinator raw; metadata
        # is archived above. Retire the rebuildable duplicate only after success.
        assert backup.resolve().is_relative_to(QROOT.resolve())
        shutil.rmtree(backup)
        record.update(status=0,phase='matching-modules-packaged',config_equal=True,
            preserved_root_raw_files=len(root_raw),frozen_files_equal=len(frozen),
            export=dict(path=str(EXPORT),bytes=EXPORT.stat().st_size,sha256=export_sha),
            root_modules_match_staged=True, no_arm_execution=True)
except Exception:
    record.update(status=1,error=traceback.format_exc())
    if original_image and not export_committed:
        try:run(['docker','tag',original_image,TAG])
        except Exception:record['tag_restore_error']=traceback.format_exc()
finally:
    for container in containers:
        try:run(['docker','rm',container])
        except Exception:record.setdefault('container_cleanup_errors',[]).append(traceback.format_exc())
    if record.get('container_cleanup_errors'):
        record.update(status=1,phase='container-cleanup-failed')
    record['finished']=datetime.now(timezone.utc).isoformat();save()
    (OUT/'exit-code').write_text(str(record['status'])+'\n')
print(json.dumps({key:value for key,value in record.items() if key!='staged_modules'},indent=2))
raise SystemExit(record['status'])
