SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
ROOT := /workspaces/repository
OUTPUT ?= /workspaces/kprog-raw/perf/verification-native-p-20261130
KERNEL := /workspaces/.agent-state/kprog-ck/build-x86/arch/x86/boot/bzImage

.PHONY: control
control:
	install -d "$(OUTPUT)"
	date -u +%FT%TZ > "$(OUTPUT)/started"
	exec 9>/workspaces/.agent-state/kprog-lanes/locks/image; flock -n -s 9; \
	status=0; taskset -c 16-19 vng --run "$(KERNEL)" \
		--cwd "$(ROOT)" --rwdir "$(ROOT)" --rwdir "$(OUTPUT)" \
		--overlay-rwdir /tmp --overlay-rwdir /run --overlay-rwdir /usr/local \
		--disable-monitor --cpus 2 --memory 4G \
		--append 'loglevel=4 panic=30 oops=panic' \
		--exec 'python3 $(ROOT)/kprog/results/verification-native-p-20261130/control_guest.py $(OUTPUT)' \
		> "$(OUTPUT)/guest.log" 2>&1 || status=$$?; \
	printf '%s\n' "$$status" > "$(OUTPUT)/exit-code"; \
	date -u +%FT%TZ > "$(OUTPUT)/finished"; exit $$status
