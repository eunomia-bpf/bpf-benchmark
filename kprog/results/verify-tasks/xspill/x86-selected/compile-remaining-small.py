from pathlib import Path
import json,concurrent.futures as cf
R=Path('/workspaces/kprog-raw/xspill')
source=(R/'compile-selected.py').read_text().split("while not (R/'extra-probe.done')")[0]
exec(compile(source,str(R/'compile-selected.py'),'exec'))
records=[]
for line in (R/'requests-x86.tsv').read_text().splitlines():
 row=line.split('\t')
 if row[2] in ['post-EFJCpH','post-MtIuQx','post-cFmuAG']:records.append(one(('x86',row)))
(R/'remaining-small-selection.json').write_text(json.dumps(records,indent=2)+'\n')
(R/'remaining-small-selection.done').write_text('done\n')
