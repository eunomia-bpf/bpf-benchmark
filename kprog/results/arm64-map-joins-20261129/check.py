"""Retain the userspace native-link regression without changing production images."""
from pathlib import Path
import datetime
import fcntl
import json
import os
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
stage = sys.argv[1]
if stage not in ("before", "after") or (OUT / (stage + ".json")).exists():
    raise ValueError(stage)
os.sched_setaffinity(0, {16, 18})
binary = ROOT / "kprog/x86/native_lab/native_link/target/release/native-link"
original = binary.read_bytes()
command = ["prlimit", "--as=51539607552", "--", "make", "-C",
           "kprog/results/arm64-common-flags-20261126", "native-link-tests"]
report = dict(stage=stage, pid=os.getpid(),
              started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
              revision=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
              command=command,
              scope="Userspace ELF join regression, existing full linker unit suite. No guest or image change.")
with open("/workspaces/.agent-state/kprog-lanes/locks/image", "a") as lock:
    fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
    with (OUT / (stage + ".stdout")).open("xb") as stdout, (OUT / (stage + ".stderr")).open("xb") as stderr:
        start = time.monotonic()
        proc = subprocess.run(command, cwd=ROOT, env=dict(os.environ, RUST_TEST_THREADS="1"),
                              stdout=stdout, stderr=stderr)
    report.update(returncode=proc.returncode, seconds=time.monotonic() - start,
                  canonical_linker_byte_equal=binary.read_bytes() == original,
                  canonical_linker_bytes=len(original),
                  ended_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
(OUT / (stage + ".json")).write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report), flush=True)
raise SystemExit(proc.returncode)
