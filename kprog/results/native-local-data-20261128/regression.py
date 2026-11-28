"""Exercise mutable local storage through the real LTO, proof and kernel linker."""
from pathlib import Path
import ctypes, datetime, json, mmap, os, resource, subprocess, sys

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
COMPILER = ROOT / 'vendor/build/native-bpf/x86/stage/kprog-perf-context-lto'
LINKER = ROOT / 'kprog/x86/native_lab/native_link/target/release/native-link'
KERNEL = Path('/workspaces/.agent-state/kprog-ck/build-x86/vmlinux')
mode = sys.argv[1]
assert mode in ('before', 'after')
os.sched_setaffinity(0, {16, 18})
resource.setrlimit(resource.RLIMIT_AS, (48 * 1024**3, 48 * 1024**3))
D = OUT / (sys.argv[2] if len(sys.argv) > 2 else mode)
D.mkdir(exist_ok=False)
report = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), mode=mode,
              commands=[], architectures=[])

def run(command, name):
    p = subprocess.run(list(map(str, command)), cwd=ROOT, capture_output=True)
    (D / (name + '.stdout')).write_bytes(p.stdout)
    (D / (name + '.stderr')).write_bytes(p.stderr)
    report['commands'].append(dict(command=list(map(str, command)), returncode=p.returncode))
    assert p.returncode == 0, (name, p.returncode, p.stderr[-3000:])
    return p.stdout.decode()

source = D / 'input.c'
source.write_text('''static _Bool alerted;
static unsigned long count = 3;
unsigned long entry(void *ctx) { if (!alerted) alerted = 1; return count++ + alerted; }
unsigned long other(void *ctx) { return count + alerted; }
extern unsigned long target(void *ctx);
static unsigned long (*dispatch)(void *) = target;
unsigned long helper_entry(void *ctx) { return dispatch(ctx); }
''')

def execute(objects):
    reader, writer = os.pipe()
    pid = os.fork()
    if pid == 0:
        os.close(reader)
        try:
            flag = ctypes.c_ubyte(0)
            count = ctypes.c_ulong(30)
            plan = D / 'execution-plan.json'
            addresses = dict(alerted=ctypes.addressof(flag), count=ctypes.addressof(count))
            plan.write_text(json.dumps(dict(version=1, maps=[
                dict(name=name, addr=value) for name, value in addresses.items()])))
            functions, pages = {}, []
            for entry, obj in objects.items():
                binary = D / (entry + '.bin')
                patches = D / (entry + '.map-patches.tsv')
                p = subprocess.run([str(LINKER), '--input', str(obj), '--symbol', entry,
                    '--mode', 'kernel', '--preserve-entry-abi', '--link-plan', str(plan),
                    '--output', str(binary), '--output-map-patches', str(patches)], capture_output=True)
                (D / (entry + '-kernel.stderr')).write_bytes(p.stderr)
                assert p.returncode == 0, p.stderr
                code = bytearray(binary.read_bytes())
                for line in patches.read_text().splitlines():
                    name, offset = line.split('\t')
                    offset = int(offset)
                    code[offset:offset + 8] = addresses[name].to_bytes(8, 'little')
                code += b'\xc3'
                page = mmap.mmap(-1, len(code), prot=mmap.PROT_READ | mmap.PROT_WRITE)
                page.write(code)
                address = ctypes.addressof(ctypes.c_char.from_buffer(page))
                libc = ctypes.CDLL(None, use_errno=True)
                libc.mprotect.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int]
                assert libc.mprotect(address, len(code), mmap.PROT_READ | mmap.PROT_EXEC) == 0
                pages.append(page)
                functions[entry] = ctypes.CFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)(address)
            observed = [functions['entry'](None), functions['other'](None)]
            count.value, flag.value = 90, 0
            observed += [functions['entry'](None), functions['other'](None)]
            result = dict(values=observed, count=count.value, flag=flag.value)
            os.write(writer, json.dumps(result).encode())
            os._exit(0)
        except BaseException as error:
            os.write(writer, json.dumps(dict(error=repr(error))).encode())
            os._exit(1)
    os.close(writer)
    with os.fdopen(reader) as stream:
        text = stream.read()
    _, status = os.waitpid(pid, 0)
    result = dict(exitcode=os.waitstatus_to_exitcode(status), result=json.loads(text) if text else None)
    if mode == 'after':
        assert result == dict(exitcode=0, result=dict(values=[31, 32, 91, 92], count=91, flag=1)), result
    return result

