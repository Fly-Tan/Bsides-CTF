#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
#include <unistd.h>
#include <sys/mman.h>
#include <sys/prctl.h>
#include <linux/filter.h>
#include <linux/seccomp.h>

#define CODE    0x40404000
#define PAGE    0x1000
#define SC_SIZE 0x28

#define DENY(nr) BPF_JUMP(BPF_JMP | BPF_JEQ | BPF_K, (nr), 0, 1), \
                 BPF_STMT(BPF_RET | BPF_K, SECCOMP_RET_KILL_PROCESS)

static void sandbox(void) {
    struct sock_filter filter[] = {
        BPF_STMT(BPF_LD | BPF_W | BPF_ABS, offsetof(struct seccomp_data, nr)),
        BPF_JUMP(BPF_JMP | BPF_JGE | BPF_K, 0x40000000, 0, 1),   /* no x32 ABI */
        BPF_STMT(BPF_RET | BPF_K, SECCOMP_RET_KILL_PROCESS),
        DENY(0),    /* read              */
        DENY(17),   /* pread64           */
        DENY(19),   /* readv             */
        DENY(295),  /* preadv            */
        DENY(327),  /* preadv2           */
        DENY(45),   /* recvfrom          */
        DENY(47),   /* recvmsg           */
        DENY(299),  /* recvmmsg          */
        DENY(278),  /* vmsplice          */
        DENY(2),    /* open              */
        DENY(257),  /* openat            */
        DENY(437),  /* openat2           */
        DENY(85),   /* creat             */
        DENY(303),  /* name_to_handle_at */
        DENY(304),  /* open_by_handle_at */
        DENY(59),   /* execve            */
        DENY(322),  /* execveat          */
        DENY(56),   /* clone             */
        DENY(435),  /* clone3            */
        DENY(57),   /* fork              */
        DENY(58),   /* vfork             */
        DENY(101),  /* ptrace            */
        DENY(157),  /* prctl             */
        DENY(158),  /* arch_prctl        */
        DENY(425),  /* io_uring_setup    */
        DENY(426),  /* io_uring_enter    */
        DENY(427),  /* io_uring_register */
        DENY(428),  /* open_tree         */
        DENY(430),  /* fsopen            */
        DENY(432),  /* fsmount           */
        DENY(433),  /* fspick            */
        BPF_STMT(BPF_RET | BPF_K, SECCOMP_RET_ALLOW),
    };
    struct sock_fprog prog = { .len = sizeof(filter) / sizeof(filter[0]), .filter = filter };

    if (prctl(PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0) || prctl(PR_SET_SECCOMP, SECCOMP_MODE_FILTER, &prog)) {
        puts("sandbox failed");
        exit(1);
    }
}

int main(void) {
    setvbuf(stdin, NULL, _IONBF, 0);
    setvbuf(stdout, NULL, _IONBF, 0);

    puts("  ________   ________________    __      __.__            __");
    puts(" /  _____/  /  |  \\__    ___/___/  \\    /  \\  |__ _____ _/  |_");
    puts("/   __  \\  /   |  |_|    | /  _ \\   \\/\\/   /  |  \\\\__  \\\\   __\\");
    puts("\\  |__\\  \\/    ^   /|    |(  <_> )        /|   Y  \\/ __ \\|  |");
    puts(" \\_____  /\\____   | |____| \\____/ \\__/\\  / |___|  (____  /__|");
    puts("       \\/      |__|                    \\/       \\/     \\/");
    puts("");

    unsigned char *code = mmap((void *)CODE, PAGE, PROT_READ | PROT_WRITE | PROT_EXEC,
                               MAP_PRIVATE | MAP_ANONYMOUS | MAP_FIXED, -1, 0);
    if (code == MAP_FAILED) exit(1);

    printf("Shellcode: ");
    if (read(0, code, SC_SIZE) <= 0) exit(1);

    sandbox();
    ((void (*)(void))code)();
    return 0;
}
