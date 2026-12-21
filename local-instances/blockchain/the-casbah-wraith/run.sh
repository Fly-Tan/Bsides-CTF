#!/bin/sh
set -e

PK="0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"
RPC="http://127.0.0.1:8545"

anvil --host 0.0.0.0 --port 8545 --silent > /tmp/anvil.log 2>&1 &
ANVIL_PID=$!

# Wait for anvil to accept connections.
i=0
while ! cast chain-id --rpc-url "$RPC" >/dev/null 2>&1; do
  i=$((i+1))
  [ "$i" -gt 30 ] && { cat /tmp/anvil.log; exit 1; }
  sleep 1
done

forge create src/Setup.sol:Setup \
  --rpc-url "$RPC" \
  --private-key "$PK" \
  --value 10ether \
  --broadcast > /tmp/deploy.log 2>&1

SETUP=$(awk '/Deployed to:/{print $3}' /tmp/deploy.log | tail -1)
if [ -z "$SETUP" ]; then
  cat /tmp/deploy.log
  exit 1
fi

cat > /app/instance.env <<ENV
RPC_URL=$RPC
PRIVKEY=$PK
SETUP=$SETUP
WALLET_ADDR=0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266
ENV

echo "Local Casbah instance ready."
echo "RPC_URL=$RPC"
echo "SETUP=$SETUP"
echo "Wallet=0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266"
cat /app/instance.env

wait "$ANVIL_PID"