try:
    for arch in ('x86_64', 'aarch64'):
        native = D / (arch + '.o')
        run(['clang-18', '--target=' + arch + '-linux-gnu', '-O3', '-fPIC',
             '-fembed-bitcode=all', '-c', source, '-o', native], arch + '-frontend')
        row = dict(architecture=arch, entries=[])
        report['architectures'].append(row)
        objects = {}
        for entry in ('entry', 'other'):
            obj = D / (arch + '-' + entry + '.o')
            run([COMPILER, native, '--symbol', entry, '--prog-type', '0',
                 '--kernel-btf', KERNEL, '-o', obj], arch + '-' + entry + '-lto')
            text = run(['llvm-readelf-18', '-s', '-r', obj], arch + '-' + entry + '-elf')
            names = [name for name in ('alerted', 'count') if any(
                name in line and ('GOTPCREL' in line or 'GOT_PAGE' in line or 'GOT_LO12' in line)
                for line in text.splitlines())]
            row['entries'].append(dict(entry=entry, externally_bound=names))
            if mode == 'after':
                assert names == ['alerted', 'count'], (arch, entry, names)
            proof = D / (arch + '-' + entry + '.proof.o')
            run([LINKER, '--input', obj, '--symbol', entry, '--mode', 'proof',
                 '--preserve-entry-abi', '--output', proof], arch + '-' + entry + '-proof')
            objects[entry] = proof
        if arch == 'x86_64':
            report['execution'] = execute(objects)
        if mode == 'after':
            helper = D / (arch + '-helper.o')
            run([COMPILER, native, '--symbol', 'helper_entry', '--prog-type', '0',
                 '--kernel-btf', KERNEL, '-o', helper], arch + '-helper-lto')
            text = run(['llvm-readelf-18', '-s', '-r', helper], arch + '-helper-elf')
            row['unwritten_function_slot_folded'] = not any(
                'dispatch' in line and ('GOTPCREL' in line or 'GOT_PAGE' in line or 'GOT_LO12' in line)
                for line in text.splitlines())
            assert row['unwritten_function_slot_folded'], arch
            assert any('UND' in line and 'target' in line for line in text.splitlines()), arch
            producer_arch = 'x86' if arch == 'x86_64' else 'arm64'
            actual = ROOT / ('vendor/build/native-bpf/' + producer_arch + '/stage/tracee/tracee.native.o')
            obj = D / (arch + '-tracee.o')
            entry = 'tracepoint__sched__sched_process_fork'
            run([COMPILER, actual, '--symbol', entry, '--prog-type', '17',
                 '--kernel-btf', KERNEL, '-o', obj], arch + '-tracee-lto')
            text = run(['llvm-readelf-18', '-s', '-r', obj], arch + '-tracee-elf')
            assert any('alerted_find_vma_unsupported' in line and
                       ('GOTPCREL' in line or 'GOT_PAGE' in line or 'GOT_LO12' in line)
                       for line in text.splitlines()), arch
            proof = D / (arch + '-tracee.proof.o')
            run([LINKER, '--input', obj, '--symbol', entry, '--mode', 'proof',
                 '--output', proof], arch + '-tracee-proof')
            text = run(['llvm-readelf-18', '-s', proof], arch + '-tracee-proof-elf')
            assert any('UND' in line and 'alerted_find_vma_unsupported' in line
                       for line in text.splitlines()), arch
            row['actual_tracee_global_bound_by_name'] = True
            actual = ROOT / ('vendor/build/native-bpf/' + producer_arch + '/stage/tetragon/bpf_execve_event_v61.native.o')
            obj = D / (arch + '-tetragon.o')
            run([COMPILER, actual, '--symbol', 'execve_send', '--prog-type', '17',
                 '--kernel-btf', KERNEL, '-o', obj], arch + '-tetragon-lto')
            text = run(['llvm-readelf-18', '-s', '-r', obj], arch + '-tetragon-elf')
            assert not any(line.split()[-1:] == ['probe_read'] for line in text.splitlines()), arch
            proof = D / (arch + '-tetragon.proof.o')
            run([LINKER, '--input', obj, '--symbol', 'execve_send', '--mode', 'proof',
                 '--output', proof], arch + '-tetragon-proof')
            row['actual_tetragon_helper_slot_folded'] = True
    if mode == 'before':
        assert report['execution']['exitcode'] != 0, report['execution']
    report['status'] = 'pass'
finally:
    (D / 'result.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
