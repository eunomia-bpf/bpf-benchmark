from pathlib import Path
import subprocess, time, tarfile, json, hashlib

D = Path('/home/yunwei37/kprog-verify/aframe68')
W = Path('/home/yunwei37/kprog-arm64')
WS = D / 'ws'
WS.mkdir(exist_ok=True)
Q = D / 'queue'
Q.mkdir(exist_ok=True)
L = D / 'guest-recovery.log'

def unpack(p):
    with tarfile.open(p) as t:
        for m in t.getmembers():
            if not m.isfile() or m.name.startswith('/') or '..' in Path(m.name).parts:
                raise ValueError(m.name)
            f = WS / m.name
            if f.exists() and f.read_bytes() != t.extractfile(m).read():
                raise ValueError('changed existing input: ' + str(f))
            if not f.exists():
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_bytes(t.extractfile(m).read())
                f.chmod(m.mode)

while not list(Q.glob('batch-[0-9][0-9][0-9].tar.gz')):
    if (D / 'finish').exists():
        raise RuntimeError('finished without input')
    time.sleep(2)

args = ['sudo','-n','docker','run','-i','--rm','--name','kprog-arm64-verify-aframe68','--device','/dev/kvm','-v',str(W)+':'+str(W)+':ro','-v',str(D)+':'+str(D),'kprog-qemu-arm64:24.04','qemu-system-aarch64','-M','virt','-accel','kvm','-cpu','host','-smp','2','-m','16G','-nographic','-monitor','none','-no-reboot','-kernel',str(W/'Image'),'-fsdev','local,id=rootfs,path='+str(W/'root')+',security_model=none,multidevs=remap,readonly=on','-device','virtio-9p-device,fsdev=rootfs,mount_tag=/dev/root','-fsdev','local,id=ws,path='+str(WS)+',security_model=none,multidevs=remap','-device','virtio-9p-device,fsdev=ws,mount_tag=ws','-append','console=ttyAMA0 root=/dev/root rootfstype=9p rootflags=trans=virtio,version=9p2000.L,access=any ro init=/bin/sh loglevel=4 panic=30 oops=panic raid=noautodetect']
identity = {'host':subprocess.check_output(['hostname']).decode().strip(), 'image_sha256':hashlib.sha256((W/'Image').read_bytes()).hexdigest(), 'native_link_sha256':hashlib.sha256((W/'root/usr/local/bin/native-link').read_bytes()).hexdigest()}
(D/'spark-identity.json').write_text(json.dumps(identity, indent=2)+'\n')
done = json.loads((D/'completed.json').read_text()) if (D/'completed.json').exists() else []
with L.open('wb') as log:
    p = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=log, stderr=subprocess.STDOUT)
    (D/'guest.pid').write_text(str(p.pid))
    while b'job control turned off' not in L.read_bytes():
        if p.poll() is not None:
            raise RuntimeError('boot '+str(p.returncode))
        time.sleep(1)
    init = 'mount -t proc proc /proc; mount -t sysfs sysfs /sys; mount -t tmpfs tmpfs /run; mount -t tmpfs tmpfs /tmp; mount -t tmpfs tmpfs /var/tmp; mount -t 9p -o trans=virtio,version=9p2000.L,access=any ws /workspaces; ulimit -l unlimited; insmod /artifacts/kinsn/bpf_arm64_native_lab.ko; export HOME=/root PYTHONDONTWRITEBYTECODE=1 ARCH=arm64 VERIFY_B=/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b; uname -r\n'
    p.stdin.write(init.encode()); p.stdin.flush()
    while True:
        if p.poll() is not None:
            raise RuntimeError('guest exit '+str(p.returncode))
        pending = [f for f in sorted(Q.glob('batch-[0-9][0-9][0-9].tar.gz')) if f.stem not in done]
        if not pending:
            if (D/'finish').exists():
                break
            time.sleep(2)
            continue
        pack = pending[0]
        unpack(pack)
        batch = pack.name[:-7]
        target = '/workspaces/kprog-raw/aframe68/load/'
        cmd = 'python3 -I '+target+'verify-guest.py '+target+batch+'.tsv /workspaces '+target+'verdicts-'+batch+' 1 /workspaces/kprog-raw/verify-arm64-20261202/inner < /dev/null; echo $? > '+target+batch+'.done\n'
        # Each row can come from either generation source; the matching B lives at its recorded original path.
        # The guest tool expects a single generation parent, supplied by the pack's symlink-free normalized files.
        cmd = cmd.replace(batch+'.tsv /workspaces ', batch+'.tsv '+target+'gen-'+batch+' ')
        p.stdin.write(cmd.encode()); p.stdin.flush()
        mark = WS/'kprog-raw/aframe68/load'/(batch+'.done')
        while not mark.exists():
            if p.poll() is not None:
                raise RuntimeError('load exit '+str(p.returncode))
            time.sleep(1)
        if mark.read_text().strip() != '0':
            raise RuntimeError('load failed: '+batch)
        done.append(pack.stem)
        (D/'completed.json').write_text(json.dumps(done)+'\n')
        with tarfile.open(D/(batch+'-result.tar.gz.tmp'), 'w:gz') as t:
            for f in sorted((WS/'kprog-raw/aframe68/load'/('verdicts-'+batch)).iterdir()):
                t.add(f, arcname=f.name, recursive=False)
            for f in [L,D/'spark-identity.json']:
                t.add(f, arcname=f.name, recursive=False)
        (D/(batch+'-result.tar.gz.tmp')).rename(D/(batch+'-result.tar.gz'))
        print(batch+' completed', flush=True)
    p.stdin.write(b'echo 1 > /proc/sys/kernel/sysrq; echo o > /proc/sysrq-trigger\n'); p.stdin.flush()
    rc = p.wait()
    if rc:
        raise RuntimeError('shutdown '+str(rc))
(D/'driver.rc').write_text('0\n')
