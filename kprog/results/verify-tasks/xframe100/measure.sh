#!/bin/bash
ulimit -v 6291456
python3 /workspaces/kprog-raw/xframe100/measure.py
echo $? > /workspaces/kprog-raw/xframe100/candidate-measure.exit
