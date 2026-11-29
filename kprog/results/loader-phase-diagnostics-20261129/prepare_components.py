"""Dry-run the canonical runtime component targets, retaining every product."""
from pathlib import Path
import datetime
import fcntl
import json
import os
import subprocess

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent


def main():
    os.sched_setaffinity(0, {16, 18})
    products = [ROOT / p for p in (
        'kprog/x86/native_lab/native_link/target/release/native-link',
        'kprog/x86/native_lab/native_link/target/aarch64-unknown-linux-gnu/release/native-link',
        'runner/build-llvmbpf/native_loader/libnative_loader.so',
        'runner/build-arm64-llvmbpf/native_loader/libnative_loader.so',
        'kprog/libnativeloader/build/libnative_loader.so')]
    original = {p: p.read_bytes() for p in products}
    release = products[1].parent
    matching = []
    for path in (release / '.fingerprint').glob('native-link-*/bin-native-link.json'):
        suffix = path.parent.name.removeprefix('native-link-')
        binary = release / 'deps' / ('native_link-'+suffix)
        if binary.is_file() and binary.read_bytes() == original[products[1]]:
            matching.append(dict(metadata=str(path), rustflags=json.loads(path.read_text())['rustflags']))
    if len(matching) != 1:
        raise ValueError(('Canonical ARM binary metadata matches', matching))
    arm_environment = dict(CARGO_TARGET_AARCH64_UNKNOWN_LINUX_GNU_LINKER='aarch64-linux-gnu-gcc',
        CARGO_TARGET_AARCH64_UNKNOWN_LINUX_GNU_RUSTFLAGS=' '.join(matching[0]['rustflags']))
    recipes = []
    for arch, build in [('x86', 'runner/build-llvmbpf'), ('arm64', 'runner/build-arm64-llvmbpf')]:
        command = ['make', '-C', str(ROOT / build / Path('native_loader')),
                   'native_loader_shared/fast', '-j1']
        recipes.append((arch+'-runtime-loader', command))
    for arch, target in [('host', 'native-link-build'), ('arm64', 'native-link-arm-build')]:
        recipes.append((arch+'-native-link', ['make', '-C',
            str(ROOT / 'kprog/results/arm64-common-flags-20261126'), target]))
    report = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        scope='Existing component Make targets with -n; runtime loaders distinguished from verified-loader alias. Image/build execution remains pending coordinator release.',
        commands=[], arm_binary_metadata_match=matching[0])
    with open('/workspaces/.agent-state/kprog-lanes/locks/image', 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
        for label, command in recipes:
            environment = arm_environment if label == 'arm64-native-link' else {}
            with (HERE / f'prepare-v2-{label}.stdout').open('w') as out, (HERE / f'prepare-v2-{label}.stderr').open('w') as err:
                result = subprocess.run([*command, '-n'], cwd=ROOT, stdout=out, stderr=err,
                                        env=dict(os.environ, **environment))
            report['commands'].append(dict(label=label, dry_run=[*command, '-n'],
                build_command=command, build_environment=environment, returncode=result.returncode))
            result.check_returncode()
    report['products'] = [dict(path=str(p), resolved_path=str(p.resolve()), bytes=len(before),
        byte_equal_after=p.read_bytes() == before) for p, before in original.items()]
    report['arm_build_environment_source'] = 'kprog/results/native-local-data-20261128/rebuild_arm_components.py: explicit existing cross-linker/sysroot flags'
    report['next_image_recipes'] = [
        'kprog/results/core-header-route-20261128/refresh_x86.py',
        'kprog/results/native-local-data-20261128/rebuild_arm_components.py',
        'kprog/results/native-local-data-20261128/refresh_arm_image.py',
        'kprog/results/native-local-data-20261128/activate_arm_root.py']
    report['capture_scope'] = 'Existing loader timing ENV must reach the real application process. ARM qemu-init inherits init environment but the frozen entry hardcodes its command line; capture wiring belongs to C and the coordinator.'
    (HERE / 'component-preparation-v2.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
