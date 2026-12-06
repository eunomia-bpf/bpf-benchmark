#!/bin/bash
ulimit -v 6291456
exec taskset -c 8-19 /var/tmp/kprog-tmp/aframe210/allocations /var/tmp/kprog-tmp/aframe210/origin-bound.bc
