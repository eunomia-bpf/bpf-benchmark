/* Emit registered kfunc declarations from the canonical kernel's actual BTF. */
#include <bpf/btf.h>
#include <bpf/libbpf.h>
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void print_type(void *context, const char *format, va_list arguments)
{
    (void)context;
    vprintf(format, arguments);
}

int main(int argc, char **argv)
{
    if (argc != 2) return 1;
    struct btf *types = btf__parse(argv[1], NULL);
    long error = libbpf_get_error(types);
    if (error) {
        fprintf(stderr, "parse canonical BTF: %s\n", strerror(-error));
        return 1;
    }
    struct btf_dump *dump = btf_dump__new(types, print_type, NULL, NULL);
    if (!dump) {
        perror("create BTF declaration emitter");
        btf__free(types);
        return 1;
    }
    char *name = NULL;
    size_t capacity = 0;
    int status = 0;
    while (getline(&name, &capacity, stdin) >= 0) {
        name[strcspn(name, "\n")] = 0;
        char *flags = strchr(name, '\t');
        int implicit_aux = 0;
        if (flags) { *flags++ = 0; implicit_aux = !strcmp(flags, "1"); }
        int id = btf__find_by_name_kind(types, name, BTF_KIND_FUNC);
        /* Source registrations for disabled features/modules have no entry
         * in this kernel's BTF, and therefore contribute no declaration. */
        if (id == -ENOENT) continue;
        if (id < 0) {
            fprintf(stderr, "find BTF function %s: %s\n", name, strerror(-id));
            status = 1;
            break;
        }
        const struct btf_type *function = btf__type_by_id(types, id);
        int declaration_type = function->type;
        if (implicit_aux) {
            /* KF_IMPLICIT_ARGS supplies the trailing bpf_prog_aux in the
             * verifier; BPF source declares only the explicit parameters. */
            int original_proto = function->type;
            const struct btf_type *proto = btf__type_by_id(types, original_proto);
            unsigned count = btf_vlen(proto);
            if (!count) { status = 1; break; }
            declaration_type = btf__add_func_proto(types, proto->type);
            if (declaration_type < 0) { status = 1; break; }
            for (unsigned i = 0; i + 1 < count; i++) {
                proto = btf__type_by_id(types, original_proto);
                const struct btf_param param = btf_params(proto)[i];
                char *param_name = strdup(btf__name_by_offset(types, param.name_off));
                if (!param_name) { perror("copy BTF parameter"); status = 1; break; }
                int result = btf__add_func_param(types, param_name, param.type);
                free(param_name);
                if (result) { status = 1; break; }
            }
            if (status) break;
        }
        struct btf_dump_emit_type_decl_opts options = {
            .sz = sizeof(options), .field_name = name,
        };
        printf("extern ");
        int result = btf_dump__emit_type_decl(dump, declaration_type, &options);
        if (result) {
            fprintf(stderr, "emit BTF function %s: %s\n", name, strerror(-result));
            status = 1;
            break;
        }
        printf(" __weak __ksym;\n");
    }
    if (ferror(stdin) || ferror(stdout)) {
        perror("BTF declaration stream");
        status = 1;
    }
    free(name);
    btf_dump__free(dump);
    btf__free(types);
    return status;
}
