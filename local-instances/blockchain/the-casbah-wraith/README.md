# The Casbah Wraith — local blockchain instance

The original challenge gave a provider RPC URL, a private key and a deployed
`Setup` contract. This folder starts a local Anvil chain and deploys the same
contracts with the same 10 ether prize, so the exploit can be replayed.

## Run

```bash
docker compose up --build
```

The container starts Anvil on port 8545 and deploys `Setup`. It prints the
local `RPC_URL`, `PRIVKEY`, `SETUP` address and player wallet address.

## Attack

In a second terminal:

```bash
docker compose exec casbah ./attack.sh
```

Expected final output:

```
isSolved = true
target balance = 0
```

## Manual replay

If you have Foundry installed on the host, source the values printed by the
container and follow the original writeup steps:

```bash
export RPC_URL=http://localhost:8545
export PK=<PRIVKEY printed by container>
export SETUP=<SETUP printed by container>
export TARGET=$(cast call $SETUP "TARGET()(address)" --rpc-url $RPC_URL)
```

Deploy `src/Exploit.sol` and call `attack()` exactly as in the writeup.

## Notes

- `solc = "0.8.38"` is pinned deliberately: the overlapping recursive struct
  copy bug exists through 0.8.38 and is fixed in 0.8.39.
- The private key shown is Anvil's well-known development key. It is **not** a
  real credential and is only valid on this local chain.
- No real flag is involved: on-chain completion is checked by
  `Setup.isSolved()`.
