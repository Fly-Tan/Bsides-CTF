# 1. Extract the memory dump
7z x memdump.zip

# 2. Identify the OS and processes
vol -f memory.dmp windows.info
vol -f memory.dmp windows.pslist
vol -f memory.dmp windows.cmdline

# 3. Dump Paint's process memory (PID 5600 here)
vol -f memory.dmp windows.memmap --pid 5600 --dump

# 4. Inspect Paint's VADs for large private bitmap buffers
vol -f memory.dmp windows.vadinfo --pid 5600

# 5. Extract a buffer using the memmap log's VA -> file-offset mapping,
#    then use autocorrelation to find the pixel stride.
#    For this dump: stride = 1575, 32 bpp, bottom-up DIB.

# 6. Render at width 1575, flip vertically, read the flag.
