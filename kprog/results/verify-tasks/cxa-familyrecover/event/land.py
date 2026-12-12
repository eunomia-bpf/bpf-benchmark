"""Land the preserved named AArch64 source after acceptance."""
import importlib.util
from pathlib import Path
spec = importlib.util.spec_from_file_location('arm64_source_landing', '/workspaces/kprog-raw/cxa-argrecover/land.py')
source = importlib.util.module_from_spec(spec)
spec.loader.exec_module(source)
source.RAW = Path('/workspaces/kprog-raw/cxa-eventrecover')
source.TASK = 'cxa-pathloop'
source.WORK = Path('/var/tmp/kprog-worktrees/kprog-' + source.TASK)
if __name__ == '__main__':
    source.main()
