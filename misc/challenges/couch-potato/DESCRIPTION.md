# couch potato

**Category:** Misc  
**Points:** 343  
**Solves:** 283  
**Author:** d3let3

> Last night Grandpa was watching Avengers: Doomsday on TV. During the ad break
> he got bored, grabbed the remote and went poking around Teletext, and he swears
> he saw the flag on "that page with the hidden bit". Now he can't remember which
> page.
>
> Luckily his paranoid grandson had a logic analyser on the IR receiver and the
> HDMI cable, and a capture card recording Teletext the whole evening. He even
> dug out the TV's service manual.
>
> Find what Grandpa was looking at while Doom took a commercial break.

**Flag format:**

```
flag{...}, all lowercase
```

## Provided files

See [`files/`](files/):

| File | What it is |
|------|------------|
| `living_room.sr` | Sigrok logic-analyser capture (100 kHz, 2 channels: `IR` = probe 1, `CEC` = probe 2). It is a zip archive holding `logic-1-1..3` + `metadata`. |
| `remote_codes.txt` | Section 7.3 of the TV service manual: the RC-5 remote code table (system 0 = TV keys, system 2 = Teletext keys) plus two notes about keys being forwarded over HDMI-CEC. |
| `teletext.t42` | The teletext transport stream recorded from the broadcast: 7 774 packets of 42 bytes (828 page transmissions, 18 unique pages). |

## Hints from the description

- **"the page with the hidden bit"** — the teletext answer pages hide a second
  layer in their block-mosaic characters (sixels), which a normal TV only shows
  as noise or as nothing at all.
- **"logic analyser on the IR receiver and the HDMI cable"** — the `.sr` file
  holds two channels: the remote-control signal and the CEC bus.
- **"the TV's service manual"** — `remote_codes.txt` maps the decoded RC-5
  command numbers to key names.
- **"a capture card recording Teletext"** — `teletext.t42` is the raw transport
  stream, so every subpage is available even the ones Grandpa never reached.

## Solution

See [`WRITEUP.md`](WRITEUP.md) and [`solution/`](solution/).
