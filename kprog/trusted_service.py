"""Kernel-backed trusted specializer, registered before application startup.

Only the kernel capability FD is a request endpoint. Applications submit native
bytes to the kernel; the service never accepts a producer proof or file path.
"""
from __future__ import annotations
import argparse
import ctypes as c
import errno
import fcntl
import importlib.util
import hashlib
import shutil
import contextlib
import traceback
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from trusted_generation import packet_bounds_compiler, declarations, u32, elf_symbol

class Request(c.Structure):
    _fields_ = [(n, c.c_uint32) for n in ('version','arch','source_prog_id','flags')] + [
        ('request_id',c.c_uint64)] + [(n,c.c_uint32) for n in ('native_size','entry_size','metadata_size','reserved')] + [
        (n,c.c_uint64) for n in ('native_user','entry_user','metadata_user')]

class Result(c.Structure):
    _fields_ = [('request_id',c.c_uint64),('status',c.c_int32),('prog_id',c.c_uint32),('reserved',c.c_uint64)]

NEXT = (3 << 30) | (c.sizeof(Request) << 16) | (ord('N') << 8) | 0x71
COMPLETE = (1 << 30) | (c.sizeof(Result) << 16) | (ord('N') << 8) | 0x73
LIBC = c.CDLL(None, use_errno=True)
LIBC.ioctl.argtypes = [c.c_int, c.c_ulong, c.c_void_p]
LIBC.ioctl.restype = c.c_int


def ioctl(fd, operation, value):
    while LIBC.ioctl(fd, operation, c.byref(value)) < 0:
        error = c.get_errno()
        if error != errno.EINTR:
            raise OSError(error, os.strerror(error))


def next_request(fd):
    request = Request(version=1)
    buffers = None
    while True:
        try:
            ioctl(fd, NEXT, request)
        except OSError as error:
            if error.errno != errno.EMSGSIZE:
                raise
            # A canceled queue head can change sizes between the probe/copy.
            buffers = [c.create_string_buffer(n) for n in (request.native_size, request.entry_size, request.metadata_size)]
            request.native_user, request.entry_user, request.metadata_user = [c.addressof(b) for b in buffers]
        else:
            if buffers is None:
                raise RuntimeError('NEXT accepted missing native buffers')
            break
    spans = [bytes(b.raw[:n]) for b,n in zip(buffers,(request.native_size,request.entry_size,request.metadata_size))]
    return request, spans


def strict_json(text):
    return json.loads(text)


class Context(c.Structure):
    _fields_ = [('request_id',c.c_uint64)] + [(n,c.c_uint32) for n in (
        'prog_type','expected_attach_type','prog_flags','prog_ifindex','attach_btf_id',
        'attach_btf_obj_id','attach_prog_id','gpl_compatible','source_btf_id','token_present')]

class Map(c.Structure):
    _fields_ = [('request_id',c.c_uint64)] + [(n,c.c_uint32) for n in (
        'map_id','depth','map_type','key_size','value_size','max_entries','map_flags',
        'btf_id','btf_key_type_id','btf_value_type_id','has_inner','reserved')]

GET_CONTEXT = (3 << 30) | (c.sizeof(Context) << 16) | (ord('N') << 8) | 0x75
GET_MAP = (3 << 30) | (c.sizeof(Map) << 16) | (ord('N') << 8) | 0x76


def kernel_facts(fd,request,envelope):
    if request.source_prog_id:
        context = Context(request_id=request.request_id)
        ioctl(fd,GET_CONTEXT,context)
        if context.request_id != request.request_id:
            raise RuntimeError('kernel context request identity mismatch')
        actual = {n:getattr(context,n) for n,_ in Context._fields_ if n != 'request_id'}
    else:
        actual = dict(envelope['load_context'])
    actual.update(id=request.source_prog_id,maps=[])
    for item in envelope['maps']:
        mid = u32(item['map_id'],'map_id')
        depth = 0; chain = []
        while True:
            m = Map(request_id=request.request_id,map_id=mid,depth=depth)
            ioctl(fd,GET_MAP,m)
            if m.request_id != request.request_id or m.map_id != mid or m.depth != depth:
                raise RuntimeError('kernel map query identity/shape mismatch')
            node = {f:getattr(m,f) for f in SHAPE}
            chain.append(node)
            if not m.has_inner:break
            depth += 1
        for outer,inner in zip(chain,chain[1:]):outer['inner_map'] = inner
        chain[0]['id'] = mid
        actual['maps'].append(chain[0])
    return actual


