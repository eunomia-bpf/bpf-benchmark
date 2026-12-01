#!/bin/bash
n=0;b=0
while true; do
  for run in $(find /workspaces/repository/corpus/results -maxdepth 1 -name 'x86_kvm_corpus_20261201_1[4-9]*' -newermt '2026-12-01 14:25' 2>/dev/null); do
    while IFS= read -r -d '' f; do
      [ -e "$(dirname "$(dirname "$f")")/verification.stderr" ] || continue
      s=$(stat -c %s "$f" 2>/dev/null) || continue
      rm -f -- "$f" && { n=$((n+1)); b=$((b+s)); }
    done < <(find "$run" -path '*/kprog-verdicts/post-*/generated/*' \( -name '*.mir' -o -name '*.bc' -o -name '*.ll' -o -name '*.tmp' -o -name '*.i' \) -type f -mmin +1 -print0 2>/dev/null)
  done
  echo "$(date -u +%FT%TZ) removed_files=$n removed_bytes=$b" > /var/tmp/kprog-tmp/x86verify3/cleanup.count
  sleep 15
done
