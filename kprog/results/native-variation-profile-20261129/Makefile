.PHONY: preflight profile
preflight:
	/workspaces/.agent-state/kprog-ck/perf-tool/perf stat -a -C 16-19 -e cpu_core/cycles/ -- sleep 0.1

profile:
	python3 profile.py
