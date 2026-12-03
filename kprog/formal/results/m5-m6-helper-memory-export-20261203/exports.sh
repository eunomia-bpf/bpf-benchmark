#!/bin/bash
cd /workspaces/repository/kprog/formal || exit 2
ulimit -c 0
make KProgFormal/Clight/X86Helpers.lean > /workspaces/kprog-raw/formal73/helpers-export.log 2>&1
rc=$?
echo "$rc" > /workspaces/kprog-raw/formal73/helpers-export.exit
[ "$rc" = 0 ] || exit "$rc"
make clight-sources > /workspaces/kprog-raw/formal73/all-exports.log 2>&1
rc=$?
echo "$rc" > /workspaces/kprog-raw/formal73/all-exports.exit
exit "$rc"
