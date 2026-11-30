OUTPUT ?= /workspaces/kprog-raw/perf/arm64-verifier-branches-20261130

.PHONY: diagnose current-generation compare-generation
diagnose:
	python3 kprog/results/arm64-verifier-branches-20261130/diagnose.py --output "$(OUTPUT)"

current-generation:
	python3 kprog/results/arm64-verifier-branches-20261130/replay.py --output "$(OUTPUT)/current-generation"

compare-generation:
	python3 kprog/results/arm64-verifier-branches-20261130/compare.py --input "$(OUTPUT)/current-generation"
