#!/usr/bin/env python3
"""Rebuild the ARM runtime image from the persistent root after a Pod restart.

Image records outside the replaced component set come from the e91d57c92f0b
manifest and the persistent root; loader, native-link, service bundle and the
119 native P files are built from the current checkout and replace the old ones.
No guest, no emitted P and no timing run. Usage: build_root_from_master.py OUT
"""
from datetime import datetime, timezone
import fcntl, gzip, hashlib, io, json, os, shutil, subprocess, sys, tarfile, traceback
from pathlib import Path
from elftools.elf.elffile import ELFFile
ROOT=Path('/workspaces/repository');QROOT=ROOT/'.cache/qemu-arm64-root'
STAGE=ROOT/'vendor/build/native-bpf/arm64/stage';BUNDLE=STAGE/'kprog-service'
LIBRARY=ROOT/'runner/build-arm64-llvmbpf/native_loader/libnative_loader.so'
LINKER=ROOT/'kprog/x86/native_lab/native_link/target/aarch64-unknown-linux-gnu/release/native-link'
RUNTIME_FILES={'usr/local/lib/bpfrejit/libnative_loader.so':LIBRARY,
 'workspaces/repository/runner/build-arm64-llvmbpf/native_loader/libnative_loader.so':LIBRARY,
 'usr/local/bin/native-link':LINKER,
 'workspaces/repository/kprog/x86/native_lab/native_link/target/aarch64-unknown-linux-gnu/release/native-link':LINKER}
NATIVE='artifacts/user/native-bpf/arm64';BUNDLE_PATH=NATIVE+'/kprog-service'
TAG='bpf-benchmark/runner-runtime:arm64'
PRIOR=Path('/workspaces/kprog-raw/arm64-cache-root-20261201T0250Z')
LOCK='/workspaces/.agent-state/kprog-lanes/locks/image-arm64'
OUT=Path(sys.argv[1]);OUT.mkdir(parents=True,exist_ok=False)
EXPORT=Path('/var/tmp/kprog-tmp/armroot/arm64-runner-runtime.image.tar')
record=dict(pid=os.getpid(),started=datetime.now(timezone.utc).isoformat(),status=None)
containers=[]
def sha(p):
    with Path(p).open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
def save():(OUT/'result.json').write_text(json.dumps(record,indent=2)+'\n')
def run(c,**k):return subprocess.check_output(c,text=True,stderr=subprocess.STDOUT,**k).strip()
def scoped(n):return n in RUNTIME_FILES or n==NATIVE or n.startswith(NATIVE+'/')
def producer():return {str(p.relative_to(STAGE)):sha(p) for p in STAGE.rglob('*') if p.is_file() and 'kprog-service' not in p.relative_to(STAGE).parts}
def entry(m,d):return [m.type.decode(),m.mode,m.uid,m.gid,m.linkname,m.size,hashlib.sha256(d).hexdigest() if d is not None else None]
def scan(container):
    p=subprocess.Popen(['docker','export',container],stdout=subprocess.PIPE);r={}
    with tarfile.open(fileobj=p.stdout,mode='r|') as s:
        for m in s:r[m.name.removeprefix('./').rstrip('/')]=entry(m,s.extractfile(m).read() if m.isfile() else None)
    p.stdout.close();assert p.wait()==0;return r
