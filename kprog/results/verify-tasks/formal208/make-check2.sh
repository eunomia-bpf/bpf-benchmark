#!/bin/bash
cd /workspaces/repository/kprog/formal || exit 1
export PATH=/usr/local/cargo/bin:$PATH RUSTUP_HOME=/usr/local/rustup CARGO_HOME=/usr/local/cargo LEAN_NUM_THREADS=2
git rev-parse HEAD > /workspaces/kprog-raw/formal208/make-check2.commit
date -u +%FT%TZ > /workspaces/kprog-raw/formal208/make-check2.started
taskset -c 16-19 make check > /workspaces/kprog-raw/formal208/make-check2.log 2>&1 < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal208/make-check2.exit
date -u +%FT%TZ > /workspaces/kprog-raw/formal208/make-check2.finished
python3 - <<'END'
from pathlib import Path
r=Path('/workspaces/kprog-raw/formal208')
s=(r/'make-check2.log').read_text(errors='replace').splitlines()
e=[x for x in s if x.startswith('error:')]
(r/'first-obligation2.txt').write_text(('\n'.join(e[:3]) if e else 'No Lean error recorded; inspect make-check.exit and make-check.log')+'\n')
END
exit "$status"
