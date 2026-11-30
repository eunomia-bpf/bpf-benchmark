OUTPUT ?= /workspaces/kprog-raw/perf/verified-limits-20261130

.PHONY: measure rebuild-kernels preserve-arm-root
measure:
	python3 kprog/results/verified-limits-20261130/measure.py --output "$(OUTPUT)"

rebuild-kernels:
	bash kprog/results/verified-limits-20261130/rebuild-kernels.sh

preserve-arm-root:
	python3 kprog/results/loader-phase-diagnostics-20261129/preserve_arm_root.py arm-root-before-verification-20261130
