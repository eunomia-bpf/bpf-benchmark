  %finite_packet_read = call i64 asm sideeffect "if $2 == $3 goto +2\0A$0 = *(u32 *)($1 + $5)\0Agoto +1\0A$0 = *(u32 *)($1 + $4)", "=&r,r,r,i,i,i,~{memory}"(i64 %packet_data, i64 %29570, i64 0, i64 26, i64 30), !dbg !5245
  %29574 = trunc i64 %finite_packet_read to i32, !dbg !5242
