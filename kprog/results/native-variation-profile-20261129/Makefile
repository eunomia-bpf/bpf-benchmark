SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c

.PHONY: preflight profile retry-otel chain profile-fixed analyse archive chains
preflight:
	/workspaces/.agent-state/kprog-ck/perf-tool/perf stat -a -C 16-19 -e cpu_atom/cycles/ -- sleep 0.1

profile:
	python3 profile.py

retry-otel:
	test ! -e otel-retry
	install -d otel-retry/logs
	@rc=0; flock -s /workspaces/.agent-state/kprog-lanes/locks/image \
	  flock -x /workspaces/.agent-state/kprog-lanes/locks/batch \
	  make -f /workspaces/repository/kprog/perf/one-image/Makefile check \
	  ORDER=otelcol-ebpf-profiler/profiling CPUS=16-19 \
	  LOGS=/workspaces/repository/kprog/results/native-variation-profile-20261129/otel-retry/logs \
	  VNG_FLAGS=--verbose > otel-retry/make.log 2>&1 || rc=$$?; \
	  printf '%s rc=%s\n' "$$(date -u +%FT%TZ)" "$$rc" > otel-retry/ended.txt; exit "$$rc"

chain:
	$(MAKE) retry-otel
	$(MAKE) profile

profile-fixed:
	python3 profile.py tetragon-work-fixed

analyse:
	python3 analyse.py

archive:
	python3 archive.py

chains:
	python3 chains.py
