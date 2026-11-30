"""Update the one ARM verification root/image in place, retaining its raw data."""
import fcntl
import filecmp
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import traceback
import elftools
ROOT = Path('/workspaces/repository')
BASE = Path('/workspaces/.agent-state/kprog-ck')
HERE = ROOT / 'kprog/results/arm64-offstack-20261130'
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('/workspaces/kprog-raw/perf/arm64-offstack-20261130/runtime')
QROOT = ROOT / '.cache/qemu-arm64-root'
OUT.mkdir(parents=True, exist_ok=False)
record = dict(pid=os.getpid(), phase='image-lock', status=None,
    scope='Verification loader/root/image only. Reuse native P, compiler flags and app artifacts; preserve root records in place. Spark KVM execution follows separately.')
def save():
    (OUT / 'controller.json').write_text(json.dumps(record, indent=2)+'\n')
def run(name, command):
    record['phase'] = name
    record.setdefault('commands', []).append(command)
    save()
    with (OUT / (name+'.log')).open('w') as log:
        subprocess.run(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, check=True)
def copy(source, relative):
    destination = QROOT / relative
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)
    if not filecmp.cmp(source, destination, shallow=False):
        raise RuntimeError('Runtime payload copy differs: '+str(relative))
    record.setdefault('payloads', []).append(dict(source=str(source), path=relative, bytes=source.stat().st_size))
