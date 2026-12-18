# 02 - CodeCracker

## Challenge description

> Welcome to the crew, Rockey. You said you could crack any safe. Let's see you prove it.
>
> Download both parts, then join them with `cat CodeCracker.part-00 CodeCracker.part-01 > CodeCracker.AppImage` before launching the AppImage.

It is an Electron app: a small web browser wrapped around HTML, CSS, and JavaScript. The screen shows a vault door with three digit wheels.

## Files

| File | Size | What it is |
|------|------|------------|
| `CodeCracker.part-00` | 83,886,080 bytes | First half of the AppImage |
| `CodeCracker.part-01` | 41,591,386 bytes | Second half of the AppImage |
| `CodeCracker.AppImage` | 125,477,466 bytes | Joined AppImage |
| `resources/app.asar` | 543,644 bytes | Electron application archive |
| `src/renderer.js` | 4,319 bytes | The JavaScript that checks the code |

## Tools used

- 7-Zip 26.03
- Python 3.13
- A text editor

## Step-by-step solution

### Step 1: Join the two parts

Exactly as the description says:

```bash
cat CodeCracker.part-00 CodeCracker.part-01 > CodeCracker.AppImage
```

Now we have one normal AppImage.

### Step 2: Extract the AppImage

```bash
7z.exe l CodeCracker.AppImage
7z.exe x -y -oextracted CodeCracker.AppImage
```

We are looking for Electron files. Electron apps keep their own code in:

```text
resources/app.asar
```

### Step 3: Open the ASAR archive

`app.asar` is not a normal zip. 7-Zip does not open it, but its header is simple. The first bytes are:

```text
04 00 00 00 10 08 00 00 0c 08 00 00 06 08 00 00 7b 22 ...
```

Meaning:

- `04 00 00 00` = ASAR marker
- `0x810` = size of the header pickle
- `0x80c` = length of the header string
- `0x806` = length of the JSON text
- then the JSON starts with `{"files":...`

The JSON lists every file with a `size` and `offset`. File data begins at `8 + header_size = 2072`.

A short Python script walks the JSON and writes out each file. The interesting ones are:

```text
package.json
src/index.html
src/main.js
src/renderer.js
src/styles.css
src/art/door.webp
src/art/handle.webp
```

### Step 4: Read `renderer.js`

At the top we find:

```javascript
const sealedFlag = [
  0x47, 0x5a, 0x55, 0x58, 0x5e, 0x5d, 0x55, 0x46,
  0x55, 0x47, 0x49, 0x47, 0x07, 0x5e, 0x53, 0x04,
  0x5f, 0x03, 0x6b, 0x46, 0x00, 0x6b, 0x46, 0x58,
  0x07, 0x6d, 0x53, 0x46, 0x01, 0x47, 0x6b, 0x40,
  0x00, 0x04, 0x59, 0x01, 0x07, 0x4f
];

function decodeFlag(code) {
  const bytes = sealedFlag.map((byte, i) => byte ^ code.charCodeAt(i % code.length));
  return String.fromCharCode(...bytes);
}
```

So the flag is hidden by XORing each byte with one digit of the three-digit code, repeated over and over.

### Step 5: Find what success looks like

Later in the file:

```javascript
const contents = decodeFlag(code);
if (!contents.startsWith('she')) {
  // show "Locked. Try another combination."
  return;
}
```

The only check is that decoded text starts with `she`. That is enough to brute force every code from `000` to `999`.

### Step 6: Try all 1000 codes

```python
sealed = [
  0x47,0x5a,0x55,0x58,0x5e,0x5d,0x55,0x46,
  0x55,0x47,0x49,0x47,0x07,0x5e,0x53,0x04,
  0x5f,0x03,0x6b,0x46,0x00,0x6b,0x46,0x58,
  0x07,0x6d,0x53,0x46,0x01,0x47,0x6b,0x40,
  0x00,0x04,0x59,0x01,0x07,0x4f
]

for n in range(1000):
    code = f"{n:03d}"
    text = "".join(chr(b ^ ord(code[i % 3])) for i, b in enumerate(sealed))
    if text.startswith("she"):
        print(code, text)
```

Output:

```text
420 shellmates{w3lc0m3_t0_th3_cr3w_r00k13}
```

### Step 7: Confirm in the app

Putting `420` into the three wheels and pulling the handle unlocks the vault and shows the same flag.

## Flag

```text
shellmates{w3lc0m3_t0_th3_cr3w_r00k13}
```

## Explanation for a kid

The app hides the flag behind a secret decoder ring. Each character of the flag was mixed with a digit from a three-digit code. The mixing is called XOR: it changes a number using another number, and doing it again with the same number changes it back.

We could not know the code, but there are only 1000 possible codes: `000`, `001`, ..., `999`. A computer can try all of them faster than you can count to ten. For each guess it decodes the hidden message and checks whether it begins with "she". Only one guess works: `420`.

That guess is the combination to the vault, and it reveals the flag.
