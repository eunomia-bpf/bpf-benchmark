"""Land the preserved pair-scan source after a named acceptance."""
import importlib.util
from pathlib import Path
spec=importlib.util.spec_from_file_location('pair_scan_landing','/workspaces/kprog-raw/cxa-argrecover/land.py')
source=importlib.util.module_from_spec(spec);spec.loader.exec_module(source)
source.RAW=Path('/workspaces/kprog-raw/cxa-tailinterval');source.TASK='cxa-tailinterval'
source.WORK=Path('/var/tmp/kprog-worktrees/kprog-cxa-tailinterval')
if __name__=='__main__':source.main()
