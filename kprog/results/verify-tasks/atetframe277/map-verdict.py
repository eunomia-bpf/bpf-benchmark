from pathlib import Path
import json,re,runpy
R=Path('/workspaces/kprog-raw/atetframe277')
d=runpy.run_path(str(R/'frame.py'))
loads=json.loads((R/'load-results.json').read_text())
summary=''.join(p.read_text() for p in R.glob('*.vlog.txt'))
m=re.search(r'\tB(\d+)\t',summary)
if m:
 n=int(m[1]);item=d['access'](n);src=item.get('source')
 if src and Path(src['file']).exists():
  lines=Path(src['file']).read_text().splitlines();prior=lines[:src['line']]
  item['native_label']=next((s.strip() for s in reversed(prior) if re.match(r'arm64_l_[0-9a-f]+:',s)),None)
 out=dict(request='post-BZEDvA',source_commit=(R/'source-commit.txt').read_text().strip(),summary=summary.strip(),first_refusal=item)
else:out=dict(request='post-BZEDvA',source_commit=(R/'source-commit.txt').read_text().strip(),summary=summary.strip())
(R/'candidate-instruction-evidence.json').write_text(json.dumps(out,indent=2)+'\n')
print('Recorded candidate instruction mapping')
