#!/bin/bash
ulimit -v 6291456
exec taskset -c 8-19 llvm-dis-18 /var/tmp/kprog-tmp/aframe270/generated-final.bc -o /var/tmp/kprog-tmp/aframe272/final.ll
