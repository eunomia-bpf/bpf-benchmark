from pathlib import Path
import json, re, runpy
R = Path('/workspaces/kprog-raw/atetframe342')
d = runpy.run_path(str(R / 'frame.py'))
summary = (R / 'post-BZEDvA.context.vlog.txt').read_text()
m = re.search('\\tB(\\d+)\\t', summary)
out = dict(request='post-BZEDvA', source_commit=(R / 'source-commit.txt').read_text().strip(), summary=summary.strip())
if m:
    item = d['access'](int(m[1]))
    src = item.get('source')
    p = Path(src['file']) if src else Path('/nonexistent')
    if src and p.exists():
        lines = p.read_text().splitlines()
        prior = lines[:src['line']]
        item['native_label'] = next((s.strip() for s in reversed(prior) if re.match('arm64_l_[0-9a-f]+:', s)), None)
    mapping = json.loads((R / 'source-pc-map.json').read_text()) if (R / 'source-pc-map.json').exists() else {}
    if src and src['file'] == mapping.get('source_file'):
        label = next((x for x in reversed(mapping['labels']) if x['line'] <= src['line']), None)
        if label:
            item['P'] = label['P']
    out['first_refusal'] = item
(R / 'candidate-instruction-evidence.json').write_text(json.dumps(out, indent=2) + '\n')
print('Recorded candidate instruction mapping')
