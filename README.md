# BSides Algiers 2026 CTF Writeups

Solved challenges and step-by-step explanations by **Fly-Tan**.

## Solved challenges

| Challenge | Category | Points | Status | Writeup |
| --- | --- | ---: | --- | --- |
| The Casbah Wraith | Blockchain / Solidity | 500 | Solved | [Writeup](blockchain/the-casbah-wraith/README.md) |

> **Note:** The challenge title in the source files is `The Casbah Wraith`. Some CTF pages spell it `The Casbah Wraith` as well; the contract comments use `The Casbah Wraith`.

## Repository layout

```text
blockchain/the-casbah-wraith/
├── README.md                  # full beginner-friendly writeup
├── challenge/
│   ├── Setup.sol              # original challenge setup contract
│   └── CasbahCrypt.sol        # original vulnerable target contract
└── exploit/
    └── Exploit.sol            # final working exploit contract
```

## Security note

Never commit real credentials:

- RPC URLs containing instance tokens
- Private keys or mnemonics
- GitHub personal access tokens
- Session cookies

Use placeholders such as `<RPC_URL>`, `<PRIVATE_KEY>`, and `<SETUP_ADDRESS>` in writeups, exactly as done here.
