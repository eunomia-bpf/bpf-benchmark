SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
ROOT := /workspaces/repository
BASE := /workspaces/.agent-state/kprog-ck
OUTPUT ?= /workspaces/kprog-raw/perf/kernel-selftests-20261130

.PHONY: build
build:
	OUTPUT="$(OUTPUT)" bash kprog/results/kernel-selftests-20261130/build.sh
