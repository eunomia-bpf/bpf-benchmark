OUTPUT ?= /workspaces/kprog-raw/perf/verified-limits-20261130

.PHONY: measure rebuild-kernels
measure:
	python3 kprog/results/verified-limits-20261130/measure.py --output "$(OUTPUT)"

rebuild-kernels:
	bash kprog/results/verified-limits-20261130/rebuild-kernels.sh
