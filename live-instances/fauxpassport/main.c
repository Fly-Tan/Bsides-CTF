#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <fcntl.h>

#define MAX_BAGS 16
#define MAX_SIZE 0x70

char  *bags[MAX_BAGS];
size_t sizes[MAX_BAGS];

struct {
    char name[8];
    unsigned long stamp;
    char destination[8];
    unsigned long cleared;
} __attribute__((aligned(16))) passport;

unsigned long read_num() {
    char buf[32] = {0};
    for (int i = 0; i <= 30; i++) {
        if (read(0, &buf[i], 1) != 1) exit(0);
        if (buf[i] == '\n') break;
    }
    return strtoul(buf, NULL, 0);
}

unsigned long get_idx() {
    printf("Index: ");
    unsigned long idx = read_num();
    if (idx >= MAX_BAGS) {
        puts("[-] No such bag.");
        exit(1);
    }
    return idx;
}

void sign_passport() {
    printf("Name: ");
    for (int i = 0; i <= 8; i++) {
        if (read(0, &passport.name[i], 1) != 1) break;
        if (passport.name[i] == '\n') {
            passport.name[i] = 0;
            break;
        }
    }
    puts("[+] Signed.");
}

void draw_passport() {
    puts("  .------------------------------.");
    puts("  |  FAUX PASSPORT          DZ   |");
    printf("  |  .---.  Name  : %-13.13s|\n", passport.name);
    printf("  |  |o o|  Stamp : %-#13lx|\n", passport.stamp);
    printf("  |  | - |  Dest  : %-13.8s|\n", passport.destination);
    printf("  |  '---'  Status: %-13s|\n", passport.cleared == 0x1337 ? "CLEARED" : "NOT CLEARED");
    puts("  '------------------------------'");
}

void declare_bag() {
    unsigned long idx = get_idx();
    printf("Size: ");
    unsigned long size = read_num();
    if (size == 0 || size > MAX_SIZE) {
        puts("[-] Bag too big, pay the taxes.");
        return;
    }
    bags[idx] = malloc(size);
    sizes[idx] = size;
    printf("Contents: ");
    read(0, bags[idx], size);
    printf("[+] Bag %lu declared.\n", idx);
}

void drop_bag() {
    unsigned long idx = get_idx();
    free(bags[idx]);
    puts("[+] Bag dropped.");
}

void cross_border() {
    if (passport.cleared != 0x1337) {
        puts("[-] Not cleared. Back of the queue.");
        return;
    }
    char flag[128] = {0};
    int fd = open("flag.txt", O_RDONLY);
    if (fd < 0) {
        puts("[-] flag.txt missing, contact an admin");
        exit(1);
    }
    read(fd, flag, sizeof(flag) - 1);
    printf("[+] Welcome to Algeria! %s\n", flag);
    exit(0);
}

int main() {
    setvbuf(stdin, NULL, _IONBF, 0);
    setvbuf(stdout, NULL, _IONBF, 0);

    puts("    ______                 ____                                   __");
    puts("   / ____/___ ___  ___  __/ __ \\____ _______________  ____  _____/ /_");
    puts("  / /_  / __ `/ / / / |/_/ /_/ / __ `/ ___/ ___/ __ \\/ __ \\/ ___/ __/");
    puts(" / __/ / /_/ / /_/ />  </ ____/ /_/ (__  |__  ) /_/ / /_/ / /  / /_");
    puts("/_/    \\__,_/\\__,_/_/|_/_/    \\__,_/____/____/ .___/\\____/_/   \\__/");
    puts("                                            /_/");
    puts("");
    draw_passport();
    puts("Welcome to the borders!");

    while (1) {
        puts("\n1. Sign passport\n2. Show passport\n3. Declare bag\n4. Drop bag\n5. Cross border");
        printf("> ");
        switch (read_num()) {
            case 1: sign_passport(); break;
            case 2: draw_passport(); break;
            case 3: declare_bag();   break;
            case 4: drop_bag();      break;
            case 5: cross_border();  break;
            default: puts("?");
        }
    }
}
