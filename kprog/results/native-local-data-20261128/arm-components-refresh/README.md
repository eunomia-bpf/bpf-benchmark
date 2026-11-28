The existing ARM context compiler, cross native linker and loader rebuilt
successfully at 22:51:13Z from the common source after the six-app x86 handoff.
All four build/strip commands returned 0; all three products are AArch64 ELF
files. `controller.json` records the exact commands, source revision and sizes;
the four logs retain their output.

The build used CPUs 16 and 18, a 48 GiB address-space limit and at most two
build workers under the image lock. The x86 image ID remains `4ac11a36f634`.
No native P objects, kernel, runtime image, exported root or guest changed.
ARM image refresh, root activation and the frozen six-app TCG check follow.
