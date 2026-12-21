#include <stdio.h>
#include <fcntl.h>
#include <unistd.h>

struct user {
    char name[32];
    int admin;
};

static void win(void) {
    char buf[128];
    int fd = open("flag.txt", O_RDONLY);
    ssize_t n = read(fd, buf, sizeof(buf));
    if (n > 0) write(1, buf, n);
    _exit(0);
}

int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
    puts(" ___       _         ___       __");
    puts("| _ ) __ _| |__ _  _| _ ) ___ / _|");
    puts("| _ \\/ _` | '_ \\ || | _ \\/ _ \\  _|");
    puts("|___/\\__,_|_.__/\\_, |___/\\___/_|");
    puts("                |__/");
    puts("");
    struct user u = {0};

    printf("Name: ");
    read(0, u.name, 48);

    if (u.admin)
        win();
    puts("Admins only.");
    return 0;
}
