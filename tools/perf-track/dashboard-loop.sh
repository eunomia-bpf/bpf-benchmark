#!/bin/bash
# kprog timing tracker for the Grafana board "kprog 性能" (dash.yunwei37.com): serves /metrics, /runs.tsv,
# /runs.csv and /refs.csv on :9814, read through the coder/kprog-perf Service by Prometheus and Grafana.
# Operator 2026-11-29: "我们必须一直有看板." The lane keeper ensure-lanes.sh (agent-duties CronJob
# kprog-lane-keeper, every 10 minutes) restarts this loop when its process is gone; its runner file,
# pid and serve.log are in /workspaces/.agent-state/kprog-lanes/dashboard.
D=/workspaces/.agent-state/kprog-lanes/dashboard
echo $$ > $D/loop.pid
cd /workspaces/repository || exit 1
while true; do
  taskset -c 8-15 nice -n 19 python3 tools/perf-track/perf_track.py serve --port 9814 >> $D/serve.log 2>&1
  echo "$(date -u +%FT%TZ) serve exited rc=$?" >> $D/serve.log
  sleep 10
done
