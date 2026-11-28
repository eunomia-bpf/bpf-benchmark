"""Replace the existing ARM image with the already-built canonical products."""
from pathlib import Path
import datetime, fcntl, json, os, resource, subprocess, sys, tarfile, traceback

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / sys.argv[1]
OUT.mkdir(exist_ok=False)
KERNEL = Path('/workspaces/.agent-state/kprog-ck/build-arm64')
STAGE = ROOT / 'vendor/build/native-bpf/arm64/stage'
TAG = 'bpf-benchmark/runner-runtime:arm64'
os.sched_setaffinity(0, {16, 18})
resource.setrlimit(resource.RLIMIT_AS, (48 * 1024**3, 48 * 1024**3))
state = dict(pid=os.getpid(), started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
             status='running', commands=[], scope='Existing ARM image/tag/tar only; canonical P/kernel/products already built. CPU16/18,48GiB,max2,imageEX. No root or guest changes.')

def save():
    (OUT / 'controller.json').write_text(json.dumps(state, indent=2) + '\n')

def output(command):
    return subprocess.check_output(command, cwd=ROOT, text=True).strip()

def image(tag):
    return output(['docker', 'image', 'inspect', '--format', '{{.Id}}', tag])

def run(command, name):
    row = dict(command=command, log=str(OUT / (name + '.log')))
    state['commands'].append(row)
    save()
    with Path(row['log']).open('wb') as stream:
        result = subprocess.run(command, cwd=ROOT, stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT)
    row['returncode'] = result.returncode
    save()
    if result.returncode:
        raise RuntimeError((command, result.returncode))

def compare_payload(container, remote, expected, directory=False):
    prefix = Path(remote).name + '/' if directory else ''
    seen, size = set(), 0
    command = ['docker', 'cp', container + ':' + remote, '-']
    with (OUT / ('payload-' + Path(remote).name + '.log')).open('wb') as error:
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=error)
        try:
            with tarfile.open(fileobj=process.stdout, mode='r|') as archive:
                for member in archive:
                    if member.isdir():
                        continue
                    assert member.name.startswith(prefix), member.name
                    name = member.name[len(prefix):]
                    original = expected[name]
                    assert name not in seen
                    if member.issym():
                        assert original.is_symlink() and os.readlink(original) == member.linkname
                    else:
                        assert member.isfile() and not original.is_symlink() and member.size == original.stat().st_size
                        with archive.extractfile(member) as packed, original.open('rb') as source:
                            while chunk := packed.read(1024 * 1024):
                                assert source.read(len(chunk)) == chunk, (remote, name)
                                size += len(chunk)
                            assert source.read(1) == b''
                    seen.add(name)
        finally:
            process.stdout.close()
            code = process.wait()
        assert code == 0
    assert seen == set(expected)
    return dict(command=command, entries=len(seen), bytes=size, all_payload_bytes_equal=True)

try:
    save()
    with open('/workspaces/.agent-state/kprog-lanes/locks/image', 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        state.update(source_revision=output(['git', 'rev-parse', 'HEAD']), old_arm_image=image(TAG),
                     x86_image_before=image('bpf-benchmark/kprog:current'), phase='image')
        command = ['make', '-C', str(ROOT)]
        old = [str(KERNEL / 'arch/arm64/boot/Image'), str(KERNEL / 'arch/arm64/boot/vmlinuz.efi')]
        old += ['host-' + name + '-arm64' for name in ('kernel', 'kinsn', 'rust', 'shim', 'source-apps', 'runner', 'micro-programs', 'stage2-programs', 'bpfopt-llvm', 'native-bpf')]
        old.append('host-arm64-sim-proofs')
        for target in old:
            command += ['-o', target]
        command += ['arm64-runner-runtime-image-tar', 'HOST_KERNEL_BUILD_DIR_ARM64=' + str(KERNEL),
                    'NATIVE_BPF_ARTIFACTS_ARM64=' + str(STAGE), 'ARM64_RUNNER_RUNTIME_IMAGE=' + TAG, 'JOBS=2', 'IMAGE_BUILD_JOBS=2']
        run(command[:1] + ['-n'] + command[1:], 'image-dry-run')
        run(command, 'image')
        state.update(new_arm_image=image(TAG), phase='payload')
        container = output(['docker', 'create', '--platform', 'linux/arm64', state['new_arm_image'], '/bin/true'])
        try:
            state['payload'] = [compare_payload(container, '/artifacts/user/native-bpf/arm64',
                {str(p.relative_to(STAGE)): p for p in STAGE.rglob('*') if p.is_file() or p.is_symlink()}, True)]
            for remote, host in [('/usr/local/bin/native-link', ROOT / 'kprog/x86/native_lab/native_link/target/aarch64-unknown-linux-gnu/release/native-link'),
                                 ('/usr/local/lib/bpfrejit/libnative_loader.so', ROOT / 'runner/build-arm64-llvmbpf/native_loader/libnative_loader.so')]:
                state['payload'].append(compare_payload(container, remote, {Path(remote).name: host}))
        finally:
            run(['docker', 'rm', container], 'inspection-container-removal')
        if state['old_arm_image'] != state['new_arm_image']:
            if state['old_arm_image'] in output(['docker', 'image', 'ls', '--no-trunc', '-q']).splitlines():
                run(['docker', 'image', 'rm', state['old_arm_image']], 'old-image-retirement')
            else:
                state['old_image_retirement'] = 'already absent'
        state.update(x86_image_after=image('bpf-benchmark/kprog:current'), status='complete', phase='root-activation-pending')
except Exception:
    state.update(status='failed', exception=traceback.format_exc())
finally:
    state['ended_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    save()
raise SystemExit(0 if state['status'] == 'complete' else 1)
