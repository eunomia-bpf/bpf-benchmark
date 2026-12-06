# host: spark1
#!/bin/bash
R=/home/yunwei37/kprog-verify/arange154
cat "$R/worker.pid" "$R/guest.pid" < /dev/null
ps -p "$(cat "$R/worker.pid")" -o pid,stat,etime,args < /dev/null
ls -lh "$R"/arange154-diagnostic-result.tar.gz "$R"/counters.json "$R"/identity.json "$R"/trace-stats.txt 2>/dev/null
 tail -n 8 "$R/worker.log" < /dev/null
 tail -n 8 "$R/guest.log" < /dev/null
