Step: ported the comparison candidate, generated two fresh B, loaded each once; no production change landed.
Tracee targeted pair: baseline 0/2 accepted -> continuation7/small1 0/2 accepted.
post-1Pr8DN: refused; function-info/subprogram count mismatch; B-; processed 0.
post-tEHD9B: refused; function-info/subprogram count mismatch; B-; processed 0.
Three write-tail programs: no new load; master application census unchanged by this receipt.
Validation: 4,840 comparison/NZCV + 145,920 shifted-bound cases; two 48-case generation checks passed.
Next: diagnose loader function metadata using continuation7/load-summary.json, source-validation.json, gen-compiled objects and small1-verdicts; inspect native_loader.cpp and verify_b.cpp. Keep checker unchanged. Then generate fresh B after a relevant fix.
Candidate patch: /workspaces/kprog-raw/atrlimit/continuation7/candidate.patch (two production files, +32/-6).
Raw records: /workspaces/kprog-raw/atrlimit/continuation7/. No inherited generation processes changed.
Blocker: both loads stop before exploration at function metadata consistency.
