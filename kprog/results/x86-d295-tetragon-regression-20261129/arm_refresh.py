"""Run the authorized ARM image/root/check sequence with existing recipes."""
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
RECIPES = ROOT/'kprog/results/native-local-data-20261128'
OUT = HERE/'arm-join-tail-refresh'


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: arm_refresh.py PRESERVATION_REVISION')
    os.sched_setaffinity(0, {16, 18})
    resource.setrlimit(resource.RLIMIT_AS, (48*1024**3, 48*1024**3))
    OUT.mkdir()
    image = 'arm-join-tail-image-20261129'
    root = 'arm-join-tail-root-20261129'
    check = 'arm-join-tail-check-20261129'
    image_controller = str((RECIPES/image/'controller.json').relative_to(ROOT))
    root_controller = str((RECIPES/root/'controller.json').relative_to(ROOT))
    preservation = 'kprog/results/loader-phase-diagnostics-20261129/arm-root-before-join-tail/preservation.json'
    state = dict(pid=os.getpid(), started_utc=now(), status='running', phases=[],
        source_revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        preservation_revision=sys.argv[1],
        scope='Coordinator15:48Z authorized ARM join/tail refresh. Existing image/root/check recipes in sequence; their resource locks and frozen check defaults retained. CPU16/18,48GiB; check recipe places guest16-19. No new build tree, benchmark setting, kernel, P or compiler flag.')
    def save():
        (OUT/'controller.json').write_text(json.dumps(state,indent=2)+'\n')
    commands = [
        ('image', ['python3',str(RECIPES/'refresh_arm_image.py'),image], image_controller),
        ('root', ['python3',str(RECIPES/'activate_arm_root.py'),root,image_controller,preservation,sys.argv[1]], root_controller),
        ('check', ['python3',str(RECIPES/'check_arm_apps.py'),check,root_controller],
         str((RECIPES/check/'controller.json').relative_to(ROOT))),
    ]
    try:
        save()
        for name, command, controller in commands:
            row = dict(name=name, command=command, started_utc=now(), controller=controller,
                       log=str(OUT/(name+'.log')))
            state['phases'].append(row); state['phase']=name; save()
            with Path(row['log']).open('xb') as stream:
                result = subprocess.run(command,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=stream,stderr=subprocess.STDOUT)
            row.update(returncode=result.returncode,ended_utc=now()); save()
            result.check_returncode()
        state.update(status='complete',phase='finished')
    except Exception:
        state.update(status='failed',exception=traceback.format_exc())
        raise
    finally:
        state['ended_utc']=now(); save()


if __name__ == '__main__':
    main()
