#!/bin/bash
cd /workspaces/repository/kprog/formal || exit 2
make clight-sources > /workspaces/kprog-raw/formal73/all-exports2.log 2>&1
echo $? > /workspaces/kprog-raw/formal73/all-exports2.exit
