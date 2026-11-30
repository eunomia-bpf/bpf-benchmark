"""Add source-derived optional SMC types to the canonical CO-RE test header.

Canonical BTF lacks these disabled features. The standalone metadata object
uses the same kernel source/config plus compile-only SMC defines. It supplies
optional test declarations; runtime CO-RE still uses the canonical BTF.
"""
import difflib
import json
from pathlib import Path
import sys
base = Path('/workspaces/.agent-state/kprog-ck/kernel-selftests-x86')
header = base / 'tools/include/vmlinux.h'
original = header.read_text()
optional = (base / 'smc-types/vmlinux.h').read_text()
out = Path(sys.argv[1]) / 'smc-header'
out.mkdir(parents=True, exist_ok=True)
def block(text, name):
    start = text.index('struct ' + name + ' {')
    opened = text.index('{', start)
    depth = 1
    end = opened + 1
    while depth:
        if text[end] == '{': depth += 1
        elif text[end] == '}': depth -= 1
        end += 1
    end = text.index(';', end) + 1
    return start, end, text[start:end]
start, end, old_net = block(original, 'net')
new_net = block(optional, 'net')[2]
smc = '\n\n'.join(block(optional, name)[2] for name in ('smc_hs_ctrl', 'netns_smc'))
marker = '/* Optional SMC declarations from canonical kernel source; runtime CO-RE uses canonical BTF. */\n'
prior = original.find(marker)
if prior >= 0:
    start = prior
updated = original[:start] + (marker + 'struct tcp_sock;\nstruct inet_request_sock;\n' + smc + '\n\n' + new_net) + original[end:]
(out / 'net-header.patch').write_text(''.join(difflib.unified_diff(old_net.splitlines(True), new_net.splitlines(True), fromfile='canonical-BTF-net', tofile='source-SMC-test-net')))
(out / 'smc-declarations.h').write_text(smc + '\n')
header.write_text(updated)
record = dict(canonical_btf='/workspaces/.agent-state/kprog-ck/build-x86/vmlinux',
    optional_metadata=str(base / 'smc-types/smc_types.o'),
    kernel_sources=['include/net/smc.h', 'include/net/net_namespace.h', 'include/net/netns/smc.h'],
    compile_only_defines=['CONFIG_SMC=1', 'CONFIG_SMC_HS_CTRL_BPF=1'],
    generated_header=str(header), kernel_feature_change=False,
    scope='Optional test-header type declarations only; stock source stays intact, runtime CO-RE and suite skips use canonical kernel.')
(out / 'record.json').write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps(record))
