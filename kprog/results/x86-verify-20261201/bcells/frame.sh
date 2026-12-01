for d in /var/tmp/kprog-tmp/bcells/fr/*; do
 o=$d/trusted_x86.bpf.o; [ -f $o ] || continue
 m=$(llvm-objdump-18 -d $o | grep -o 'r10 - 0x[0-9a-f]*' | sed 's/r10 - //' | xargs -n1 printf '%d\n' | sort -n | tail -1)
 echo "$(basename $d) $m"
done
