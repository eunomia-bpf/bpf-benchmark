"""Rebuild the existing ARM runtime products after the six-app x86 handoff."""
from pathlib import Path
import datetime, fcntl, json, os, resource, subprocess, sys, traceback

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / sys.argv[1]
OUT.mkdir(exist_ok=False)
os.sched_setaffinity(0, {16, 18})
resource.setrlimit(resource.RLIMIT_AS, (48 * 1024**3, 48 * 1024**3))
state = dict(pid=os.getpid(), started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
             status='running', commands=[], scope='Existing ARM compiler, cross linker and loader only; CPU16/18,48GiB,max2,imageEX. No P/kernel/image/root/guest/framework changes.')

def save():
    (OUT / 'controller.json').write_text(json.dumps(state, indent=2) + '\n')

def image():
    return subprocess.check_output(['docker', 'image', 'inspect', '--format', '{{.Id}}',
                                    'bpf-benchmark/kprog:current'], text=True).strip()

try:
    save()
    with open('/workspaces/.agent-state/kprog-lanes/locks/image', 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        state.update(source_revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                     x86_image_before=image(), phase='components')
        env = dict(os.environ, CARGO_BUILD_JOBS='2', CMAKE_BUILD_PARALLEL_LEVEL='2',
                   CARGO_TARGET_AARCH64_UNKNOWN_LINUX_GNU_LINKER='aarch64-linux-gnu-gcc',
                   CARGO_TARGET_AARCH64_UNKNOWN_LINUX_GNU_RUSTFLAGS='-C link-arg=--sysroot=' + str(ROOT / '.cache/aarch64-sysroot') + ' -C link-arg=-L' + str(ROOT / '.cache/aarch64-sysroot/usr/lib/aarch64-linux-gnu') + ' -C link-arg=-Wl,-rpath-link,' + str(ROOT / '.cache/aarch64-sysroot/usr/lib/aarch64-linux-gnu'))
        commands = [
            ['make', '-C', str(ROOT / 'vendor/bpf'), 'ARCH=arm64', 'VMLINUX_BTF=/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux', str(ROOT / 'vendor/build/native-bpf/arm64/stage/kprog-perf-context-lto'), 'JOBS=2'],
            ['cargo', 'build', '--locked', '--release', '--target', 'aarch64-unknown-linux-gnu', '--manifest-path', str(ROOT / 'kprog/x86/native_lab/native_link/Cargo.toml'), '-j2'],
            ['cmake', '--build', str(ROOT / 'runner/build-arm64-llvmbpf'), '--target', 'native_loader_shared', '-j2'],
            ['aarch64-linux-gnu-strip', '--strip-unneeded', str(ROOT / 'runner/build-arm64-llvmbpf/native_loader/libnative_loader.so')],
        ]
        for index, command in enumerate(commands):
            row = dict(command=command, log=str(OUT / ('build-%d.log' % index)))
            state['commands'].append(row)
            save()
            with Path(row['log']).open('wb') as stream:
                result = subprocess.run(command, cwd=ROOT, env=env, stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT)
            row['returncode'] = result.returncode
            save()
            if result.returncode:
                raise RuntimeError((command, result.returncode))
        state['products'] = [dict(path=str(p.relative_to(ROOT)), bytes=p.stat().st_size, elf_machine=int.from_bytes(p.read_bytes()[18:20], 'little')) for p in (
            ROOT / 'vendor/build/native-bpf/arm64/stage/kprog-perf-context-lto',
            ROOT / 'kprog/x86/native_lab/native_link/target/aarch64-unknown-linux-gnu/release/native-link',
            ROOT / 'runner/build-arm64-llvmbpf/native_loader/libnative_loader.so')]
        state.update(x86_image_after=image(), status='complete', phase='image-refresh-pending')
except Exception:
    state.update(status='failed', exception=traceback.format_exc())
finally:
    state['ended_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    save()
raise SystemExit(0 if state['status'] == 'complete' else 1)
