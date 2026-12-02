"""Keep the normal per-request generator's compiler intermediates for diagnosis."""
from pathlib import Path
import importlib.util,json,shutil,sys
spec=importlib.util.spec_from_file_location('verify_gen','kprog/verify/gen.py')
gen=importlib.util.module_from_spec(spec);spec.loader.exec_module(gen)
root=Path('/workspaces/kprog-raw/verify-fix-scalar11-20261202')
rows=[l.split('\t') for l in Path('/workspaces/kprog-raw/verify-fix-scalar5-20261202/requests.tsv').read_text().splitlines()]
row=next(r for r in rows if r[2]=='post-9QcPeN')
(root/'affected.tsv').write_text('\t'.join(row)+'\n')
remove=shutil.rmtree
def keep_completed(path,*args,**kwargs):
    if not (root/'diagnostic-gen'/Path(path).name/'gen.json').exists():
        return remove(path,*args,**kwargs)
shutil.rmtree=keep_completed
print(gen.one(row,root/'diagnostic-gen','/var/tmp/kprog-tmp/vfscalar11'),flush=True)
