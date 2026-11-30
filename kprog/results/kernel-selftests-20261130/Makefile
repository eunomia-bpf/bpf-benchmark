SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
ROOT := /workspaces/repository
BASE := /workspaces/.agent-state/kprog-ck
OUTPUT ?= /workspaces/kprog-raw/perf/kernel-selftests-20261130
SUITES ?= test_verifier test_progs
SELFTEST_LLVM ?= 20

.PHONY: build fixtures run headers smc-header
build:
	OUTPUT="$(OUTPUT)" SELFTEST_LLVM="$(SELFTEST_LLVM)" bash kprog/results/kernel-selftests-20261130/build.sh

headers:
	$(CC) -Wall -Wextra -Werror -O2 \
	-I$(BASE)/kernel-selftests-x86/tools/include \
	kprog/results/kernel-selftests-20261130/kfunc_declarations.c \
	$(BASE)/kernel-selftests-x86/tools/build/libbpf/libbpf.a -lelf -lz \
	-o $(BASE)/kernel-selftests-x86/kfunc-declarations
	python3 kprog/results/kernel-selftests-20261130/kfunc_headers.py "$(OUTPUT)"

smc-header:
	$(MAKE) -C "$(BASE)/build-x86" M="$(ROOT)/kprog/results/kernel-selftests-20261130" \
	MO="$(BASE)/kernel-selftests-x86/smc-types" smc_types.o
	pahole -J "$(BASE)/kernel-selftests-x86/smc-types/smc_types.o"
	$(BASE)/kernel-selftests-x86/tools/build/bpftool/bpftool btf dump \
	file "$(BASE)/kernel-selftests-x86/smc-types/smc_types.o" format c \
	> "$(BASE)/kernel-selftests-x86/smc-types/vmlinux.h"
	python3 kprog/results/kernel-selftests-20261130/smc_header.py "$(OUTPUT)"

fixtures:
	$(MAKE) -C "$(BASE)/build-x86" \
	M="$(ROOT)/vendor/linux-framework/tools/testing/selftests/bpf/test_kmods" modules
	for name in bpf_testmod bpf_test_no_cfi bpf_test_modorder_x bpf_test_modorder_y bpf_test_rqspinlock; do \
	ln -sfn "$(ROOT)/vendor/linux-framework/tools/testing/selftests/bpf/test_kmods/$$name.ko" "$(BASE)/kernel-selftests-x86/$$name.ko"; done
	$(MAKE) -C vendor/linux-framework/tools/testing/selftests/bpf \
	OUTPUT="$(BASE)/kernel-selftests-x86" O="$(BASE)/build-x86" \
	KDIR="$(BASE)/build-x86" VMLINUX_BTF="$(BASE)/build-x86/vmlinux" \
	CLANG=clang-$(SELFTEST_LLVM) LLVM_CONFIG=llvm-config-$(SELFTEST_LLVM) -j2 \
	$(addprefix $(BASE)/kernel-selftests-x86/,urandom_read liburandom_read.so sign-file uprobe_multi)

run:
	install -d "$(OUTPUT)/run"
	exec 9>/workspaces/.agent-state/kprog-lanes/locks/image; flock -n -s 9; \
	taskset -c 16-19 vng --run "$(BASE)/build-x86/arch/x86/boot/bzImage" \
	--cwd "$(ROOT)" --rwdir "$(ROOT)" --rwdir "$(BASE)/kernel-selftests-x86" --rwdir "$(OUTPUT)" \
	--overlay-rwdir /tmp --overlay-rwdir /run --overlay-rwdir /usr/local \
	--disable-monitor --verbose --cpus 4 --memory 8G \
	--append 'loglevel=4 panic=30 oops=panic' \
	--exec 'bash $(ROOT)/kprog/results/kernel-selftests-20261130/guest.sh $(OUTPUT)/run $(SUITES)' \
	> "$(OUTPUT)/run/guest.log" 2>&1