try:
    head=run(['git','rev-parse','HEAD']);record['source_commit']=head
    crate='kprog/x86/native_lab/native_link/'
    tracked=['kprog/libnativeloader','kprog/trusted_service.py','kprog/trusted_generation.py','kprog/arm64/trusted_specializer.py',crate+'Cargo.toml',crate+'Cargo.lock',crate+'src']
    assert subprocess.run(['git','diff','--quiet','HEAD','--',*tracked]).returncode==0,'loader/service/linker sources differ from HEAD'
    before=json.load(gzip.open(PRIOR/'before-image-files.json.gz','rt'))
    config=json.loads((PRIOR/'result.json').read_text())['original_config']
    with open(LOCK,'a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        sysroot=ROOT/'.cache/aarch64-sysroot';env=os.environ.copy()
        env['CARGO_TARGET_AARCH64_UNKNOWN_LINUX_GNU_LINKER']='aarch64-linux-gnu-gcc'
        env['CARGO_TARGET_AARCH64_UNKNOWN_LINUX_GNU_RUSTFLAGS']=(f'-C link-arg=--sysroot={sysroot} -C link-arg=-L{sysroot}/usr/lib/aarch64-linux-gnu -C link-arg=-Wl,-rpath-link={sysroot}/usr/lib/aarch64-linux-gnu')
        env['CARGO_BUILD_JOBS']='4'
        with (OUT/'native-link-build.log').open('w') as log:
            rc=subprocess.run(['cargo','build','--release','--target','aarch64-unknown-linux-gnu','--manifest-path',str(ROOT/crate/'Cargo.toml')],cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT).returncode
        assert rc==0,'native-link build failed'
        with LINKER.open('rb') as s:assert ELFFile(s)['e_machine']=='EM_AARCH64'
        assert subprocess.run(['qemu-aarch64-static','-L','/usr/aarch64-linux-gnu',str(LINKER),'--help'],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0
    with (OUT/'build.log').open('w') as log:
        rc=subprocess.run(['taskset','-c','16-19','make','-f','kprog/results/post-verdict-20261130/Makefile','build-arm64'],cwd=ROOT,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT).returncode
    assert rc==0,'loader/service component build failed'
    with open(LOCK,'a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        p_hashes=producer();assert len(p_hashes)==119
        with LIBRARY.open('rb') as s:assert ELFFile(s)['e_machine']=='EM_AARCH64'
        lib=LIBRARY.read_bytes()
        markers=['kprog-verdict ','kprog-verdict log open failed','b_stock_passed','b_from_cache','open post native proof','/opt/bpf-benchmark/native-bpf/arm64/kprog-service']
        present={m:m.encode() in lib for m in markers};assert all(present.values()),present
        names=json.loads((BUNDLE/'files.json').read_text());assert len(names)==len(set(names))
        pinned={}
        for row in subprocess.check_output(['git','ls-tree','-r','-z',head,'--',*names],cwd=ROOT).split(b'\0'):
            if not row:continue
            info,raw=row.split(b'\t',1)
            if info.split()[1]!=b'blob':continue
            n=raw.decode();data=subprocess.check_output(['git','show',head+':'+n],cwd=ROOT)
            (BUNDLE/n).write_bytes(data);pinned[n]=hashlib.sha256(data).hexdigest()
        # packet-bounds is compiled by the component recipe from the working tree; rebuild it from the committed source
        # so the delivered binary matches the pinned service sources whatever uncommitted edits sit in the tree.
        pb=Path('/var/tmp/kprog-tmp/armroot/pb');shutil.rmtree(pb,ignore_errors=True);pb.mkdir(parents=True)
        (pb/'kprog/x86').mkdir(parents=True);(pb/'kinsn').symlink_to(ROOT/'kinsn')  # the source includes ../../kinsn/...
        (pb/'kprog/x86/packet_bounds_ir.cpp').write_bytes(subprocess.check_output(['git','show',head+':kprog/x86/packet_bounds_ir.cpp'],cwd=ROOT))
        build_dir=ROOT/'runner/build-arm64-llvmbpf/native_loader'
        subprocess.check_call(['aarch64-linux-gnu-g++','-isystem','/usr/lib/llvm-18/include','-O3','-DNDEBUG','-std=gnu++20','-c',str(pb/'kprog/x86/packet_bounds_ir.cpp'),'-o',str(pb/'pb.o')])
        link=(build_dir/'CMakeFiles/native_loader_packet_bounds.dir/link.txt').read_text().strip()
        link=link.replace('CMakeFiles/native_loader_packet_bounds.dir/workspaces/repository/kprog/x86/packet_bounds_ir.cpp.o',str(pb/'pb.o')).replace('-o packet-bounds','-o '+str(pb/'packet-bounds'))
        subprocess.check_call(link,shell=True,cwd=build_dir)
        shutil.copyfile(pb/'packet-bounds',BUNDLE/'packet-bounds')
        assert 'packet-bounds' in names
        pkg=Path('/var/tmp/kprog-tmp/armroot/pkg');shutil.rmtree(pkg,ignore_errors=True);pkg.mkdir(parents=True)
        for n,src in RUNTIME_FILES.items():
            d=pkg/n;d.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,d)
        for n in p_hashes:
            d=pkg/NATIVE/n;d.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(STAGE/n,d)
        for n in names+['files.json']:
            d=pkg/BUNDLE_PATH/n;d.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(BUNDLE/n,d)
        patch=pkg.parent/'loader-service.tar'
        with tarfile.open(patch,'w') as t:
            for n in RUNTIME_FILES:t.add(pkg/n,arcname=n,recursive=False)
            t.add(pkg/NATIVE,arcname=NATIVE,recursive=True)
        repl={}
        with tarfile.open(patch) as s:
            for m in s:repl[m.name.rstrip('/')]=entry(m,s.extractfile(m).read() if m.isfile() else None)
        old_p={n[len(NATIVE)+1:]:v[6] for n,v in before.items() if n.startswith(NATIVE+'/') and not n.startswith(BUNDLE_PATH+'/') and v[0]=='0'}
        record['p_vs_e91']=dict(equal=sum(old_p.get(n)==h for n,h in p_hashes.items()),changed=sorted(n for n,h in p_hashes.items() if n in old_p and old_p[n]!=h),added=sorted(set(p_hashes)-set(old_p)),removed=sorted(set(old_p)-set(p_hashes)))
        subs={'etc/hosts':b''}
        for sfx in ('','_skb','_xdp'):
            subs['var/lib/cilium/bpf/include/bpf/features'+sfx+'.h']=(ROOT/'vendor/repos/cilium/bpf/include/bpf'/('features'+sfx+'.h')).read_bytes()
        expected={n:v for n,v in before.items() if not scoped(n)};expected.update(repl)
        for n,v in expected.items():
            if n in repl:continue
            path=QROOT/n
            if v[0]=='0':assert (hashlib.sha256(subs[n]).hexdigest() if n in subs else sha(path))==v[6],n
            elif v[0]=='2':assert os.readlink(path)==v[4],n
            elif v[0]=='5':assert path.is_dir(),n
            elif v[0]=='1':assert not scoped(v[4]) and sha(path)==sha(QROOT/v[4]),n
            else:raise ValueError(n)
        ch=[]
        for v in config.get('Env',[]):ch+=['--change','ENV '+v]
        for k in ('Cmd','Entrypoint'):
            if config.get(k) is not None:ch+=['--change',k.upper()+' '+json.dumps(config[k])]
        for k,d in (('WorkingDir','WORKDIR'),('User','USER')):
            if config.get(k):ch+=['--change',d+' '+config[k]]
        for k,v in config.get('Labels',{}).items():ch+=['--change','LABEL '+k+'='+json.dumps(v)]
        subprocess.run(['docker','rmi','-f',TAG],capture_output=True)
        with (OUT/'import.log').open('w') as log:
            imp=subprocess.Popen(['docker','import','--platform','linux/arm64',*ch,'-',TAG],stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT)
            with tarfile.open(fileobj=imp.stdin,mode='w|') as t:
                for n,v in sorted(expected.items(),key=lambda i:(i[1][0]=='1',i[0])):
                    if n in repl:continue
                    m=tarfile.TarInfo(n);m.type=v[0].encode();m.mode=v[1];m.uid=v[2];m.gid=v[3];m.linkname=v[4];m.size=v[5];m.mtime=int((QROOT/n).lstat().st_mtime)
                    if m.isfile():
                        if n in subs:t.addfile(m,io.BytesIO(subs[n]))
                        else:
                            with (QROOT/n).open('rb') as s:t.addfile(m,s)
                    else:t.addfile(m)
                with tarfile.open(patch) as s:
                    for m in s:t.addfile(m,s.extractfile(m) if m.isfile() else None)
            imp.stdin.close();assert imp.wait()==0,'docker import failed'
        cur=json.loads(run(['docker','image','inspect',TAG]))[0]
        assert cur['Architecture']=='arm64' and all(cur['Config'].get(k)==v for k,v in config.items())
        c=run(['docker','create','--platform','linux/arm64',cur['Id']]);containers.append(c)
        actual=scan(c);assert actual==expected,'image records differ: '+str([n for n in set(actual)|set(expected) if actual.get(n)!=expected.get(n)][:10])
        for n,src in RUNTIME_FILES.items():
            d=QROOT/n;tmp=d.with_name(d.name+'.refreshing');shutil.copy2(src,tmp);os.replace(tmp,d)
        for n,v in repl.items():
            if n.startswith(NATIVE+'/') and v[0]=='0':
                d=QROOT/n;d.parent.mkdir(parents=True,exist_ok=True);tmp=d.with_name(d.name+'.refreshing');shutil.copy2(pkg/n,tmp);os.replace(tmp,d)
        for n,v in repl.items():
            if v[0]=='0':assert sha(QROOT/n)==v[6],n
        EXPORT.parent.mkdir(parents=True,exist_ok=True)
        tmp=EXPORT.with_name(EXPORT.name+'.tmp')
        run(['docker','save','-o',str(tmp),TAG]);digest=sha(tmp);os.replace(tmp,EXPORT)
        record.update(status=0,image=cur['Id'],records=len(actual),replacement_records=len(repl),
            export=dict(path=str(EXPORT),bytes=EXPORT.stat().st_size,sha256=digest),
            loader=dict(bytes=LIBRARY.stat().st_size,sha256=sha(LIBRARY),markers=present),
            native_link=dict(bytes=LINKER.stat().st_size,sha256=sha(LINKER)),
            service_files=len(names),service_hashes=pinned,native_p_hashes=p_hashes)
except Exception:
    record.update(status=1,error=traceback.format_exc())
finally:
    for c in containers:subprocess.run(['docker','rm',c],capture_output=True)
    record['finished']=datetime.now(timezone.utc).isoformat();save();(OUT/'exit-code').write_text(str(record['status'])+'\n')
print(json.dumps({k:v for k,v in record.items() if k not in('native_p_hashes','service_hashes')},indent=1))
raise SystemExit(record['status'])
