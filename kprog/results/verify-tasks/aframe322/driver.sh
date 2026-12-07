#!/bin/bash
set -u
while [ ! -f /workspaces/kprog-raw/aframe322/pipeline.done ]; do
 if [ -f /workspaces/kprog-raw/aframe322/generation.rc ] && [ "$(cat /workspaces/kprog-raw/aframe322/generation.rc)" != 0 ]; then break; fi
 if ! kill -0 1833481 2>/dev/null; then break; fi
 sleep 5
done
exec python3 /workspaces/kprog-raw/aframe322/finish.py < /dev/null
