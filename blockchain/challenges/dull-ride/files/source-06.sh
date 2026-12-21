RPC='https://.../ed706521-...?token=...'
SETUP='0x45544cd4B98a3ac888c39AaCDC06c6aa418ad9d6'

# Fetch the Guess contract address
cast call --rpc-url "$RPC" "$SETUP" 'guessContract()(address)'
# 0x7153627Bf9f66e7481dC34a27940f176E9897001

# Check the initial state
cast call --rpc-url "$RPC" 0x7153627Bf9f66e7481dC34a27940f176E9897001 'solved()(bool)'
# false

# Send the answer 1729 from the player wallet
cast send --rpc-url "$RPC" --private-key "$PRIVKEY" \
  0x7153627Bf9f66e7481dC34a27940f176E9897001 'guess(uint256)' 1729

# Check the result
cast call --rpc-url "$RPC" "$SETUP" 'isSolved()(bool)'
# true
cast storage --rpc-url "$RPC" 0x7153627Bf9f66e7481dC34a27940f176E9897001 0
# 0x...0001  -> bool solved = true
