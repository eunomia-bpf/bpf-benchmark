"""Package the completed symbol-cache fix using the existing runtime recipes."""
from pathlib import Path
import argparse
import datetime
import json
import os
import subprocess
import traceback

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
ARM = HERE.parent / 'native-local-data-20261128'
X86 = HERE.parent / 'core-header-route-20261128'
PREFIX = 'cache-publication-20261129'
PRESERVATION = 'kprog/results/loader-phase-diagnostics-20261129/arm-root-before-cache-publication/preservation.json'


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('arch', choices=['x86', 'arm64'])
    parser.add_argument('--preservation-revision')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    if args.arch == 'arm64' and not args.preservation_revision:
        parser.error('arm64 requires the published old-root preservation revision')
    os.sched_setaffinity(0, {16, 18})
    out = HERE / (args.arch + '-' + PREFIX)
    review_path = out / 'image-review.json'
    if args.arch == 'x86':
        image_name, check_name = 'image-x86-' + PREFIX, 'x86-check-' + PREFIX
        image_controller = X86 / (image_name + '-controller.json')
        commands = [('image', ['python3', str(X86 / 'refresh_x86.py'), image_name]),
                    ('check', ['python3', str(X86 / 'check_x86.py'), check_name, '--verbose', str(review_path)])]
    else:
        labels = {name: 'arm-' + PREFIX + '-' + name for name in ('components', 'image', 'root', 'check')}
        image_controller = ARM / labels['image'] / 'controller.json'
        root_controller = ARM / labels['root'] / 'controller.json'
        commands = [
            ('components', ['python3', str(ARM / 'rebuild_arm_components.py'), labels['components']]),
            ('image', ['python3', str(ARM / 'refresh_arm_image.py'), labels['image']]),
            ('root', ['python3', str(ARM / 'activate_arm_root.py'), labels['root'],
                      str(image_controller.relative_to(ROOT)), PRESERVATION, args.preservation_revision]),
            ('check', ['python3', str(ARM / 'check_arm_apps.py'), labels['check'], str(root_controller.relative_to(ROOT))]),
        ]
    if args.dry_run:
        for _, command in commands:
            if not Path(command[1]).is_file():
                raise FileNotFoundError(command[1])
        print(json.dumps(dict(arch=args.arch, commands=commands, output=str(out))))
        return
    out.mkdir()
    state = dict(pid=os.getpid(), started_utc=now(), status='running', arch=args.arch, phases=[],
        source_revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        fix='0b73fa47f complete ordinary-loader symbol-cache publication',
        order='todo0 2026-11-28T15:52Z; coordinator2026-11-29T17:17Z common native-path bug fixes',
        scope='Existing component/image/root recipes followed by frozen default functional check. CPU16/18; checks16-19. Child recipes own existing locks and memory policy. Kernel/P/flags/framework retained.')

    def save():
        (out / 'controller.json').write_text(json.dumps(state, indent=2) + '\n')

    try:
        save()
        for phase, command in commands:
            row = dict(phase=phase, command=command, started_utc=now(), log=str(out / (phase + '.log')))
            state['phase'] = phase
            state['phases'].append(row)
            save()
            with Path(row['log']).open('xb') as stream:
                proc = subprocess.run(command, cwd=ROOT, stdin=subprocess.DEVNULL,
                                      stdout=stream, stderr=subprocess.STDOUT)
            row.update(returncode=proc.returncode, ended_utc=now())
            save()
            proc.check_returncode()
            if phase == 'image':
                image = json.loads(image_controller.read_text())
                if args.arch == 'x86':
                    review_path.write_text(json.dumps(dict(image=image['new_image'], source_controller=str(image_controller),
                        all_commands_passed=all(r['returncode'] == 0 for r in image['commands']),
                        all_payload_bytes_equal=all(r['all_payload_bytes_equal'] for r in image['payload'])), indent=2) + '\n')
                old, new = ((image['old_image'], image['new_image']) if args.arch == 'x86'
                            else (image['old_arm_image'], image['new_arm_image']))
                if old != new:
                    with (ROOT / 'kprog/docs/cleanup-log.md').open('a') as stream:
                        stream.write('- LANE PERF ' + now() + ': cache-publication fix: sole ' + args.arch
                                     + ' image ' + old + ' replaced by ' + new + '; prior image retired by existing recipe. Raw data retained. Controller '
                                     + str(image_controller.relative_to(ROOT)) + '.\n')
            if phase == 'root':
                root = json.loads(root_controller.read_text())
                with (ROOT / 'kprog/docs/cleanup-log.md').open('a') as stream:
                    stream.write('- LANE PERF ' + now() + ': sole ARM root retired at ' + root['old_root_retired_utc']
                                 + ' after published preservation ' + args.preservation_revision
                                 + ' was rechecked; existing recipe activated refreshed root. Raw data retained.\n')
        state.update(status='complete', phase='finished')
    except Exception:
        state.update(status='failed', exception=traceback.format_exc())
        raise
    finally:
        state['ended_utc'] = now()
        save()


if __name__ == '__main__':
    main()
