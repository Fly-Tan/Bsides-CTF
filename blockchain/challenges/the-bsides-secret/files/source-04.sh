RPC='https://.../uuid?token=...'
SETUP='0x...'

cast call --rpc-url "$RPC" "$SETUP" 'TARGET()(address)'
# 0xEE5dC8aB994C8A1f06793B570de33B861cf37221

cast call --rpc-url "$RPC" "$SETUP" 'PLAYER()(address)'
# our WALLET_ADDR

cast call --rpc-url "$RPC" "$SETUP" 'isSolved()(bool)'
# false
