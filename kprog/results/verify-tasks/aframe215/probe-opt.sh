#!/bin/bash
ulimit -c 0
ulimit -v 6291456
exec taskset -c 8-19 python3 /workspaces/kprog-raw/aframe215/probe-opt.py
