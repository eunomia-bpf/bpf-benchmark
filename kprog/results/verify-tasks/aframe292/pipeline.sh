#!/bin/bash
set -euo pipefail
R=/workspaces/kprog-raw/aframe292
bash "$R/generate.sh" < /dev/null
bash "$R/prepare-load.sh" < /dev/null
printf 'dispatched\n' > "$R/dispatch.done"
