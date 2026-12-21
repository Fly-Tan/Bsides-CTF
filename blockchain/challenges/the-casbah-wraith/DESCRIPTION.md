# The Casbah Wraith

## Challenge description

> Shellmates' event reserve is locked inside an on-chain Casbah archive.  
> Verify the archive's protections and recover the funds.

The challenge gives two contracts:

- `Setup.sol` — deploys the target with **10 ether** and records the player address as `guest`.
- `CasbahCrypt.sol` — the vault. It stores a tree of `Tomb` structs and only sends the ether to `guest` if you can reach the correct tomb and remove its protections.

The solve condition is in `Setup.sol`:

```solidity
function isSolved() external view returns (bool) {
    return address(TARGET).balance == 0;
}
```

So the goal is to make the target contract send all 10 ether to the player.

> This description is quoted from the original challenge. The full solution is in [WRITEUP.md](WRITEUP.md).