CONTEXT = {'prog_type','expected_attach_type','prog_flags','attach_btf_id',
           'attach_btf_obj_id','attach_prog_id','prog_ifindex'}
SHAPE = {'map_type','key_size','value_size','max_entries','map_flags'}
SECTIONS = {1:'socket',2:'kprobe/trusted',3:'classifier',4:'action',
    5:'tracepoint/trusted/trusted',6:'xdp',7:'perf_event',8:'cgroup_skb/ingress',
    9:'cgroup/sock',10:'lwt_in',11:'lwt_out',12:'lwt_xmit',13:'sockops',
    14:'sk_skb/stream_parser',15:'cgroup/dev',16:'sk_msg',17:'raw_tracepoint/trusted',
    18:'cgroup/bind4',19:'lwt_seg6local',20:'lirc_mode2',21:'sk_reuseport',
    22:'flow_dissector',23:'cgroup/sysctl',24:'raw_tracepoint.w/trusted',
    25:'cgroup/getsockopt',26:'fentry/trusted',27:'struct_ops/trusted',
    28:'freplace/trusted',29:'lsm/trusted',30:'sk_lookup',31:'syscall',32:'netfilter'}


def normalize(envelope, actual=None):
    # Registered requests query pinned maps; ordinary post already carries the
    # live fd's shape. Both use the same symbolic generation view below.
    context = envelope if actual is None else actual
    used = {} if actual is None else {m['id']:m for m in actual['maps']}
    maps = []; names = set()
    for item in envelope['maps']:
        name = item['name']
        if elf_symbol(name) in names:
            raise ValueError('invalid or duplicate map symbol')
        names.add(name)
        source = item if actual is None else used[u32(item['map_id'],'map_id')]
        offset = item.get('value_offset')
        typed = dict(name=name,value_offset=offset,**{f:source[f] for f in SHAPE})
        if source['map_type'] in {12,13} and 'inner_map' in source:
            typed['inner_map'] = source['inner_map']
        maps.append(typed)
    section = SECTIONS[context['prog_type']]
    metadata = dict(version=1,prog_type=context['prog_type'],section=section,maps=maps)
    metadata['kernel_kfunc_context'] = envelope.get('kernel_kfunc_context', False)
    metadata['globals'] = envelope.get('globals', {})
    declarations(metadata)
    return metadata


def adapter(arch):
    isa = {1:'x86',2:'arm64'}[arch]
    spec = importlib.util.spec_from_file_location('kprog_'+isa+'_trusted_worker',
        ROOT / 'kprog' / isa / 'trusted_specializer.py')
    worker = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = worker
    spec.loader.exec_module(worker)
    return worker


