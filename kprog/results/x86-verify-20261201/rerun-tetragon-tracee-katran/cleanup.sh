#!/bin/bash
# remove compiler intermediates (*.mir *.bc *.bc.tmp *.i) of requests whose verification finished, older than 1 minute
n=0;b=0
while true; do
  while IFS= read -r -d '' f; do
    [ -e "$(dirname "$(dirname "$f")")/verification.stderr" ] || continue
    s=$(stat -c %s "$f" 2>/dev/null) || continue
    rm -f -- "$f" && { n=$((n+1)); b=$((b+s)); }
  done < <(find /workspaces/repository/corpus/results/x86_kvm_corpus_20261201_0[5-9]* /workspaces/repository/corpus/results/x86_kvm_corpus_20261201_[1-2]* -path '*/kprog-verdicts/post-*/generated/*' \( -name '*.mir' -o -name '*.bc' -o -name '*.tmp' -o -name '*.i' \) -type f -mmin +1 -print0 2>/dev/null)
  echo "$(date -u +%FT%TZ) removed_files=$n removed_bytes=$b" > /var/tmp/kprog-tmp/x86verify/cleanup2.count
  sleep 15
done
