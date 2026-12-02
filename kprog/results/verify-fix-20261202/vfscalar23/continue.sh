#!/bin/bash
set -euo pipefail
cd /workspaces/repository
D=kprog/results/verify-fix-20261202/vfscalar23
R=/workspaces/kprog-raw/verify-fix-scalar23-20261202
P=/workspaces/kprog-raw/verify-fix-scalar22-helper-length-20261202
S=/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall20/readset
mkdir -p "$R"
trap 'echo $? > "$R/exit-code.txt"; date -u > "$R/ended.txt"' EXIT
echo waiting-for-predecessor > "$R/phase"
while [ "$(cat "$P/phase" 2>/dev/null)" != complete ]; do
 if ! kill -0 310936 2>/dev/null; then
  echo predecessor-ended-before-completion > "$R/phase"
  exit 1
 fi
 sleep 30
done
cp kprog/results/verify-fix-20261202/vfscalar22/baseline/counts.tsv "$R/scalar-push-counts.tsv"
cp kprog/results/verify-fix-20261202/vfscalar22/helper-length/counts.tsv "$R/helper-length-counts.tsv"
echo waiting-for-readset-window > "$R/phase"
while [ ! -f "$S/production-commit.txt" ] && [ ! -f "$S/exit-code.txt" ]; do sleep 30; done
if [ -f "$S/production-commit.txt" ]; then
 cp "$S/production-commit.txt" "$R/readset-commit.txt"
 printf 'The frame candidate is committed in the auxiliary read-set change. Existing new-B verdicts are reused.\n' > "$R/frame-case.txt"
else
 echo frame-window > "$R/phase"
 bash kprog/results/verify-fix-20261202/vfscalar22/helper-length-window.sh frame < /dev/null > "$R/frame-window.log" 2>&1
 cp /workspaces/kprog-raw/verify-fix-scalar22-frame-20261202/production-commit.txt "$R/readset-commit.txt"
fi
echo event-window > "$R/phase"
bash "$D/event-window.sh" < /dev/null > "$R/event-window.log" 2>&1
echo complete > "$R/phase"
