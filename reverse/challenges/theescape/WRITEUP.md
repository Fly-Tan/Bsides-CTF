# 03 — TheEscape (Reverse + Crypto, Medium)

**Flag:** `shellmates{n0_r04dbl0ck_st0ps_th3_cr3w}`

> We do **not** need to actually play the driving game. The flag is decrypted at the finish line with an AES-GCM key that is built from four fixed radio packets. We can rebuild that key directly from the source.

---

## 1. The challenge

We get a Pygame driving game (`challenges/theescape_game.py`). You drive to Dock 4 while a police car chases you. At the exit, the game decrypts and prints the flag:

```python
if self.distance >= EXIT_AT:
    cipher = AES.new(bytes(self.radio_key), AES.MODE_GCM, nonce=NONCE)
    self.flag = cipher.decrypt_and_verify(MESSAGE, MAC).decode()
    print(self.flag)
```

The AES key is `radio_key`, built while driving past four "cameras". Each camera transmits a 4-byte packet that is XOR-decoded using a **rolling channel** value.

## 2. The idea (explain it like a kid)

Imagine you pass four radio towers. Each tower broadcasts a scrambled 4-letter message. To unscramble each letter, you XOR it with a secret "channel number". After each letter, the channel number **changes** based on the letter you just decoded and the tower's mile marker.

The game does this automatically as you drive by. But the packets, mile markers, and starting channel are all **hard-coded in the source**. So we can just run the same unscrambling math ourselves, collect the 16 decoded bytes, and use them as the AES key. No driving skill required.

## 3. The relevant source

```python
CAMERAS = (
    (440, "DINER", "f3a9734c"),
    (1180, "ARCADE", "4f539024"),
    (1970, "MOTEL", "2ddc4d70"),
    (2770, "DOCKS", "e7480790"),
)
NONCE  = bytes.fromhex("09d18e85ac819bb7d61b59ea")
MESSAGE = bytes.fromhex("22597ff7...b2dc4a2a171cbb3edbb")
MAC     = bytes.fromhex("ff41814158f595d082bb91be17d81616")

def receive(packet, milepost, channel):
    fragment = bytearray()
    for byte in bytes.fromhex(packet):
        value = byte ^ channel       # decode with current channel
        fragment.append(value)
        channel = (value + milepost) & 255   # channel rolls forward
    return fragment, channel
```

The `channel` starts at `0x6d` and carries over from one camera to the next.

## 4. Step-by-step solution

```python
from Crypto.Cipher import AES

CAMERAS = (
    (440,  "f3a9734c"),
    (1180, "4f539024"),
    (1970, "2ddc4d70"),
    (2770, "e7480790"),
)
NONCE   = bytes.fromhex("09d18e85ac819bb7d61b59ea")
MESSAGE = bytes.fromhex("22597ff779f847e7e3124e86de59f41242a5569b09ccebb970ead9a6885b2dc4a2a171cbb3edbb")
MAC     = bytes.fromhex("ff41814158f595d082bb91be17d81616")

def receive(packet, milepost, channel):
    fragment = bytearray()
    for byte in bytes.fromhex(packet):
        value = byte ^ channel
        fragment.append(value)
        channel = (value + milepost) & 255
    return fragment, channel

radio_key = bytearray()
channel = 0x6d
for mile, packet in CAMERAS:
    frag, channel = receive(packet, mile, channel)
    radio_key.extend(frag)

cipher = AES.new(bytes(radio_key), AES.MODE_GCM, nonce=NONCE)
flag = cipher.decrypt_and_verify(MESSAGE, MAC).decode()
print(flag)
```

Output: `shellmates{n0_r04dbl0ck_st0ps_th3_cr3w}`

## 5. Under the hood

- **XOR (`^`)** is a reversible operation: `a ^ b ^ b = a`. So if you know the channel (`b`), you can recover the original byte.
- The channel is **chained**: each decoded byte updates it. This is a mini stream cipher. Because we know the starting channel and all mileposts, the whole chain is deterministic — no brute force needed.
- AES-GCM needs three things: key, nonce, and a MAC (authentication tag). All are in the source. `decrypt_and_verify` checks the MAC and only returns plaintext if it is valid.

## 6. Why "no roadblock stops the crew"

The flag text is a joke: the intended solution skips the roadblock, the police chase, and all the driving — you "escape" simply by reading the source and reproducing the key derivation offline.

## 7. Complete workflow

1. Find where the flag is decrypted (`AES.new(...MODE_GCM...)`).
2. Identify where the key comes from (`radio_key`, built by `receive()`).
3. Note the hard-coded packets, mileposts, and initial channel.
4. Re-implement `receive()` and rebuild the key.
5. Decrypt + verify with the given nonce/MAC.

## 8. Lesson learned

- If a secret is derived entirely from constants in the source, it is not secret — reimplement the derivation offline.
- Chained XOR is only as strong as the secrecy of the initial state; here the initial channel `0x6d` is written in the code.
