"""Land the preserved joined unsigned comparison source after a named acceptance."""
import importlib.util
from pathlib import Path
spec=importlib.util.spec_from_file_location('joined_unsigned_landing','/workspaces/kprog-raw/cxa-argrecover/land.py')
source=importlib.util.module_from_spec(spec);spec.loader.exec_module(source)
source.RAW=Path('/workspaces/kprog-raw/cxa-signedrange');source.TASK='cxa-signedrange'
source.WORK=Path('/var/tmp/kprog-worktrees/kprog-cxa-signedrange')
if __name__=='__main__':source.main()
