"""Carry the common cache fix through existing ARM build/image/root/check recipes."""
from pathlib import Path
import datetime
import json
import os
import resource
import subprocess
import sys
import traceback

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
RECIPES = ROOT / 'kprog/results/native-local-data-20261128'
OUT = HERE / 'arm-map-ops'
PRESERVATION = 'kprog/results/loader-phase-diagnostics-20261129/arm-root-before-map-ops/preservation.json'
REVISION = 'b908a447fff5038073bfd28d4b2efdc9cfddee8a'


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def main():
    os.sched_setaffinity(0, {16, 18})
    resource.setrlimit(resource.RLIMIT_AS, (48 * 1024**3, 48 * 1024**3))
    labels = {name: 'arm-map-ops-' + name + '-20261129' for name in ('components', 'image', 'root', 'check')}
    controllers = {name: str((RECIPES / label / 'controller.json').relative_to(ROOT)) for name, label in labels.items()}
    commands = [
        ('components', ['python3', str(RECIPES / 'rebuild_arm_components.py'), labels['components']]),
        ('image', ['python3', str(RECIPES / 'refresh_arm_image.py'), labels['image']]),
        ('root', ['python3', str(RECIPES / 'activate_arm_root.py'), labels['root'],
                  controllers['image'], PRESERVATION, REVISION]),
        ('check', ['python3', str(RECIPES / 'check_arm_apps.py'), labels['check'], controllers['root']]),
    ]
    if sys.argv[1:] == ['--dry-run']:
        for _, command in commands:
            if not Path(command[1]).is_file():
                raise FileNotFoundError(command[1])
        print(json.dumps(dict(commands=commands, controllers=controllers,
                              preservation_revision=REVISION, preservation=PRESERVATION)))
        return
    if sys.argv[1:]:
        raise ValueError(sys.argv[1:])
    OUT.mkdir()
    state = dict(pid=os.getpid(), started_utc=now(), status='running', phases=[],
        source_revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        preservation_revision=REVISION, fix='350a52e23 common ordinary map-operation symbol cache',
        order='todo0 2026-11-28T15:52Z item5 + coordinator17:17Z common native-path defect hunt',
        scope='Existing canonical ARM products/image/root, then frozen default six-app TCG check. CPU16/18,48GiB/jobs2; check places guest16-19. No kernel/P/compiler-flag/benchmark changes.')

    def save():
        (OUT / 'controller.json').write_text(json.dumps(state, indent=2) + '\n')

    def cleanup(name):
        path = ROOT / controllers[name]
        if name not in ('image', 'root') or not path.exists():
            return
        child = json.loads(path.read_text())
        detail = None
        if name == 'image' and child.get('status') == 'complete' and child['old_arm_image'] != child['new_arm_image']:
            detail = ('ARM image ' + child['old_arm_image'] + ' replaced by ' + child['new_arm_image']
                      + '; old image retired by existing recipe (' + child.get('old_image_retirement', 'see retirement log') + ')')
        elif name == 'root' and child.get('old_root_retired_utc'):
            detail = ('sole ARM root retired at ' + child['old_root_retired_utc']
                      + ' after rechecking published raw preservation ' + REVISION + '; no second base')
        if detail:
            with (ROOT / 'kprog/docs/cleanup-log.md').open('a') as stream:
                stream.write('- LANE PERF ' + now() + ': map-op cache refresh: ' + detail
                             + '. Raw records kept; controller ' + controllers[name] + '.\n')

    try:
        save()
        for name, command in commands:
            row = dict(name=name, command=command, controller=controllers[name], started_utc=now(),
                       log=str(OUT / (name + '.log')))
            state['phases'].append(row)
            state['phase'] = name
            save()
            with Path(row['log']).open('xb') as stream:
                proc = subprocess.run(command, cwd=ROOT, stdin=subprocess.DEVNULL,
                                      stdout=stream, stderr=subprocess.STDOUT)
            row.update(returncode=proc.returncode, ended_utc=now())
            save()
            cleanup(name)
            proc.check_returncode()
        state.update(status='complete', phase='finished')
    except Exception:
        state.update(status='failed', exception=traceback.format_exc())
        raise
    finally:
        state['ended_utc'] = now()
        save()


if __name__ == '__main__':
    main()
