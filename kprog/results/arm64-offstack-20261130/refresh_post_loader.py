"""Refresh the existing ARM native and post-loader runtime artifacts.

Build the ARM linker using the existing cross-Cargo recipe, build the
existing loader component (its own image-arm64 lock), then reacquire
that same lock for offline create/export/import packaging. Never start ARM.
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
QROOT = ROOT/'.cache/qemu-arm64-root'
STAGE = ROOT/'vendor/build/native-bpf/arm64/stage'
BUNDLE = STAGE/'kprog-service'
LIBRARY = ROOT/'runner/build-arm64-llvmbpf/native_loader/libnative_loader.so'
LINKER = ROOT/'kprog/x86/native_lab/native_link/target/aarch64-unknown-linux-gnu/release/native-link'
LINKER_PATHS = ['usr/local/bin/native-link',
    'workspaces/repository/kprog/x86/native_lab/native_link/target/aarch64-unknown-linux-gnu/release/native-link']
LIBRARIES = ['usr/local/lib/bpfrejit/libnative_loader.so',
             'workspaces/repository/runner/build-arm64-llvmbpf/native_loader/libnative_loader.so']
RUNTIME_FILES = {**{n:LIBRARY for n in LIBRARIES}, **{n:LINKER for n in LINKER_PATHS}}
BUNDLE_PATH = 'artifacts/user/native-bpf/arm64/kprog-service'
NATIVE_PATH = 'artifacts/user/native-bpf/arm64'
TAG = 'bpf-benchmark/runner-runtime:arm64'
EXPORT = ROOT/'.cache/container-images/arm64-runner-runtime.image.tar'
OUT = Path(sys.argv[1])
OUT.mkdir(parents=True,exist_ok=False)
SCRATCH = Path('/var/tmp/kprog-tmp/perf')/OUT.name
SCRATCH.mkdir(parents=True,exist_ok=False)
record = dict(pid=os.getpid(),started=datetime.now(timezone.utc).isoformat(),status=None,
    phase='build-arm64',scope='Existing ARM component recipe and offline native/loader/service packaging. Selected native producer stage is installed; kernel/modules/config/raw preserved.',scratch=str(SCRATCH))
containers = []
original_image = None
export_committed = False

def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()

def save():
    (OUT/'result.json').write_text(json.dumps(record,indent=2)+'\n')

def run(command):
    record.setdefault('commands',[]).append(command)
    return subprocess.check_output(command,text=True,stderr=subprocess.STDOUT).strip()

def producer_hashes():
    return {str(p.relative_to(STAGE)):sha(p) for p in STAGE.rglob('*')
            if p.is_file() and 'kprog-service' not in p.relative_to(STAGE).parts}

def scoped(name):
    return name in RUNTIME_FILES or name==NATIVE_PATH or name.startswith(NATIVE_PATH+'/')

def entry(member,data):
    return [member.type.decode(),member.mode,member.uid,member.gid,member.linkname,
            member.size,hashlib.sha256(data).hexdigest() if data is not None else None]

def scan(container,target=None,patch=None,old_files=None):
    process = subprocess.Popen(['docker','export',container],stdout=subprocess.PIPE)
    records = {}
    with tarfile.open(fileobj=process.stdout,mode='r|') as source:
        for member in source:
            name=member.name.removeprefix('./').rstrip('/')
            data=source.extractfile(member).read() if member.isfile() else None
            records[name]=entry(member,data)
            if target is not None:
                if scoped(name):
                    if old_files is not None:old_files.addfile(member,io.BytesIO(data) if data is not None else None)
                    continue
                target.addfile(member,io.BytesIO(data) if data is not None else None)
    process.stdout.close();assert process.wait()==0
    if target is not None:
        with tarfile.open(patch) as source:
            for member in source:
                data=source.extractfile(member).read() if member.isfile() else None
                target.addfile(member,io.BytesIO(data) if data is not None else None)
    return records

try:
    assert os.geteuid()==0
    inputs=json.loads((ROOT/'kprog/results/post-verdict-20261130/source-preflight.json').read_text())['working_sources_sha256']
    source_hashes={name:sha(ROOT/name) for name in inputs}
    head=run(['git','rev-parse',sys.argv[2] if len(sys.argv)>2 else 'HEAD'])
    for name,digest in source_hashes.items():
        assert hashlib.sha256(subprocess.check_output(['git','show',head+':'+name])).hexdigest()==digest,name
    crate = 'kprog/x86/native_lab/native_link/'
    source_names = run(['git','ls-files','--',crate+'Cargo.toml',crate+'Cargo.lock',crate+'src']).splitlines()
    linker_sources = {name:sha(ROOT/name) for name in source_names}
    assert linker_sources
    for name,digest in linker_sources.items():
        assert hashlib.sha256(subprocess.check_output(['git','show',head+':'+name])).hexdigest()==digest,name
    record['native_link_sources'] = linker_sources
    with open('/workspaces/.agent-state/kprog-lanes/locks/image-arm64','a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        record['native_link_before'] = dict(bytes=LINKER.stat().st_size,sha256=sha(LINKER))
        with tarfile.open(OUT/'previous-host-native-link.tar.gz','w:gz') as previous:
            previous.add(LINKER,arcname='native-link',recursive=False)
        env = os.environ.copy()
        env['CARGO_TARGET_AARCH64_UNKNOWN_LINUX_GNU_LINKER'] = 'aarch64-linux-gnu-gcc'
        sysroot = ROOT/'.cache/aarch64-sysroot'
        env['CARGO_TARGET_AARCH64_UNKNOWN_LINUX_GNU_RUSTFLAGS'] = (
            f'-C link-arg=--sysroot={sysroot} -C link-arg=-L{sysroot}/usr/lib/aarch64-linux-gnu '
            f'-C link-arg=-Wl,-rpath-link={sysroot}/usr/lib/aarch64-linux-gnu')
        cargo = ['cargo','build','--release','--target','aarch64-unknown-linux-gnu',
                 '--manifest-path',str(ROOT/crate/'Cargo.toml')]
        record.update(phase='arm64-native-link-build',cargo_command=cargo,
                      cargo_cross_environment={k:v for k,v in env.items() if k.startswith('CARGO_TARGET_AARCH64_')})
        save()
        with (OUT/'native-link-build.log').open('w') as log:
            rc = subprocess.run(cargo,cwd=ROOT,env=env,stdin=subprocess.DEVNULL,
                stdout=log,stderr=subprocess.STDOUT).returncode
        record['native_link_build_status'] = rc
        assert rc==0,'ARM native-link cross build failed'
        assert {n:sha(ROOT/n) for n in linker_sources}==linker_sources
        with LINKER.open('rb') as stream:assert ELFFile(stream)['e_machine']=='EM_AARCH64'
        # Execute the tool's CLI only, never an emitted P or a guest.
        with (OUT/'native-link-help.log').open('w') as log:
            rc = subprocess.run(['qemu-aarch64-static','-L','/usr/aarch64-linux-gnu',
                str(LINKER),'--help'],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT).returncode
        record['native_link_help_status'] = rc
        assert rc==0,'ARM native-link CLI failed'
        record['native_link'] = dict(path=str(LINKER),bytes=LINKER.stat().st_size,
                                    sha256=sha(LINKER),machine='EM_AARCH64')
    p_hashes=producer_hashes();assert len(p_hashes)==119
    record.update(source_commit=head,working_source_hashes=source_hashes,native_p_hashes=p_hashes)
    save()
    build=['make','-f','kprog/results/post-verdict-20261130/Makefile','build-arm64']
    record['commands'].append(build)
    with (OUT/'build.log').open('w') as log:
        build_status=subprocess.run(build,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT).returncode
    record['build_status']=build_status;assert build_status==0,'Existing ARM component recipe failed'
    # The recipe releases its own image-arm64 lock at completion. Reacquire for
    # packaging and check exact source/product bytes before touching artifacts.
    with open('/workspaces/.agent-state/kprog-lanes/locks/image-arm64','a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        assert {name:sha(ROOT/name) for name in inputs}==source_hashes
        assert producer_hashes()==p_hashes
        assert sha(LINKER)==record['native_link']['sha256']
        assert {n:sha(ROOT/n) for n in linker_sources}==linker_sources
        with LIBRARY.open('rb') as stream:assert ELFFile(stream)['e_machine']=='EM_AARCH64'
        markers=['kprog-verdict ','kprog-verdict log open failed','b_stock_passed','evidence read failed','open post native proof',
                 '/opt/bpf-benchmark/native-bpf/arm64/kprog-service']
        library_bytes=LIBRARY.read_bytes()
        present={value:value.encode() in library_bytes for value in markers};assert all(present.values()),present
        names=json.loads((BUNDLE/'files.json').read_text());assert len(names)==len(set(names))
        # A delivery names its accepted source cut; do not publish unrelated
        # in-progress generator/header edits copied by the local build target.
        bundle_head = run(['git','rev-parse',sys.argv[3] if len(sys.argv)>3 else head])
        tracked = subprocess.check_output(['git','ls-tree','-r','-z',bundle_head,'--',*names],cwd=ROOT)
        pinned = {}; working_differences = {}
        for row in tracked.split(b'\0'):
            if not row: continue
            info, raw_name = row.split(b'\t',1)
            if info.split()[1] != b'blob': continue
            name = raw_name.decode()
            data = subprocess.check_output(['git','show',bundle_head+':'+name],cwd=ROOT)
            digest = hashlib.sha256(data).hexdigest()
            if sha(ROOT/name) != digest: working_differences[name] = sha(ROOT/name)
            (BUNDLE/name).write_bytes(data)
            assert sha(BUNDLE/name) == digest
            pinned[name] = digest
        record.update(bundle_source_commit=bundle_head,committed_bundle_hashes=pinned,
            retained_workspace_wip_hashes=working_differences)
        assert 'kprog/trusted_service.py' in names and 'kprog/libnativeloader/src/native_loader.cpp' in names
        assert sha(BUNDLE/'kprog/libnativeloader/src/native_loader.cpp')==source_hashes['kprog/libnativeloader/src/native_loader.cpp']
        package=SCRATCH/'patch';package.mkdir()
        for name,source in RUNTIME_FILES.items():
            dest=package/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,dest)
        # Coordinator21:17: install the all-six-app native producer stage
        # together with the source-pinned loader/service resources.
        for name,digest in p_hashes.items():
            source=STAGE/name;dest=package/NATIVE_PATH/name
            dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,dest)
            assert sha(dest)==digest
        bundle_dest=package/BUNDLE_PATH
        for name in names+['files.json']:
            source=BUNDLE/name;dest=bundle_dest/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,dest)
            assert sha(source)==sha(dest)
        # Include the selected native payload and its existing component directories.
        patch=SCRATCH/'loader-service.tar'
        with tarfile.open(patch,'w') as target:
            for name in RUNTIME_FILES:target.add(package/name,arcname=name,recursive=False)
            target.add(package/NATIVE_PATH,arcname=NATIVE_PATH,recursive=True)
        replacements={}
        with tarfile.open(patch) as source:
            for member in source:
                data=source.extractfile(member).read() if member.isfile() else None
                replacements[member.name.rstrip('/')]=entry(member,data)
        record.update(phase='image-arm64-package',library=dict(path=str(LIBRARY),bytes=len(library_bytes),sha256=sha(LIBRARY),machine='EM_AARCH64',markers=present),
            service_files={name:sha(BUNDLE/name) for name in names+['files.json']},service_file_count=len(names),native_p_stage_files_preserved_during_packaging=len(p_hashes))
        frozen=json.loads(Path('/workspaces/kprog-raw/perf/remove-verification-layer-20261130/frozen-before.json').read_text())
        assert all(sha(ROOT/name)==digest for name,digest in frozen.items())
        image=json.loads(run(['docker','image','inspect',TAG]))[0]
        accepted=json.loads((HERE/'post-loader-refresh-payloads.json').read_text())
        original_image=image['Id'];assert original_image==accepted['runtime_image']['id']
        config=image['Config'];assert set(config)<={'Env','Cmd','Entrypoint','WorkingDir','User','Labels','Volumes','ExposedPorts'}
        assert not config.get('Volumes') and not config.get('ExposedPorts')
        assert EXPORT.is_file() and not EXPORT.is_symlink()
        record.update(previous_image=original_image,original_config=config,previous_export=dict(bytes=EXPORT.stat().st_size,sha256=sha(EXPORT)))
        assert record['previous_export']['sha256']==accepted['runtime_export']['sha256']
        original=run(['docker','create','--platform','linux/arm64',original_image]);containers.append(original)
        changes=[]
        for value in config.get('Env',[]):changes+=['--change','ENV '+value]
        for key in ['Cmd','Entrypoint']:
            if config.get(key) is not None:changes+=['--change',key.upper()+' '+json.dumps(config[key])]
        for key,directive in [('WorkingDir','WORKDIR'),('User','USER')]:
            if config.get(key):changes+=['--change',directive+' '+config[key]]
        for key,value in config.get('Labels',{}).items():changes+=['--change','LABEL '+key+'='+json.dumps(value)]
        save()
        with (OUT/'import.log').open('w') as log:
            importer=subprocess.Popen(['docker','import','--platform','linux/arm64',*changes,'-',TAG],stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT)
            with tarfile.open(fileobj=importer.stdin,mode='w|') as target,tarfile.open(OUT/'previous-loader-files.tar.gz','w:gz') as previous:
                before=scan(original,target,patch,previous)
            importer.stdin.close();assert importer.wait()==0
        previous_p={n[len(NATIVE_PATH)+1:]:v[6] for n,v in before.items()
                    if n.startswith(NATIVE_PATH+'/') and not n.startswith(BUNDLE_PATH+'/') and v[0]=='0'}
        assert set(previous_p)==set(p_hashes),'Native producer file inventory differs from accepted image'
        record.update(previous_native_p_hashes=previous_p,
            native_p_files_replaced=sum(previous_p[n]!=h for n,h in p_hashes.items()))
        expected={name:value for name,value in before.items() if not scoped(name)};expected.update(replacements)
        current=json.loads(run(['docker','image','inspect',TAG]))[0]
        assert current['Architecture']=='arm64' and all(current['Config'].get(k)==v for k,v in config.items())
        rebuilt=run(['docker','create','--platform','linux/arm64',current['Id']]);containers.append(rebuilt)
        actual=scan(rebuilt);assert actual==expected,'Loader/service replacements or preserved image records differ'
        assert all(actual[name]==value for name,value in before.items() if name.startswith('artifacts/lib/modules/'))
        for label,records in [('before',before),('after',actual)]:
            with gzip.open(OUT/(label+'-image-files.json.gz'),'wt') as stream:json.dump(records,stream,sort_keys=True)
        root_raw={str(p):sha(p) for base in [QROOT/'perf-verify',QROOT/'workspaces/repository/corpus/results']
                  if base.exists() for p in base.rglob('*') if p.is_file() and not p.is_symlink()}
        # Require the prior root native payload to equal the accepted image.
        old_native = {n:v for n,v in before.items() if n.startswith(NATIVE_PATH+'/') and v[0]=='0'}
        root_native = {str(p.relative_to(QROOT)):sha(p) for p in (QROOT/NATIVE_PATH).rglob('*') if p.is_file()}
        assert root_native=={n:v[6] for n,v in old_native.items()},'Live root native payload differs from accepted image'
        new_native = {n:v for n,v in replacements.items() if n.startswith(NATIVE_PATH+'/') and v[0]=='0'}
        assert set(old_native)<=set(new_native),'Delivery unexpectedly removes prior native payload files'
        record['added_native_payload_files']=sorted(set(new_native)-set(old_native))
        for name,source in RUNTIME_FILES.items():
            dest=QROOT/name;assert sha(dest)==before[name][6]
            tmp=dest.with_name(dest.name+'.refreshing-'+str(os.getpid()));assert not tmp.exists();shutil.copy2(source,tmp);os.replace(tmp,dest)
        for name in new_native:
            dest=QROOT/name;dest.parent.mkdir(parents=True,exist_ok=True)
            tmp=dest.with_name(dest.name+'.refreshing-'+str(os.getpid()));assert not tmp.exists()
            shutil.copy2(package/name,tmp);os.replace(tmp,dest)
        for name,value in replacements.items():
            path=QROOT/name
            if value[0]=='0':assert sha(path)==value[6],name
        for name,value in before.items():
            if name.startswith('artifacts/lib/modules/') and value[0]=='0':assert sha(QROOT/name)==value[6],name
        assert all(sha(Path(name))==digest for name,digest in root_raw.items())
        assert producer_hashes()==p_hashes and all(sha(ROOT/name)==digest for name,digest in frozen.items())
        tmp=EXPORT.with_name(EXPORT.name+'.tmp');assert not tmp.exists()
        run(['docker','save','-o',str(tmp),TAG]);digest=sha(tmp);os.replace(tmp,EXPORT);export_committed=True
        record.update(status=0,phase='post-loader-and-service-packaged',image=current['Id'],config_equal=True,
            unchanged_image_records=sum(not scoped(n) for n in before),replacement_records=len(replacements),
            preserved_module_ko_count=sum(n.startswith('artifacts/lib/modules/') and n.endswith('.ko') for n in before),
            root_raw_files_preserved=len(root_raw),frozen_files_equal=len(frozen),export=dict(path=str(EXPORT),bytes=EXPORT.stat().st_size,sha256=digest),no_guest_or_emitted_p_execution=True,arm64_linker_cli_only=True)
except Exception:
    record.update(status=1,error=traceback.format_exc())
    if original_image and not export_committed:
        try:run(['docker','tag',original_image,TAG])
        except Exception:record['tag_restore_error']=traceback.format_exc()
finally:
    for container in containers:
        try:run(['docker','rm',container])
        except Exception:record.setdefault('container_cleanup_errors',[]).append(traceback.format_exc())
    if record.get('container_cleanup_errors'):record.update(status=1,phase='container-cleanup-failed')
    record['finished']=datetime.now(timezone.utc).isoformat();save()
    (OUT/'exit-code').write_text(str(record['status'])+'\n')
print(json.dumps({k:v for k,v in record.items() if k not in ['native_p_hashes','service_files']},indent=2))
raise SystemExit(record['status'])
