export PATH=$HOME/.elan/bin:$PATH LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
taskset -c 16-19 lake build KProgFormal.ClightRefinement.Arm64MemcpyReadPointer KProgFormal.ClightRefinement.Arm64MemcpyReadInputs KProgFormal.ClightRefinement.Arm64MemcpyReadSwitchExit > /workspaces/kprog-raw/formal132/pointer.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/formal132/pointer.rc
