"""Land the preserved word-copy source through the shared worktree procedure."""
import importlib.util
from pathlib import Path
spec=importlib.util.spec_from_file_location('arm64_word_landing','/workspaces/kprog-raw/cxa-argrecover/land.py')
source=importlib.util.module_from_spec(spec);spec.loader.exec_module(source)
source.RAW=Path('/workspaces/kprog-raw/cxa-argindex')
source.TASK='cxa-argindex'
source.WORK=Path('/var/tmp/kprog-worktrees/kprog-cxa-argindex')
if __name__=='__main__':source.main()
