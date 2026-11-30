FROM bpf-benchmark/runner-runtime:arm64
COPY --from=verifyroot /workspaces/repository/kprog /workspaces/repository/kprog
COPY --from=verifyroot /workspaces/repository/kinsn/module/include /workspaces/repository/kinsn/module/include
COPY --from=verifyroot /workspaces/repository/vendor/libbpf /workspaces/repository/vendor/libbpf
COPY --from=verifyroot /workspaces/repository/runner/build-arm64-llvmbpf/native_loader /workspaces/repository/runner/build-arm64-llvmbpf/native_loader
COPY --from=verifyroot /workspaces/.agent-state/kprog-ck/verified-module/arm64 /workspaces/.agent-state/kprog-ck/verified-module/arm64
COPY --from=verifyroot /usr/lib/python3/dist-packages/elftools /usr/lib/python3/dist-packages/elftools
COPY --from=verifyroot /qemu-verify-init /qemu-verify-init
