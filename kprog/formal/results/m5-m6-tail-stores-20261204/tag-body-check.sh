#!/bin/bash
while [ ! -f /workspaces/kprog-raw/formal90/make-third.exit ]; do sleep 5; done
bash /workspaces/kprog-raw/formal90/build.sh tag-body lake build KProgFormal.ClightRefinement.X86ProducerPushExitSource
