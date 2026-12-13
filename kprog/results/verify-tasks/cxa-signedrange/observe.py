"""Observe the prepared joined unsigned comparison B through the existing serial procedure."""
import importlib.util
from pathlib import Path
spec=importlib.util.spec_from_file_location('joined_unsigned_observation','/workspaces/kprog-raw/cxa-argindex/observe.py')
source=importlib.util.module_from_spec(spec);spec.loader.exec_module(source)
source.RAW=Path('/workspaces/kprog-raw/cxa-signedrange');source.TASK='cxa-signedrange'
if __name__=='__main__':source.main()
