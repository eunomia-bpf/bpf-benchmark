#!/usr/bin/env python3
"""Run the accepted e91 component/root recipe with current-master service inputs."""
from pathlib import Path
import hashlib,os,sys
base=Path('/workspaces/repository/kprog/results/arm64-offstack-20261130/refresh_post_loader.py')
source=base.read_text()
replacements={
 "SCRATCH = Path('/var/tmp/kprog-tmp/perf')/OUT.name":"SCRATCH = Path('/var/tmp/kprog-tmp/armperf')/OUT.name",
 "'b_stock_passed','evidence read failed','open post native proof'":"'b_stock_passed','b_from_cache','open post native proof'",
 "        tmp=EXPORT.with_name(EXPORT.name+'.tmp');assert not tmp.exists()":"        canonical_export = EXPORT\n        EXPORT = SCRATCH/'arm64-runner-runtime.image.tar'\n        tmp=EXPORT.with_name(EXPORT.name+'.tmp');assert not tmp.exists()",
 "digest=sha(tmp);os.replace(tmp,EXPORT);export_committed=True":"digest=sha(tmp);os.replace(tmp,EXPORT);export_committed=True\n        link=canonical_export.with_name(canonical_export.name+'.new-link')\n        link.symlink_to(EXPORT);os.replace(link,canonical_export)\n        record['canonical_export_link']=dict(path=str(canonical_export),target=str(EXPORT))",
}
for old,new in replacements.items():
 assert source.count(old)==1,old
 source=source.replace(old,new)
os.environ['CARGO_BUILD_JOBS']='2'
os.environ['OMP_NUM_THREADS']='1'
exec(compile(source,str(base),'exec'))
