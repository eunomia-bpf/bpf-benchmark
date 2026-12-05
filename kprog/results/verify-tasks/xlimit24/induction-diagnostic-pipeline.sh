#!/bin/bash
R=/workspaces/kprog-raw/xlimit23
REQ=$R/requests.tsv CPUS=8-19 MEM=16G VCPUS=3 bash $R/run-induction-diagnostic.sh 1 $R/induction-layout-gen $R/induction-diagnostic/verdicts > $R/induction-diagnostic/guest.log 2>&1
rc=$?;echo $rc > $R/induction-diagnostic/guest.exit
if [ $rc -eq 0 ] && [ -f $R/induction-diagnostic/full-state.log ]; then
 python3 $R/analyze-induction-diagnostic.py > $R/induction-diagnostic/analysis.log 2>&1
 echo $? > $R/induction-diagnostic/analysis.exit
fi
