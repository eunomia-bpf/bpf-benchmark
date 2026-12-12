"""Observe the prepared pair-scan B through the existing serial procedure."""
import importlib.util
from pathlib import Path
spec=importlib.util.spec_from_file_location('pair_scan_observation','/workspaces/kprog-raw/cxa-argindex/observe.py')
source=importlib.util.module_from_spec(spec);spec.loader.exec_module(source)
source.RAW=Path('/workspaces/kprog-raw/cxa-tailinterval');source.TASK='cxa-tailinterval'
if __name__=='__main__':source.main()
