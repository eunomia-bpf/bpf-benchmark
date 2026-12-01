#!/usr/bin/env python3
"""Adapt module/arm64/bpf_arm64_native_lab.c of bd6fae74be to the one kernel (kernel/bpf/core.c bpf_native_image_arm,
BPF_F_NATIVE_IMAGE, arch/arm64/net/bpf_jit_comp.c bpf_native_jit): no kfunc/kinsn registration (the kernel has no kinsn
descriptors); the chunks uploaded through blob<N> are concatenated and armed for the writing task when the callee-saved
mask is written to "arm". The same change 3aa496416b made to the x86 module. Usage: port_module.py SRC_DIR"""
import re, sys
p = sys.argv[1] + '/module/arm64/bpf_arm64_native_lab.c'
s = open(p).read()
def cut(a, b, repl=''):
    global s
    i = s.index(a); j = s.index(b, i)
    s = s[:i] + repl + s[j:]
# header comment
cut(' * BpfReJIT arm64 native-code lab kinsn.', '#include <linux/capability.h>', ''' * BpfReJIT arm64 native-code lab.
 *
 * Test-only: userspace uploads a program's linked AArch64 bytes as chunks blob0..blobN-1 (at most 256 bytes each), then
 * writes the callee-saved mask to "arm". The module arms the concatenated image for the writing task
 * (bpf_native_image_arm); that task's next BPF_PROG_LOAD with BPF_F_NATIVE_IMAGE binds it and the arm64 JIT emits it
 * in place of the loaded program: stock prologue, the image, stock epilogue.
 *
 * Safety: the image runs without verifier guarantees. Do not load on production kernels.
 *
 * ABI the image respects: it falls through to the stock epilogue; mask bits 0..3 ask the JIT frame to save x19..x22.
 */

''')
s = s.replace('#include "kinsn_common.h"\n', '#include <linux/bpf_native.h>\n#include <linux/string.h>\n')
s = s.replace('#include <linux/uaccess.h>\n#include <linux/unaligned.h>\n', '#include <linux/uaccess.h>\n')
# chunk size comment
cut('/*\n * arch/arm64/net/bpf_jit_comp.c currently allows', '#define NATIVE_LAB_MAX_BLOB_BYTES', '/* Userspace uploads a program as consecutive chunks of at most this size. */\n')
# kfunc defs, payload decode, instantiate, emit, desc, descs
cut('__bpf_kfunc_start_defs();', 'struct blob_file_priv {', '''static u32 callee_saved_mask;

/* Arm the concatenation of the uploaded chunks for the calling task. The caller holds blobs_lock. */
static int native_lab_arm(void)
{
	struct bpf_native_image *image;
	size_t len = 0, off = 0;
	u8 *bytes;
	u32 i;

	for (i = 0; i < NATIVE_LAB_MAX_BLOBS && blobs[i].bytes; i++)
		len += blobs[i].len;
	if (!len)
		return -ENOENT;
	image = kzalloc(sizeof(*image), GFP_KERNEL);
	bytes = kvmalloc(len, GFP_KERNEL);
	if (!image || !bytes) {
		kfree(image);
		kvfree(bytes);
		return -ENOMEM;
	}
	for (i = 0; i < NATIVE_LAB_MAX_BLOBS && blobs[i].bytes; i++) {
		memcpy(bytes + off, blobs[i].bytes, blobs[i].len);
		off += blobs[i].len;
	}
	image->bytes = bytes;
	image->len = len;
	image->callee_saved_mask = callee_saved_mask;
	bpf_native_image_arm(image);
	return 0;
}

''')
# arm file before map_ptr_open
arm = '''/* "arm": write the callee-saved mask after the last chunk. */
static ssize_t arm_write(struct file *file, const char __user *ubuf,
			 size_t len, loff_t *ppos)
{
	u32 mask;
	int err;

	if (!capable(CAP_SYS_ADMIN))
		return -EPERM;
	err = kstrtou32_from_user(ubuf, len, 0, &mask);
	if (err)
		return err;
	if (mask & ~NATIVE_LAB_ABI_MASK)
		return -EINVAL;
	mutex_lock(&blobs_lock);
	callee_saved_mask = mask;
	err = native_lab_arm();
	mutex_unlock(&blobs_lock);
	return err ? err : len;
}

static const struct file_operations arm_fops = {
	.owner = THIS_MODULE,
	.write = arm_write,
	.llseek = default_llseek,
};

'''
s = s.replace('static int map_ptr_open(', arm + 'static int map_ptr_open(', 1)
s = s.replace('\tdebugfs_create_file("map_value_ptr", 0600, debugfs_root, NULL,\n\t\t\t    &map_value_ptr_fops);\n',
 '\tdebugfs_create_file("map_value_ptr", 0600, debugfs_root, NULL,\n\t\t\t    &map_value_ptr_fops);\n\tdebugfs_create_file("arm", 0200, debugfs_root, NULL, &arm_fops);\n')
cut('static const struct btf_kfunc_id_set', 'static void __exit bpf_arm64_native_lab_exit', '''static int __init bpf_arm64_native_lab_init(void)
{
	return bpf_arm64_native_lab_debugfs_init();
}

''')
s = s.replace('BpfReJIT arm64 native-code lab kinsn (test only;', 'BpfReJIT arm64 native-code lab (test only;')
open(p, 'w').write(s)
