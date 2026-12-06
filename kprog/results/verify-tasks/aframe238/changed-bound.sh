#!/bin/bash
set -eu
(ulimit -v 6291456; exec taskset -c 8-19 /var/tmp/kprog-tmp/aframe238/segment-bound /var/tmp/kprog-tmp/aframe238/compact.bc -stop-before=regallocbasic -regalloc=basic -bpf-stack-size=4096)
echo complete > /workspaces/kprog-raw/aframe238/changed-bound.done
