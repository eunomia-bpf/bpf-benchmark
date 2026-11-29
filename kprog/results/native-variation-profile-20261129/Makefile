SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c

.PHONY: preflight profile retry-otel chain recover-native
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

recover-native:
	vng --console-client 65062 --remote-cmd 'python3 /workspaces/repository/kprog/results/native-variation-profile-20261129/observe_work.py /workspaces/repository/corpus/results/x86_kvm_corpus_20261129_175424_994625 /workspaces/repository/kprog/results/native-variation-profile-20261129/tetragon-once/native-recovery post_rejit'
