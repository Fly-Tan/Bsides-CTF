# Lastmission

## Challenge description

> One last job, Rockey. The crew made the ferry. Find the flag in the dockside photo.
>
> On an x86-64 Linux desktop, make the AppImage executable and launch it. For the bench copy, run it with `--appimage-extract`. Inside, the technician packed `usr/bin/LastMission` with stock UPX and kept the function names.
>
> Author: t4k1

The README inside the AppImage says:

> Record six actions first. Then recover the frame.

The program is a tiny "video recorder" with three cameras, a rewind key, and an infrared light. If the six actions are in the right order, it decrypts a photo. The flag is written on that photo.

> This description is quoted from the original challenge. The full solution is in [WRITEUP.md](WRITEUP.md).

> Reference: https://marouanemess.github.io/ctf-writeups/categories/rev.html
