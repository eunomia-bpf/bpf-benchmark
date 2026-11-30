SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
ROOT := /workspaces/repository
BASE := /workspaces/.agent-state/kprog-ck
OUTPUT ?= /workspaces/kprog-raw/perf/arm64-offstack-20261130
.PHONY: host-check native generate
host-check:
	install -d "$(OUTPUT)/host"
	for mode in host bpf; do \
	flags=(); if [ "$$mode" = bpf ]; then flags=(-D__BPF__); fi; \
	clang-18 -O2 -w -fsanitize=undefined -fno-sanitize-recover=all -fno-sanitize-link-runtime "$${flags[@]}" \
	-I$(ROOT)/vendor/libbpf/src -I$(ROOT)/vendor/libbpf/include/uapi \
	kprog/results/arm64-offstack-20261130/stack_oracle.c \
	-lubsan -o $(BASE)/verified-compiler/arm64/stack-oracle; \
	$(BASE)/verified-compiler/arm64/stack-oracle > "$(OUTPUT)/host/$$mode.json"; done
native:
	clang-18 --target=aarch64-linux-gnu -O3 -mtune=neoverse-n1 -mgeneral-regs-only \
	-mno-outline-atomics -ffixed-x26 -fPIC -fomit-frame-pointer -fno-stack-protector \
	-fno-asynchronous-unwind-tables -fno-unwind-tables -Xclang -fembed-bitcode=all \
	-c kprog/results/offstack-verification-20261130/stack_native.c \
	-o $(BASE)/verified-compiler/arm64/stack-control.native.o
generate:
	python3 kprog/results/arm64-offstack-20261130/generate_control.py "$(OUTPUT)/control"

.PHONY: loader-build runtime
loader-build:
	cmake --build "$(ROOT)/runner/build-arm64-llvmbpf" --target native_loader_shared trusted-native-loader -j2
runtime:
	python3 kprog/results/arm64-offstack-20261130/prepare_runtime.py "$(OUTPUT)/runtime"

.PHONY: inspect-btf check-handoff
inspect-btf:
	python3 kprog/results/arm64-offstack-20261130/inspect_btf.py
check-handoff:
	sh -n kprog/results/arm64-offstack-20261130/qemu-verify-init
	sh -n kprog/results/arm64-offstack-20261130/spark-verify.sh
	python3 -m py_compile kprog/results/arm64-offstack-20261130/prepare_runtime.py
