#!/usr/bin/env python3
"""Run the ARM-generated packet slice on the one canonical stock kernel."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib, json, os, subprocess, traceback
ROOT=Path('/workspaces/repository')
RAW=Path('/workspaces/kprog-raw/perf/arm64-offstack-20261130/check4-entry-headlen-20261130')
paths=[ROOT/'kprog/arm64/micro-prog/generate_micro_sim_proofs.py',ROOT/'kprog/arm64/arm64_sim_local_bpf.h',ROOT/'kinsn/module/x86/build/bpf_x86_native_lab.ko',Path('/workspaces/.agent-state/kprog-ck/build-x86/arch/x86/boot/bzImage')]
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
r=dict(pid=os.getpid(),started=datetime.now(timezone.utc).isoformat(),status=None,input_sha256={str(p):sha(p) for p in paths},command=['make','-f','kprog/results/arm64-offstack-20261130/Makefile','entry-headlen-check'],scope='ARM-generated diagnostic slice, production loader and canonical stock x86 kernel. No native execution, attach, app benchmark, ARM TCG, performance measurement or complete source239 replay claim.')
def save():(RAW/'guest-controller.json').write_text(json.dumps(r,indent=2)+'\n')
save()
try:
    with (RAW/'guest.log').open('w') as f:r['status']=subprocess.run(r['command'],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT).returncode
    r['inputs_unchanged']=all(sha(Path(p))==h for p,h in r['input_sha256'].items())
    if not r['inputs_unchanged']:raise RuntimeError('diagnostic input changed during run')
except Exception as e:r.update(status=1,error=repr(e),traceback=traceback.format_exc())
r['finished']=datetime.now(timezone.utc).isoformat();save();(RAW/'guest-exit-code').write_text(str(r['status'])+'\n')
