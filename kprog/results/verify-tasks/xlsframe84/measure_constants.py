from pathlib import Path
import sys,json,time
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xlsframe84/kprog')
import verifier_shaping as v
r=Path('/workspaces/kprog-raw/xlsframe84');scratch=Path('/var/tmp/kprog-tmp/xlsframe84')
d=(scratch/'pre-color-1.mir').read_text()
t=time.monotonic();out,changes=v.rematerialize_frame_constants(d)
(r/'reaching-constants.json').write_text(json.dumps(changes,indent=2)+'\n')
(scratch/'constant-frame.mir').write_text(out)
clique=set(json.loads(Path('/workspaces/kprog-raw/xlsframe83/graph-analysis.json').read_text())['clique_slots'])
slots={c['slot'] for c in changes};print(json.dumps(dict(seconds=time.monotonic()-t,reloads=sum(c.get('kind') != 'dead_store' for c in changes),dead_stores=sum(c.get('kind') == 'dead_store' for c in changes),slots=len(slots),clique_slots=sorted(clique&slots))),flush=True)
