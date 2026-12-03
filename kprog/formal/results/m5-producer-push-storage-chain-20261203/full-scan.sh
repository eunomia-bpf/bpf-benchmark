#!/bin/bash
cd /workspaces/repository
python3 - <<'PYS'
from pathlib import Path
import os,sys
root=Path('/workspaces/repository/kprog/formal')
modules=['KProgFormal']+[str(p.relative_to(root).with_suffix('')).replace('/','.') for p in sorted((root/'KProgFormal').rglob('*.lean'))]
os.execv(sys.executable,[sys.executable,str(root/'results/m5-producer-push-storage-chain-20261203/scan.py'),*modules])
PYS
echo $? > kprog/formal/results/m5-producer-push-storage-chain-20261203/full-scan.exit
