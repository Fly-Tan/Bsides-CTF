void gadgets() {
    __asm__("pop %rdi; ret");
}

void vuln() {
    char buf[40];
    printf("Name: ");
    read(0, buf, 41);
    printf("Hello, %s\n", buf);
    puts("We lost our library. Can you find it?");
    printf("> ");
    read(0, buf, 0x200);
    puts("Not found.");
}
