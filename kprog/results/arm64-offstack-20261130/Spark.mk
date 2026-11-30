SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
SPARK_DIR ?= $(CURDIR)
APPS ?= otelcol-ebpf-profiler/profiling bcc/set cilium/agent tetragon/observer tracee/monitor katran
.PHONY: verify
verify:
	install -d "$(SPARK_DIR)/logs"
	printf '%s\n' '$(APPS)' > "$(SPARK_DIR)/root/qemu-verify-apps"
	: > "$(SPARK_DIR)/root/qemu-verify-status"
	qemu-system-aarch64 -M virt,gic-version=host -accel kvm -cpu host -smp 4 -m 8G \
	-nographic -no-reboot -kernel "$(SPARK_DIR)/Image" \
	-fsdev local,id=rootfs,path="$(SPARK_DIR)/root",security_model=none,multidevs=remap \
	-device virtio-9p-device,fsdev=rootfs,mount_tag=/dev/root \
	-append 'console=ttyAMA0 root=/dev/root rootfstype=9p rootflags=trans=virtio,version=9p2000.L,access=any rw init=/qemu-verify-init loglevel=4 panic=30 oops=panic raid=noautodetect' \
	< /dev/null > "$(SPARK_DIR)/logs/verified-$(shell date -u +%Y%m%dT%H%M%SZ).log" 2>&1
	test "$$(cat "$(SPARK_DIR)/root/qemu-verify-status")" = 0
