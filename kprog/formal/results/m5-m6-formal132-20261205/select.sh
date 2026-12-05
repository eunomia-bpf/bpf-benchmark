export PATH=$HOME/.elan/bin:$PATH LEAN_NUM_THREADS=2
cd /workspaces/repository/kprog/formal
taskset -c 16-19 lake build KProgFormal.ClightRefinement.Arm64MemcpyReadSelect KProgFormal.ClightRefinement.Arm64MemcpyReadContextFlow > /workspaces/kprog-raw/formal132/select.log 2>&1 < /dev/null
echo $? > /workspaces/kprog-raw/formal132/select.rc
