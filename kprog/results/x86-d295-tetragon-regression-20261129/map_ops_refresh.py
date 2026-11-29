"""Refresh the sole x86 image and run the existing frozen functional check."""
from pathlib import Path
import datetime
import json
import os
import subprocess
import sys
import traceback

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
RECIPES = ROOT / 'kprog/results/core-header-route-20261128'
OUT = HERE / 'x86-map-ops'
IMAGE_NAME = 'image-x86-map-ops-20261129'
CHECK_NAME = 'x86-check-map-ops-20261129'


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def main():
    os.sched_setaffinity(0, {16, 18})
    image_controller = RECIPES / (IMAGE_NAME + '-controller.json')
    review_path = OUT / 'image-review.json'
    commands = [
        ['python3', str(RECIPES / 'refresh_x86.py'), IMAGE_NAME],
        ['python3', str(RECIPES / 'check_x86.py'), CHECK_NAME, '--verbose', str(review_path)],
    ]
    if sys.argv[1:] == ['--dry-run']:
        for path in [RECIPES / 'refresh_x86.py', RECIPES / 'check_x86.py']:
            if not path.is_file():
                raise FileNotFoundError(path)
        print(json.dumps(dict(commands=commands, scope='Existing imageEX/build-cEX rebuild; existing imageSH/batchEX six-app check on16-19. No benchmark overrides.')))
        return
    if len(sys.argv) != 1:
        raise ValueError(sys.argv[1:])
    OUT.mkdir()
    state = dict(pid=os.getpid(), started_utc=now(), status='running', phases=[],
        source_revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        order='todo0 2026-11-28T15:52Z block + coordinator17:17Z common-native-path bug fix',
        fix='350a52e23 ordinary map-operation symbol cache; no kernel/P/flags/framework/app changes',
        scope='Sole x86 image replacement using existing recipe, then frozen default six-app functional check. Image child48GiB/jobs2; check retains its64GiB/8vCPU/1x10s defaults, host16-19. No timing lock or official timing.')

    def save():
        (OUT / 'controller.json').write_text(json.dumps(state, indent=2) + '\n')

    def run(phase, command, controller):
        row = dict(phase=phase, command=command, controller=str(controller), started_utc=now(),
                   log=str(OUT / (phase + '.log')))
        state['phases'].append(row)
        state['phase'] = phase
        save()
        with Path(row['log']).open('xb') as stream:
            proc = subprocess.run(command, cwd=ROOT, stdin=subprocess.DEVNULL,
                                  stdout=stream, stderr=subprocess.STDOUT)
        row.update(returncode=proc.returncode, ended_utc=now())
        save()
        proc.check_returncode()

    try:
        save()
        run('image', commands[0], image_controller)
        image = json.loads(image_controller.read_text())
        review = dict(image=image['new_image'], source_controller=str(image_controller),
            all_commands_passed=all(r['returncode'] == 0 for r in image['commands']),
            all_payload_bytes_equal=all(r['all_payload_bytes_equal'] for r in image['payload']),
            scope='Existing image recipe results; guest correctness and equal work not yet established.')
        review_path.write_text(json.dumps(review, indent=2) + '\n')
        if image['old_image'] != image['new_image']:
            line = ('- LANE PERF ' + now() + ': map-op cache refresh replaced sole x86 image '
                    + image['old_image'] + ' with ' + image['new_image']
                    + '; existing recipe retired the old build image ('
                    + image.get('old_image_retirement', 'see old-image-retirement.log')
                    + ') and removed inspection container; raw run data retained. Controller '
                    + str(image_controller.relative_to(ROOT)) + '.\n')
            with (ROOT / 'kprog/docs/cleanup-log.md').open('a') as stream:
                stream.write(line)
        run('check', commands[1], RECIPES / (CHECK_NAME + '-controller.json'))
        state.update(status='complete', phase='finished')
    except Exception:
        state.update(status='failed', exception=traceback.format_exc())
        raise
    finally:
        state['ended_utc'] = now()
        save()


if __name__ == '__main__':
    main()
