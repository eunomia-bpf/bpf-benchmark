# host: spark1
uname -m
date -u
if test -c /dev/kvm; then echo KVM_DEVICE_PRESENT; else echo KVM_DEVICE_ABSENT; fi
sha256sum /home/yunwei37/kprog-arm64/Image
sha256sum /home/yunwei37/kprog-arm64/root/usr/local/bin/native-link
sudo -n docker image inspect kprog-qemu-arm64:24.04 --format '{{.Id}}'
