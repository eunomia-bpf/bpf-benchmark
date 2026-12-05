#!/bin/bash
export PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH RUSTUP_HOME=/usr/local/rustup RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu LEAN_NUM_THREADS=2
while kill -0 71783 2>/dev/null; do sleep 5; done
cd /workspaces/repository/kprog/formal
for module in X86ProducerPushReturn X86ProducerPushReturnResources X86ProducerPushComplete; do
  if test ! -f /workspaces/kprog-raw/formal104/$module.rc; then
    taskset -c 16-19 lake build KProgFormal.ClightRefinement.$module > /workspaces/kprog-raw/formal104/$module.log 2>&1
    echo $? > /workspaces/kprog-raw/formal104/$module.rc
  fi
done
for module in Arm64MemcpyReadObserve X86ProducerPushExit X86ProducerPushReturn X86ProducerPushReturnResources X86ProducerPushComplete; do
  test "$(cat /workspaces/kprog-raw/formal104/$module.rc)" = 0 || exit 1
done
git rev-parse HEAD > /workspaces/kprog-raw/formal104/check-source.txt
taskset -c 16-19 lake build > /workspaces/kprog-raw/formal104/full-close.log 2>&1
echo $? > /workspaces/kprog-raw/formal104/full-close.rc
taskset -c 16-19 make check > /workspaces/kprog-raw/formal104/check-close.log 2>&1
echo $? > /workspaces/kprog-raw/formal104/check-close.rc
