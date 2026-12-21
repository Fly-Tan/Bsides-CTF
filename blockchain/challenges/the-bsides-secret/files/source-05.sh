TARGET='0xEE5dC8aB994C8A1f06793B570de33B861cf37221'

cast storage --rpc-url "$RPC" "$TARGET" 0
# 0x1c1aa3904c1f8735a61e5bbfa63fc4cd023813439c25280d6f1366e24112dccc  -> encryptedFlag

cast storage --rpc-url "$RPC" "$TARGET" 1
# 0x64f1e50dc595df8beb7ba7bde64a40c3fdf604a1795a21245e1475ef75032941  -> hashedFlag

cast storage --rpc-url "$RPC" "$TARGET" 2
# 0x0000000000000000000000004223bc359adf82ee38e671e3a48123dab3d1623c  -> solver (already set!)
