SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
ROOT := /workspaces/repository
OUTPUT ?= /workspaces/kprog-raw/perf/fixed-memory-semantics-20261130
.PHONY: check
check:
	install -d "$(OUTPUT)" $(ROOT)/kprog/formal/build
	python3 $(ROOT)/kprog/formal/tools/check_x86_memory_widths.py > "$(OUTPUT)/widths.log" 2>&1
	$(CC) -Wall -Wextra -O2 -I$(ROOT)/kprog/formal $(ROOT)/kprog/formal/oracles/test_mem_access_host.c -o $(ROOT)/kprog/formal/build/test_mem_access_host
	$(ROOT)/kprog/formal/build/test_mem_access_host > "$(OUTPUT)/host-oracle.log" 2>&1
	cmp "$(OUTPUT)/clight-before.i" "$(OUTPUT)/clight-after.i"
	cmp "$(OUTPUT)/host-before.i" "$(OUTPUT)/host-after.i"
