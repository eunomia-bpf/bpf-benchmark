#!/bin/bash
set -euo pipefail
R=/workspaces/kprog-raw/aframe294
bash "$R/generate.sh" < /dev/null
bash "$R/prepare-load.sh" < /dev/null
printf 'dispatched\n' > "$R/dispatch.done"
