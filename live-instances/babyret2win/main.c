#include <stdio.h>
#include <fcntl.h>
#include <unistd.h>

static void win(void) {
    char buf[128];
    int fd = open("flag.txt", O_RDONLY);
    ssize_t n = read(fd, buf, sizeof(buf));
    if (n > 0) write(1, buf, n);
    _exit(0);
}

static void vuln(void) {
    char name[32];
    printf("Name: ");
    read(0, name, 0x100);
    puts("Bye.");
}

int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
    puts(" ___       _         ___     _   _____      ___");
    puts("| _ ) __ _| |__ _  _| _ \\___| |_|_  ) \\    / (_)_ _");
    puts("| _ \\/ _` | '_ \\ || |   / -_)  _|/ / \\ \\/\\/ /| | ' \\");
    puts("|___/\\__,_|_.__/\\_, |_|_\\___|\\__/___| \\_/\\_/ |_|_||_|");
    puts("                |__/");
    puts("");
    vuln();
    return 0;
}