def file_digest(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as source:
        for chunk in iter(lambda: source.read(1024*1024), b''): digest.update(chunk)
    return digest.hexdigest()


def tree_digest(top):
    """Content digest of a directory tree ('' when absent); symlinks by target text."""
    top = Path(top)
    if not top.is_dir(): return ''
    digest = hashlib.sha256()
    for path in sorted(top.rglob('*')):
        if path.is_symlink(): body = 'link:' + os.readlink(path)
        elif path.is_file(): body = file_digest(path)
        else: continue
        digest.update((str(path.relative_to(top)) + '\0' + body + '\0').encode())
    return digest.hexdigest()


def clang_identity(real):
    """Compiler identity independent of the host it runs on: the version line and the
    digest of its resource headers (the target triple line of --version is the host's)."""
    real = shutil.which(real) or real
    version = subprocess.run([real, '--version'], check=True, text=True, capture_output=True).stdout.splitlines()[0]
    resource = subprocess.run([real, '-print-resource-dir'], check=True, text=True, capture_output=True).stdout.strip()
    return version + ' ' + tree_digest(Path(resource)/'include')


def source_identities(arch, linker, loader, bounds):
    """One source manifest for service receipts and ordinary-post cache keys.

    Every entry is content: files inside the service root by root-relative path,
    tools by role, the target kernel BTF and the target include tree by digest.
    No absolute path, environment path or install location enters, so the guest
    and a host producer that hold the same inputs compute the same manifest.
    `loader` is receipt-only (generation never runs it); None leaves it out."""
    isa = {1:'x86',2:'arm64'}[arch]
    paths = [Path(__file__), ROOT/'kprog/trusted_generation.py',
        ROOT/'kprog'/isa/'trusted_specializer.py',
        ROOT/'kprog/libnativeloader/src/native_loader.cpp',
        ROOT/'kinsn/module/include/native_lab_trusted_wire.h',
        ROOT/'kprog/x86/packet_bounds_ir.cpp',
        ROOT/'kprog/stock-path/bin/clang', ROOT/'kprog/stock-path/include/stock_native_input.h']
    # Include transitive generator/header inputs shipped by package_service.py.
    for pattern in ('kprog/*.py', f'kprog/{isa}/*.h', f'kprog/{isa}/micro-prog/*.py',
                    f'kprog/{isa}/micro-prog/*.h', 'kprog/x86/micro-prog/*.py', 'kprog/formal/generated/*.h',
                    'kprog/formal/c/*.h', 'vendor/libbpf/src/*.h',
                    'vendor/libbpf/include/**/*.h', 'kinsn/module/include/native_lab_input.h',
                    'kprog/x86/native_lab/native_link/Cargo.*', 'kprog/x86/native_lab/native_link/src/**/*.rs'):
        paths.extend(ROOT.glob(pattern))
    identities = {}
    for path in sorted(set(paths)):
        identities[str(path.resolve().relative_to(ROOT.resolve()))] = file_digest(path)
    # native_link and packet-bounds are identified by the sources they are built from (the crate
    # files and packet_bounds_ir.cpp above), not by the bytes a given host's build produced.
    tools = {'tool:bpf_clang_wrapper': os.environ.get('CLANG', str(ROOT/'kprog/stock-path/bin/clang'))}
    if loader is not None: tools['tool:loader'] = loader
    for role, tool in tools.items():
        tool = Path(shutil.which(str(tool)) or tool)
        identities[role] = file_digest(tool)
    state = os.environ.get('KPROG_TRUSTED_COMPILE_STATE')
    if state:
        # The compiler runs on the broker side; its recorded content digest is the identity.
        identities['tool:real_clang'] = strict_json((Path(state)/'ready.json').read_text())['compiler_sha256']
    else:
        identities['tool:real_clang'] = clang_identity(os.environ.get('KPROG_REAL_CLANG', '/usr/lib/llvm-18/bin/clang'))
    identities['target_btf'] = file_digest(os.environ.get('KPROG_KERNEL_BTF', '/sys/kernel/btf/vmlinux'))
    multiarch = {1:'x86_64-linux-gnu',2:'aarch64-linux-gnu'}[arch]
    sysroot = Path(os.environ.get('KPROG_ARM64_SYSROOT') or '/') if arch == 2 else Path('/')
    identities['target_include'] = tree_digest(sysroot/'usr/include'/multiarch)
    return identities


def load_service_artifacts(args, fd, request, actual, envelope, artifacts, job):
    """Keep verification, trusted compilation, linking and installation ordered."""
    def load(phase, candidate):
        argv = [args.loader, phase, fd, request.request_id, request.source_prog_id,
            candidate['native_object'], candidate['symbol'], candidate['native_proof_object'],
            candidate['simulator_object'], candidate['simulator_program'], args.native_link]
        argv.extend(actual[f] for f in ('expected_attach_type','prog_flags','attach_btf_id',
            'attach_btf_obj_id','attach_prog_id','prog_ifindex'))
        if not request.source_prog_id:
            argv.extend([actual['prog_type'],actual['gpl_compatible'],
                actual['source_btf_id'],actual.get('source_func_type_id',0)])
        for item in envelope['maps']:
            argv.extend([item['name'],item['map_id'],
                'null' if item['value_offset'] is None else item['value_offset']])
        result = subprocess.run([str(x) for x in argv], pass_fds=(fd,), text=True, capture_output=True)
        (job/(phase+'.stdout')).write_text(result.stdout)
        (job/(phase+'.stderr')).write_text(result.stderr)
        result.check_returncode()
        completion = strict_json(result.stdout)
        if completion['request_id'] != request.request_id or completion['status'] or not completion['prog_id']:
            raise RuntimeError('loader returned an invalid completion')
        return completion
    return load('load', artifacts)


def serve(args):
    import tarfile
    from datetime import datetime,timezone
    root = args.state.resolve()
    root.mkdir(mode=0o700,parents=True,exist_ok=True)
    stat = root.stat()
    worker = adapter(args.arch)
    request_lock = os.open(root/'request.lock',os.O_CREAT | os.O_RDWR | os.O_CLOEXEC,0o600)
    fd = os.open(args.endpoint,os.O_RDWR | os.O_CLOEXEC)
    try:
        print(json.dumps(dict(ready=True,arch=args.arch,endpoint=str(args.endpoint))),flush=True)
        while True:
            request, (native,entry_bytes,meta_bytes) = next_request(fd)
            fcntl.flock(request_lock,fcntl.LOCK_EX)
            record = dict(request_id=request.request_id,source_prog_id=request.source_prog_id,
                native_sha256=hashlib.sha256(native).hexdigest(),execution_mode='submitted-native',
                started=datetime.now(timezone.utc).isoformat())
            with tempfile.TemporaryDirectory(prefix='request-',dir=root) as temporary:
                job = Path(temporary)
                (job/'kernel.native.o').write_bytes(native)
                (job/'kernel.entry').write_bytes(entry_bytes)
                (job/'kernel.metadata.json').write_bytes(meta_bytes)
                try:
                    entry = entry_bytes.decode('ascii')
                    envelope = strict_json(meta_bytes)
                    actual = kernel_facts(fd,request,envelope)
                    (job/'kernel.facts.json').write_text(json.dumps(actual,indent=2))
                    metadata = normalize(envelope,actual)
                    (job/'generation.metadata.json').write_text(json.dumps(metadata,indent=2))
                    bounds = args.sim_bounds_compiler or packet_bounds_compiler()
                    identities = source_identities(request.arch,args.native_link,args.loader,bounds)
                    (job/'source-identities.json').write_text(json.dumps(identities,indent=2))
                    artifacts = worker.specialize(native,entry,metadata,job/'generated',args.native_link,bounds_compiler=bounds)
                    completion = load_service_artifacts(args,fd,request,actual,envelope,artifacts,job)
                    record.update(completion)
                except Exception as error:
                    record.update(status=-errno.EINVAL if isinstance(error,(ValueError,KeyError,UnicodeError)) else -errno.EIO,
                                  error=str(error),traceback=traceback.format_exc())
                    (job/'error.json').write_text(json.dumps(record,indent=2))
                    archive = root / (str(request.request_id)+'.failure.tar.gz')
                    with tarfile.open(archive,'x:gz') as output:
                        output.add(job,arcname='request')
                    record['failure_archive'] = str(archive)
                    ioctl(fd,COMPLETE,Result(request_id=request.request_id,status=record['status']))
                if record['status'] == 0:
                    archive = root / (str(request.request_id)+'.success.tar.gz')
                    with tarfile.open(archive,'x:gz') as output:
                        output.add(job,arcname='request')
                    record['artifact_archive'] = str(archive)
                record['finished'] = datetime.now(timezone.utc).isoformat()
                with (root/'requests.jsonl').open('a') as log:
                    log.write(json.dumps(record)+'\n')
                print(json.dumps(record),flush=True)
            fcntl.flock(request_lock,fcntl.LOCK_UN)
    finally:
        os.close(fd)
        os.close(request_lock)


def run_application(args):
    """Register outside the application container; never pass its capability."""
    import signal
    import threading
    import tarfile
    from datetime import datetime, timezone
    if not args.results:
        raise ValueError('--run requires --results for service evidence')
    args.results.parent.mkdir(parents=True,exist_ok=True)
    args.state.mkdir(mode=0o700,parents=True,exist_ok=True)
    if args.module and subprocess.run(['mountpoint','-q','/sys/kernel/debug']).returncode:
        subprocess.run(['mount','-t','debugfs','debugfs','/sys/kernel/debug'],check=True)
    if args.module and not Path('/sys/module',args.module.stem).is_dir():
        subprocess.run(['insmod',str(args.module)],check=True)
    with tempfile.TemporaryDirectory(prefix='session-',dir=args.state) as temporary:
        private=Path(temporary)
        service=None
        reader=None
        summary=dict(started=datetime.now(timezone.utc).isoformat(),command=args.run)
        with (private/'service.log').open('w') as log:
            try:
                service=subprocess.Popen([sys.executable,str(Path(__file__).resolve()),
                    '--arch',str(args.arch),'--endpoint',str(args.endpoint),
                    '--state',str(private/'requests'),'--native-link',str(args.native_link),
                    '--loader',str(args.loader),
                    *(['--sim-bounds-compiler',str(args.sim_bounds_compiler)]
                      if args.sim_bounds_compiler else [])],stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,text=True,start_new_session=True)
                line=service.stdout.readline()
                log.write(line);log.flush()
                ready=json.loads(line)
                if not ready.get('ready'):
                    raise RuntimeError('trusted service did not register')
                summary['service']=ready
                def drain():
                    for line in service.stdout:
                        log.write(line);log.flush()
                reader=threading.Thread(target=drain)
                reader.start()
                env=dict(os.environ,BPFREJIT_NATIVE_LOADER_REQUIRE_BOUND_PROOF='1')
                # Popen closes every non-stdio FD. The service capability also
                # stays CLOEXEC inside the separately registered process.
                done=subprocess.run(args.run,env=env,close_fds=True)
                summary['returncode']=done.returncode
                if service.poll() is not None:
                    raise RuntimeError('trusted service exited during the application run')
                return done.returncode
            except BaseException as error:
                summary['error']=repr(error)
                raise
            finally:
                if service is not None:
                    if service.poll() is None:
                        if 'service' in summary:
                            # COMPLETE wakes the native client before the worker
                            # has archived/logged its terminal request. Let that
                            # request finish before terminating the idle service.
                            with (private/'requests/request.lock').open('rb') as request_lock:
                                fcntl.flock(request_lock,fcntl.LOCK_EX)
                                if service.poll() is None:
                                    os.killpg(service.pid,signal.SIGTERM)
                        else:
                            os.killpg(service.pid,signal.SIGTERM)
                    summary['service_returncode']=service.wait()
                if reader is not None:
                    reader.join()
                elif service is not None:
                    log.write(service.stdout.read())
                if service is not None:
                    service.stdout.close()
                log.flush()
                summary['finished']=datetime.now(timezone.utc).isoformat()
                (private/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
                with tarfile.open(args.results,'x:gz') as archive:
                    archive.add(private,arcname='service')
                print(json.dumps(dict(trusted_service_archive=str(args.results))),flush=True)


POST_CACHE_BYTES = 8 * 1024 * 1024 * 1024


def post_cache_key(arch, native, entry, context, identities):
    value = dict(arch=arch, native_sha256=hashlib.sha256(native).hexdigest(),
                 entry=entry, context=context, sources=identities)
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def cached_post(arch, native, entry, context, identities, output, linker, cache):
    """Publish complete entries; copy under the eviction lock before verification."""
    cache.mkdir(mode=0o700, parents=True, exist_ok=True)
    key = post_cache_key(arch, native, entry, context, identities)
    target = cache/key
    with (cache/(key+'.lock')).open('a') as owner, (cache/'cache.lock').open('a') as gate:
        fcntl.flock(owner, fcntl.LOCK_EX)
        fcntl.flock(gate, fcntl.LOCK_EX)
        hit = target.is_dir()
        if not hit:
            fcntl.flock(gate, fcntl.LOCK_UN)
            for stale in cache.glob('.build-'+key+'-*'): shutil.rmtree(stale)
            with tempfile.TemporaryDirectory(prefix='.build-'+key+'-', dir=cache) as temporary:
                job = Path(temporary); generated = job/'generated'
                error = ''
                with (job/'generation.log').open('w') as log, contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
                    try:
                        adapter(arch).specialize(native, entry, context, generated, linker)
                    except Exception:
                        error = traceback.format_exc()
                        commands = generated/'commands.jsonl'
                        if commands.exists(): error += '\ncommands.jsonl:\n' + commands.read_text()
                        log.write(error)
                        # Failed compiler intermediates can be gigabytes; keep diagnostics.
                        shutil.rmtree(generated, ignore_errors=True)
                if error: generated.mkdir()
                (job/'result.json').write_text(json.dumps(dict(origin=str(generated), origin_real=os.path.realpath(generated), error=error)))
                (job/'source-identities.json').write_text(json.dumps(identities, sort_keys=True))
                fcntl.flock(gate, fcntl.LOCK_EX)
                os.rename(job, target)
        result = strict_json((target/'result.json').read_text())
        shutil.copytree(target/'generated', output)
        shutil.copyfile(target/'generation.log', output.parent/'generation.log')
        if not result['error']:
            artifacts = output/'artifacts.json'
            # The producer writes resolved paths; the recorded origin can carry symlinks.
            text = artifacts.read_text()
            for origin in {result['origin'], result.get('origin_real', ''), os.path.realpath(result['origin'])} - {''}:
                text = text.replace(origin, str(output))
            artifacts.write_text(text)
        record = dict(key=key, cache='hit' if hit else 'miss', error=result['error'])
        (output.parent/'cache.json').write_text(json.dumps(record))
        os.utime(target, None)
        entries = [p for p in cache.iterdir() if len(p.name)==64 and
                   all(c in '0123456789abcdef' for c in p.name) and p.is_dir()]
        sizes = {p:sum(f.stat().st_size for f in p.rglob('*') if f.is_file()) for p in entries}
        total = sum(sizes.values())
        for old in sorted(entries, key=lambda p:p.stat().st_mtime):
            if total <= POST_CACHE_BYTES: break
            if old != target:
                shutil.rmtree(old); total -= sizes[old]
        return record


def generate_post(arguments):
    """Reuse generated B; the loader still binds live maps and verifies every load."""
    arch, native, entry, metadata, output, linker, cache = arguments
    native, metadata, output, linker, cache = map(Path, (native, metadata, output, linker, cache))
    context = normalize(strict_json(metadata.read_text()))
    context['maps'].sort(key=lambda item: item['name'])
    identities = source_identities(int(arch), linker, None, packet_bounds_compiler())
    record = cached_post(int(arch), native.read_bytes(), entry, context, identities, output, linker, cache)
    print(json.dumps(record), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--arch',type=int,choices=(1,2),required=True)
    parser.add_argument('--endpoint',type=Path,required=True)
    parser.add_argument('--state',type=Path,required=True)
    parser.add_argument('--native-link',type=Path,required=True)
    parser.add_argument('--loader',type=Path,required=True)
    parser.add_argument('--sim-bounds-compiler',type=Path)
    parser.add_argument('--module',type=Path)
    parser.add_argument('--results',type=Path)
    parser.add_argument('--run',nargs=argparse.REMAINDER)
    args=parser.parse_args()
    if args.run is not None:
        if not args.run:
            parser.error('--run requires an application command')
        sys.exit(run_application(args))
    serve(args)

if __name__ == '__main__':
    if sys.argv[1:2] == ['generate-post']:
        generate_post(sys.argv[2:])
    else:
        main()
