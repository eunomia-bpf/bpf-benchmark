# ARM source-level ABI observations

Static retained run9 P only; not a partition of installed native bytes.

| P entry | P bytes | Stack-pair instructions | Predicted NOP bytes under common strip rule | Retained pair bytes |
|---|---:|---:|---:|---:|
| tracepoint__raw_syscalls__sys_exit | 132 | 4 | 8 | 8 |
| generic_tracepoint_event | 11116 | 77 | 16 | 292 |

Kernel native wrapper: five STP plus five LDP =40instruction bytes and80bytes of stack slots. Tail-call lowering explicitly consumes that80byte layout. No isolated save reduction is inferred safe.
