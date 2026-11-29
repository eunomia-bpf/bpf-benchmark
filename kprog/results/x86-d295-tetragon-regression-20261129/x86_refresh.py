"""Run the authorized x86 bounds/branch image and frozen check batch."""
from pathlib import Path
import datetime
import json
import os
import subprocess
import traceback

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
RECIPES = ROOT/'kprog/results/core-header-route-20261128'
OUT = HERE/'x86-tail-bounds-branches'


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def main():
    os.sched_setaffinity(0,{16,18})
    # The image child owns its existing48GiB compilation limit. The frozen
    # x86 check owns a64GiB guest; inherit its existing address-space policy.
    OUT.mkdir()
    image_name = 'image-x86-tail-bounds-branches-20261129'
    check_name = 'x86-check-tail-bounds-branches-20261129'
    state = dict(pid=os.getpid(),started_utc=now(),status='running',phases=[],
        source_revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        authorization='Coordinator16:17Z x86 bounds/branch refresh after explicit16:44Z same-image repeat end.',
        scope='Existing canonical x86 refresh then frozen sixapp check, after imageEX is available. Resource ordering only; the ARM app result is reported separately. Image child CPU16/18/48GiB/jobs2; check CPU16-19/8vCPU/64G/1x10s defaults. No new kernel/P/compiler flag or benchmark setting.')
    def save():
        (OUT/'controller.json').write_text(json.dumps(state,indent=2)+'\n')
    def run(name,command,controller):
        row = dict(name=name,command=command,controller=str(controller),started_utc=now(),log=str(OUT/(name+'.log')))
        state['phases'].append(row);state['phase']=name;save()
        with Path(row['log']).open('xb') as stream:
            result = subprocess.run(command,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=stream,stderr=subprocess.STDOUT)
        row.update(returncode=result.returncode,ended_utc=now());save();result.check_returncode()
    try:
        save()
        image_controller = RECIPES/(image_name+'-controller.json')
        run('image',['python3',str(RECIPES/'refresh_x86.py'),image_name],image_controller)
        image = json.loads(image_controller.read_text())
        review = dict(image=image['new_image'],source_controller=str(image_controller),
            all_commands_passed=all(r['returncode']==0 for r in image['commands']),
            all_payload_bytes_equal=all(r['all_payload_bytes_equal'] for r in image['payload']),
            scope='Existing image recipe outcomes supplied to its existing frozen check reader; guest behavior not yet established.')
        review_path = OUT/'image-review.json'
        review_path.write_text(json.dumps(review,indent=2)+'\n')
        run('check',['python3',str(RECIPES/'check_x86.py'),check_name,'--verbose',str(review_path)],
            RECIPES/(check_name+'-controller.json'))
        state.update(status='complete',phase='finished')
    except Exception:
        state.update(status='failed',exception=traceback.format_exc())
        raise
    finally:
        state['ended_utc']=now();save()


if __name__ == '__main__':
    main()
