from pathlib import Path
import json,re,runpy
R=Path('/workspaces/kprog-raw/atetframe281');d=runpy.run_path(str(R/'frame.py'))
summary=''.join(p.read_text() for p in R.glob('*.vlog.txt'));m=re.search(r'\tB(\d+)\t',summary)
out=dict(request='post-BZEDvA',source_commit=(R/'source-commit.txt').read_text().strip(),summary=summary.strip())
if m:
 item=d['access'](int(m[1]));src=item.get('source')
 p=Path('/var/tmp/kprog-tmp/atetframe281/source/mapped.c')
 if src and p.exists():
  lines=p.read_text().splitlines();prior=lines[:src['line']]
  item['native_label']=next((s.strip() for s in reversed(prior) if re.match(r'arm64_l_[0-9a-f]+:',s)),None)
 out['first_refusal']=item
(R/'candidate-instruction-evidence.json').write_text(json.dumps(out,indent=2)+'\n');print('Recorded candidate instruction mapping')
