#!/bin/bash
r=/workspaces/kprog-raw/formal99
while ! test -f "$r/pointer-route3.rc"; do sleep 2; done
if test "$(cat "$r/pointer-route3.rc")" != 0; then echo candidate-incomplete > "$r/final-status"; exit 1; fi
cd /workspaces/repository
printf '%s\n' 'Migrate memcpy pointer route and register reads to current exports' > "$r/pointer-message"
/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh formal99 "$r/pointer-message" kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyPointerRoute.lean > "$r/pointer-commit.log" 2>&1 || exit 2
bash "$r/build.sh" > "$r/full-end.log" 2>&1; echo $? > "$r/full-end.rc"
export PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
taskset -c 16-19 make check > "$r/make-end.log" 2>&1; echo $? > "$r/make-end.rc"
echo complete > "$r/final-status"