try:
    save()
    with Path('/workspaces/.agent-state/kprog-lanes/locks/image-arm64').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        record['source_commit'] = subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
        run('loader-build', ['make','-f',str(HERE/'Makefile'),'loader-build'])
        record['phase'] = 'root-update'
        paths = set()
        for pattern in ['kprog/*.py','kprog/arm64/*.py','kprog/arm64/*.h','kprog/arm64/micro-prog/*.py',
                        'kprog/x86/micro-prog/*.py','kprog/formal/generated/*.h','kprog/formal/c/*.h',
                        'vendor/libbpf/src/*.h','vendor/libbpf/include/**/*.h']:
            paths.update(p for p in ROOT.glob(pattern) if p.is_file())
        paths.update(ROOT/p for p in ['kprog/arm64/arm64_sim.h','kprog/arm64/arm64_sim_local_bpf.h',
            'kprog/helper_abi.py','kprog/test/verified_corpus.py','kprog/test/run_checked_otel.sh',
            'kprog/stock-path/bin/clang','kprog/stock-path/include/stock_native_input.h',
            'kinsn/module/include/native_lab_input.h',
            'kprog/results/arm64-offstack-20261130/spark-verify.sh'])
        for path in sorted(paths):
            copy(path, str(path.relative_to(Path('/'))))
        dirty = subprocess.check_output(['git','diff','--name-only','--',
            *(str(p.relative_to(ROOT)) for p in sorted(paths))], cwd=ROOT, text=True)
        record['runtime_source_working_changes'] = dirty.splitlines()
        (OUT/'runtime-source-working.patch').write_bytes(subprocess.check_output(
            ['git','diff','--',*(str(p.relative_to(ROOT)) for p in sorted(paths))],cwd=ROOT))
        arm_build = ROOT/'runner/build-arm64-llvmbpf/native_loader'
        for name in ['trusted-native-loader','trusted-service-client','libnative_loader.so']:
            copy(arm_build/name, str((arm_build/name).relative_to(Path('/'))))
        linker = ROOT/'kprog/x86/native_lab/native_link/target/aarch64-unknown-linux-gnu/release/native-link'
        copy(linker, str(linker.relative_to(Path('/'))))
        module = BASE/'verified-module/arm64/bpf_arm64_native_lab.ko'
        copy(module, str(module.relative_to(Path('/'))))
        package = Path(elftools.__file__).parent
        for path in sorted(package.rglob('*.py')):
            copy(path, 'usr/lib/python3/dist-packages/elftools/'+str(path.relative_to(package)))
        copy(HERE/'qemu-verify-init', 'qemu-verify-init')
        obsolete = QROOT / 'workspaces/repository/kprog/results/arm64-offstack-20261130/Spark.mk'
        if obsolete.exists():
            obsolete.unlink()
            with (ROOT/'kprog/docs/cleanup-log.md').open('a') as log:
                log.write('\n- '+subprocess.check_output(['date','-u','+%FT%TZ'],text=True).strip()+
                    ' PERF: removed obsolete make-based Spark entry '+str(obsolete)+
                    '; replaced by plain-sh spark-verify.sh, root raw records retained.\n')
        (OUT/'payloads.txt').write_text(''.join(row['path']+'\n' for row in record['payloads']))
        save()
        previous_image = subprocess.check_output(['docker','image','inspect','--format','{{.Id}}',
            'bpf-benchmark/runner-runtime:arm64'],text=True).strip()
        # COPY-only image assembly executes the existing ARM binaries only on Spark.
        run('image-build', ['docker','buildx','build','--platform','linux/arm64','--network','none',
            '--load','--build-context','verifyroot='+str(QROOT),'-f',str(HERE/'Runtime.Dockerfile'),
            '-t','bpf-benchmark/runner-runtime:arm64',str(QROOT)])
        export = Path('/var/tmp/kprog-tmp/perf/arm64-runner-runtime.image.tar')
        export.parent.mkdir(parents=True, exist_ok=True)
        canonical = ROOT/'.cache/container-images/arm64-runner-runtime.image.tar'
        previous = dict(path=str(canonical), bytes=canonical.stat().st_size)
        run('image-export', ['docker','save','-o',str(export),
            'bpf-benchmark/runner-runtime:arm64'])
        canonical.unlink()
        canonical.symlink_to(export)
        record['image_export'] = dict(path=str(export), canonical=str(canonical), bytes=export.stat().st_size,
            sha256=subprocess.check_output(['sha256sum',str(export)],text=True).split()[0])
        with (ROOT/'kprog/docs/cleanup-log.md').open('a') as log:
            log.write('\n- '+subprocess.check_output(['date','-u','+%FT%TZ'],text=True).strip()+
                ' PERF: replaced sole ARM image export '+str(previous)+' with scratch export '+str(export)+
                '; canonical path is a symlink. Prior root raw records stay in place; runtime receipt '+str(OUT)+'.\n')
        current_image = subprocess.check_output(['docker','image','inspect','--format','{{.Id}}',
            'bpf-benchmark/runner-runtime:arm64'],text=True).strip()
        record.update(previous_image=previous_image, image=current_image)
        if previous_image != current_image:
            inspection = subprocess.run(['docker','image','inspect',previous_image],
                capture_output=True, text=True)
            if inspection.returncode == 0:
                run('retire-image', ['docker','image','rm','--no-prune',previous_image])
            elif (inspection.returncode == 1 and inspection.stdout.strip() == '[]' and
                  inspection.stderr.strip() == 'Error response from daemon: No such image: '+previous_image):
                record['previous_image_already_absent'] = True
            else:
                inspection.check_returncode()
            with (ROOT/'kprog/docs/cleanup-log.md').open('a') as log:
                log.write('\n- '+subprocess.check_output(['date','-u','+%FT%TZ'],text=True).strip()+
                    ' PERF: '+('confirmed absence of prior ARM image ' if record.get('previous_image_already_absent') else 'retired prior ARM image ')+previous_image+' after replacement by '+current_image+
                    '; raw root records retained. Runtime receipt '+str(OUT)+'.\n')
        record.update(phase='ready-for-Spark-KVM',status=0)
except Exception:
    record.update(phase='failed',status=1,error=traceback.format_exc())
finally:
    save()
    (OUT/'exit-code').write_text(str(record['status'])+'\n')
    (OUT/'finished').write_text(subprocess.check_output(['date','-u','+%FT%TZ'],text=True))
raise SystemExit(record['status'])
