"""Replace the sole ARM runtime root after preserving its experiment records."""
from pathlib import Path
import datetime, fcntl, json, os, resource, shutil, subprocess, sys, tarfile, traceback

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
if len(sys.argv) != 5:
    raise SystemExit('usage: activate_arm_root.py OUTPUT IMAGE_CONTROLLER PRESERVATION_JSON REVISION')
OUT = HERE / sys.argv[1]
IMAGE_CONTROLLER = ROOT / sys.argv[2]
PRESERVATION = ROOT / sys.argv[3]
REVISION = sys.argv[4]
OUT.mkdir(exist_ok=False)
BASE = ROOT / '.cache/qemu-arm64-root'
TAR = ROOT / '.cache/container-images/arm64-runner-runtime.image.tar'
os.sched_setaffinity(0, {16, 18})
resource.setrlimit(resource.RLIMIT_AS, (48 * 1024**3, 48 * 1024**3))
state = dict(pid=os.getpid(), started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
             status='running', commands=[], scope='Existing ARM root replacement from the refreshed image; published old-root records retained. CPU16/18,48GiB,imageEX. No image/kernel/P/guest/benchmark changes.')

def save():
    (OUT / 'controller.json').write_text(json.dumps(state, indent=2) + '\n')

def image(tag):
    return subprocess.check_output(['docker', 'image', 'inspect', '--format', '{{.Id}}', tag], text=True).strip()

try:
    save()
    with open('/workspaces/.agent-state/kprog-lanes/locks/image', 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        source = json.loads(IMAGE_CONTROLLER.read_text())
        preservation = json.loads(PRESERVATION.read_text())
        archive_path = ROOT / preservation['archive']['path']
        assert preservation['canonical_root'] == str(BASE)
        assert source['status'] == 'complete'
        state.update(source_revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                     arm_image_before=image('bpf-benchmark/runner-runtime:arm64'), x86_image_before=image('bpf-benchmark/kprog:current'),
                     preservation_revision=REVISION, phase='preserved-record-comparison')
        assert state['arm_image_before'] == source['new_arm_image']
        for path in (archive_path, PRESERVATION):
            process = subprocess.Popen(['git', 'cat-file', 'blob', REVISION + ':' + str(path.relative_to(ROOT))], cwd=ROOT, stdout=subprocess.PIPE)
            compared = subprocess.run(['cmp', '-', str(path)], stdin=process.stdout)
            process.stdout.close()
            assert process.wait() == 0 and compared.returncode == 0
        with tarfile.open(archive_path, 'r:gz') as archive:
            members = archive.getmembers()
            for member in members:
                original = BASE / member.name
                if member.issym():
                    assert original.is_symlink() and os.readlink(original) == member.linkname
                else:
                    with archive.extractfile(member) as packed, original.open('rb') as data:
                        while chunk := packed.read(1024 * 1024):
                            assert data.read(len(chunk)) == chunk, member.name
                        assert data.read(1) == b''
        for name in preservation['host_matching_files']:
            with (BASE / name).open('rb') as old, (Path('/') / name).open('rb') as host:
                while chunk := old.read(1024 * 1024):
                    assert host.read(len(chunk)) == chunk, name
                assert host.read(1) == b''
        state.update(preserved_members_rechecked=len(members),
                     host_matching_files_rechecked=len(preservation['host_matching_files']),
                     image_controller=str(IMAGE_CONTROLLER), preservation=str(PRESERVATION),
                     phase='root-replacement')
        save()
        # Retire the old disposable root first so the frozen export recipe
        # never keeps a second base alongside it. Its raw records are above.
        assert BASE == ROOT / '.cache/qemu-arm64-root' and not BASE.is_symlink()
        shutil.rmtree(BASE)
        state['old_root_retired_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        save()
        command = ['make', '-C', str(ROOT), 'arm64-qemu-root', 'PLATFORM=qemu', 'ARCH=arm64',
                   'HOST_KERNEL_BUILD_DIR_ARM64=/workspaces/.agent-state/kprog-ck/build-arm64',
                   'NATIVE_BPF_ARTIFACTS_ARM64=' + str(ROOT / 'vendor/build/native-bpf/arm64/stage'),
                   'JOBS=2', '-W', str(TAR), '-o', str(TAR)]
        row = dict(command=command, log=str(OUT / 'root-export.log'))
        state['commands'].append(row)
        save()
        with Path(row['log']).open('wb') as stream:
            row['returncode'] = subprocess.run(command, cwd=ROOT, stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT).returncode
        save()
        if row['returncode']:
            raise RuntimeError((command, row['returncode']))
        state['payload'] = []
        for remote, original in [('/artifacts/user/native-bpf/arm64/kprog-perf-context-lto', ROOT / 'vendor/build/native-bpf/arm64/stage/kprog-perf-context-lto'),
                                 ('/usr/local/bin/native-link', ROOT / 'kprog/x86/native_lab/native_link/target/aarch64-unknown-linux-gnu/release/native-link'),
                                 ('/usr/local/lib/bpfrejit/libnative_loader.so', ROOT / 'runner/build-arm64-llvmbpf/native_loader/libnative_loader.so'),
                                 ('/qemu-init', ROOT / 'runner/scripts/qemu-arm64-init')]:
            target = BASE / remote.lstrip('/')
            with target.open('rb') as activated, original.open('rb') as canonical:
                while chunk := activated.read(1024 * 1024):
                    assert canonical.read(len(chunk)) == chunk, remote
                assert canonical.read(1) == b''
            state['payload'].append(dict(path=remote, bytes=target.stat().st_size, all_bytes_equal=True))
        state.update(arm_image_after=image('bpf-benchmark/runner-runtime:arm64'), x86_image_after=image('bpf-benchmark/kprog:current'),
                     status='complete', phase='functional-check-pending')
except Exception:
    state.update(status='failed', exception=traceback.format_exc())
finally:
    state['ended_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    save()
raise SystemExit(0 if state['status'] == 'complete' else 1)
