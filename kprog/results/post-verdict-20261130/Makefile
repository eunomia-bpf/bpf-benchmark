SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
ROOT := /workspaces/repository
BASE := /workspaces/.agent-state/kprog-ck
.PHONY: build build-x86 build-arm64 client
build: build-x86 build-arm64 client
build-x86:
	exec 9>/workspaces/.agent-state/kprog-lanes/locks/image; flock -x 9; cmake --build $(ROOT)/runner/build-llvmbpf --target native_loader_shared native_loader -j2
build-arm64:
	exec 9>/workspaces/.agent-state/kprog-lanes/locks/image-arm64; flock -x 9; cmake --build $(ROOT)/runner/build-arm64-llvmbpf --target native_loader_shared native_loader -j2
client:
	$(CXX) -std=c++20 -O2 -Wall -Wextra -Werror -I$(ROOT)/kprog/libnativeloader/include -I$(ROOT)/vendor/libbpf/src -I$(ROOT)/vendor/libbpf/include/uapi $(ROOT)/kprog/test/trusted_service_client.cpp $(ROOT)/runner/build-llvmbpf/native_loader/libnative_loader.a $(ROOT)/runner/build-llvmbpf/vendor/libbpf/pic-obj/libbpf.a -lelf -lz -lzstd -ldl -o $(BASE)/verified-loader/trusted-service-client
