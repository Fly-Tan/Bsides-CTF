#define _(s) gettext(s)
#define TOKEN_FILE "/root/flag.txt"

int main(int argc, char **argv) {
  setvbuf(stdout, NULL, _IONBF, 0);
  setlocale(LC_ALL, "");
  bindtextdomain("labtoken", "/usr/share/locale");
  textdomain("labtoken");
  ...
  if (!strcmp(argv[1], "status")) {
    char token[128] = {0};
    FILE *f = fopen(TOKEN_FILE, "r");
    if (!f) { perror("cannot read the lab token"); return 1; }
    if (!fgets(token, sizeof token, f)) token[0] = 0;
    fclose(f);
    token[strcspn(token, "\n")] = 0;

    // only ever show the first 8 characters
    printf(_("Lab token: %.8s******** (redacted)\n"), token);
    return 0;
  }
  ...
}
