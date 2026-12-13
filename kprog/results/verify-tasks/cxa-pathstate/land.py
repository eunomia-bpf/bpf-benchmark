"""Land the preserved multi-latch path walk source after a named acceptance."""
import importlib.util
from pathlib import Path
spec=importlib.util.spec_from_file_location('multi_latch_landing','/workspaces/kprog-raw/cxa-argrecover/land.py')
source=importlib.util.module_from_spec(spec);spec.loader.exec_module(source)
source.RAW=Path('/workspaces/kprog-raw/cxa-pathstate');source.TASK='cxa-pathstate'
source.WORK=Path('/var/tmp/kprog-worktrees/kprog-cxa-pathstate')
if __name__=='__main__':source.main()
