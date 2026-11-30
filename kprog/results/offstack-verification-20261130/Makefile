SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
ROOT := /workspaces/repository
BASE := /workspaces/.agent-state/kprog-ck
OUTPUT ?= /workspaces/kprog-raw/perf/offstack-verification-20261130
NATIVE := $(BASE)/verified-loader/stack-control.native.o

.PHONY: host-check loader-build native control
host-check:
	python3 kprog/results/offstack-verification-20261130/host_check.py "$(OUTPUT)/host"

loader-build:
	exec 9>/workspaces/.agent-state/kprog-lanes/locks/image; flock -n -x 9; \
	cmake --build "$(BASE)/verified-loader" --target trusted-native-loader -j2

native:
	clang-18 -O3 -fPIC -c -fno-plt -mno-red-zone -mgeneral-regs-only \
	-fomit-frame-pointer -fno-stack-protector -fno-asynchronous-unwind-tables \
	-fno-unwind-tables -Xclang -fembed-bitcode=all \
	kprog/results/offstack-verification-20261130/stack_native.c -o "$(NATIVE)"

control:
	install -d "$(OUTPUT)/control"
	exec 9>/workspaces/.agent-state/kprog-lanes/locks/image; flock -n -s 9; \
	taskset -c 16-19 vng --run "$(BASE)/build-x86/arch/x86/boot/bzImage" \
	--cwd "$(ROOT)" --rwdir "$(ROOT)" --rwdir "$(OUTPUT)" \
	--overlay-rwdir /tmp --overlay-rwdir /run --overlay-rwdir /usr/local --overlay-rwdir /opt \
	--disable-monitor --cpus 2 --memory 4G \
	--append 'loglevel=4 panic=30 oops=panic' \
	--exec 'python3 $(ROOT)/kprog/results/verification-native-p-20261130/control_guest.py $(OUTPUT)/control $(NATIVE)' \
	> "$(OUTPUT)/control/guest.log" 2>&1
