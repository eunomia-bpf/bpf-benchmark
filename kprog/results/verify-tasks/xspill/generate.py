import importlib.util,sys,pathlib
p='/var/tmp/kprog-worktrees/kprog-xspill/kprog/verify/gen.py'
spec=importlib.util.spec_from_file_location('gen',p);g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
# Keep compiler products for frame-option measurements until the step ends.
g.shutil.rmtree=lambda *a,**kw:None
import concurrent.futures as cf
arch=sys.argv[1];r=pathlib.Path('/workspaces/kprog-raw/xspill')
rows=[l.split('\t') for l in (r/('requests-'+arch+'.tsv')).read_text().splitlines()]
with cf.ThreadPoolExecutor(int(sys.argv[2])) as pool:
 for v in pool.map(lambda row:g.one(row,r/('default-'+arch),'/var/tmp/kprog-tmp/xspill/default-'+arch),rows):print(v,flush=True)
