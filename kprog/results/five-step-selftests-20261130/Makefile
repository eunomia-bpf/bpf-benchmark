SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
ROOT := /workspaces/repository
BASE := /workspaces/.agent-state/kprog-ck
OUTPUT ?= /workspaces/kprog-raw/perf/five-step-selftests-20261130
.PHONY: compile executor run
compile:
	python3 kprog/results/five-step-selftests-20261130/compile.py
executor:
	install -d $(BASE)/kernel-native-selftests
	$(CC) -O2 -Wall -Wextra -Werror -I$(ROOT)/vendor/libbpf/src \
	-I$(ROOT)/vendor/libbpf/include/uapi \
	kprog/results/five-step-selftests-20261130/execute.c \
	$(ROOT)/runner/build-llvmbpf/vendor/libbpf/pic-obj/libbpf.a \
	-lelf -lz -lzstd -o $(BASE)/kernel-native-selftests/execute
run:
	install -d "$(OUTPUT)"
	exec 9>/workspaces/.agent-state/kprog-lanes/locks/image; flock -s 9; \
	taskset -c 16-19 vng --run $(BASE)/build-x86/arch/x86/boot/bzImage \
	--cwd $(ROOT) --rwdir $(ROOT) --rwdir "$(OUTPUT)" \
	--overlay-rwdir /tmp --overlay-rwdir /run --overlay-rwdir /usr/local \
	--disable-monitor --verbose --cpus 2 --memory 8G --append 'loglevel=4 panic=30 oops=panic' \
	--exec 'bash $(ROOT)/kprog/results/five-step-selftests-20261130/guest.sh $(OUTPUT)/submissions' \
	> "$(OUTPUT)/guest.log" 2>&1

.PHONY: archive-catalog
archive-catalog:
	bash kprog/results/five-step-selftests-20261130/archive_catalog.sh
