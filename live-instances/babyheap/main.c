#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <unistd.h>

struct account {
    char user[16];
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
    puts(" ___       _         _  _");
    puts("| _ ) __ _| |__ _  _| || |___ __ _ _ __");
    puts("| _ \\/ _` | '_ \\ || | __ / -_) _` | '_ \\");
    puts("|___/\\__,_|_.__/\\_, |_||_\\___\\__,_| .__/");
    puts("                |__/              |_|");
    puts("");

    char *bio = malloc(0x20);
    struct account *acc = malloc(sizeof(struct account));
    strcpy(acc->user, "guest");

    printf("Bio: ");
    read(0, bio, 0x100);

    printf("Logged in as: %s\n", acc->user);
    if (strcmp(acc->user, "admin") == 0)
        win();
    puts("Admins only.");
    return 0;
}
