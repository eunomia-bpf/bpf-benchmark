.PHONY: measure census native-link-test
measure:
	taskset -c 16,18 prlimit --as=51539607552 -- python3 measure.py $(STAGE)

census:
	taskset -c 16,18 prlimit --as=51539607552 -- python3 measure.py $(STAGE) --census-only

native-link-test:
	taskset -c 16,18 prlimit --as=51539607552 -- cargo test --manifest-path /workspaces/repository/kprog/x86/native_lab/native_link/Cargo.toml --release -j 1 -- --nocapture
