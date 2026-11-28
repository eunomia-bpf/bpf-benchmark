# Native byte-region binding retained by actual caller frames

A Region records exact source/native readable and writable permissions and byte
loads for one explicitly supplied physical interval. Address arithmetic wraps;
initialized native bytes match defined source values, and uninitialized bytes
match Vundef. Native data is never synthesized from missing source loads.

The frame theorem transports those bindings with exact raw caller frames. It
defines no ISA operation and assumes no native whole-state relation. Mapping
coverage, alias admissibility, private-stack initialization and loaded text/global
addresses remain separate obligations.
