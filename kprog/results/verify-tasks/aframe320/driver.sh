#!/bin/bash
set -u
while [ ! -f /workspaces/kprog-raw/aframe320/pipeline.done ]; do
 if [ -f /workspaces/kprog-raw/aframe320/generation.rc ] && [ "$(cat /workspaces/kprog-raw/aframe320/generation.rc)" != 0 ]; then break; fi
 if ! kill -0 1795565 2>/dev/null; then break; fi
 sleep 5
done
exec python3 /workspaces/kprog-raw/aframe320/finish.py < /dev/null
