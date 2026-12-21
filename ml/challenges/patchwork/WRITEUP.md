# 08 — Patchwork (ML / Privacy, Medium)

**Flag:** `shellmates{gr4d13nts_n3v3r_f0rg3t}`

> Ten clients each trained a model on one private 32×32 image patch and sent back only their **gradient**. We reconstruct each private image from its gradient using **iDLG (Deep Leakage from Gradients)**, then assemble the patches into a picture that spells the flag.

---

## 1. The challenge

Files (see `challenges/patchwork_*`): a LeNet-style model (`client.py`), the shared `global.pt` weights, and 10 gradient files in `updates/` with random names. The brief (`BRIEF.md`) hints at "Deep Leakage from Gradients" and jigsaw puzzles.

Each client did:

```python
def local_update(net, patch, position):
    loss = F.cross_entropy(net(patch), torch.tensor([position]))
    return list(torch.autograd.grad(loss, net.parameters()))
```

So each update is the gradient of a cross-entropy loss on **one image** labeled with its **position** (0–9). We must recover the images.

## 2. The idea (explain it like a kid)

A gradient is like a "how should I change the model to fit this picture?" note. Surprisingly, that note contains enough clues to draw the picture back.

The key trick from **iDLG**: for a cross-entropy loss, the gradient of the **last layer's bias** tells you which class the picture belongs to (the label). More importantly, for the true label `c`, the feature vector `h` of the last layer satisfies:

```
h = dW[c] / db[c]
```

where `dW[c]` and `db[c]` are rows of the last-layer weight/bias gradients. Once we know the label and this `h`, we can **optimize** a fake image `x` (starting from zeros) until its model features match `h`. What comes out is essentially the original image.

## 3. Step-by-step solution

### Step 1 — Recover the label

From the last-layer bias gradient `db`, the true class is the one with the largest magnitude (iDLG):

```python
db = grads[-1]                 # last bias gradient
c  = int(db.abs().argmax())    # true label (position)
```

### Step 2 — Compute the target feature vector

```python
dW = grads[-2]                 # last weight gradient (shape [10, features])
h  = dW[c] / db[c]             # analytic last-layer feature
```

### Step 3 — Optimize a dummy image to match

Start with `x = zeros(1,1,32,32)` and use L-BFGS to minimize the distance between the model's last-layer feature of `x` and `h` (plus a small gradient-matching term):

```python
z = torch.nn.Parameter(torch.zeros(1,1,32,32))
opt = torch.optim.LBFGS([z], max_iter=50, lr=1.0, line_search_fn='strong_wolfe')

def closure():
    opt.zero_grad()
    feat = model_features(net, z)      # features before last layer
    loss = F.mse_loss(feat, h)
    loss.backward()
    return loss

for _ in range(steps):
    opt.step(closure)

x = z.detach().clamp(0,1)
```

Save each recovered `x` as a PNG. The full script is `scripts/patchwork_recover.py`.

### Step 4 — Assemble the jigsaw

The 10 patches correspond to positions 0–9 (recovered labels). Arrange them in the shape suggested by the provided grids (`grid_10x1.png`, `grid_2x5.png`, `grid_5x2.png`). The 10×1 strip (`challenges/../grid_10x1.png` style) shows a readable string.

Reading the assembled image gives the flag:

```
shellmates{gr4d13nts_n3v3r_f0rg3t}
```

## 4. Under the hood

- `cross_entropy` gradient w.r.t. the logits is `softmax(logits) − onehot(label)`. Since the model was trained on the correct label, the gradient pattern reveals the label.
- iDLG exploits the fact that if you assume the correct label, the feature vector can be **computed directly** from the last-layer gradients (no search over labels needed).
- Gradient inversion is an optimization problem: many images could produce similar features, but starting from zeros and matching the analytic `h` converges to a recognizable image.
- This is a real privacy concern in **federated learning**: sharing gradients is not the same as sharing nothing.

## 5. Complete workflow

1. Load `global.pt` into the `LeNet` from `client.py`.
2. For each file in `updates/`:
   a. Load the gradient list.
   b. Recover label `c = argmax|db|`.
   c. Compute `h = dW[c]/db[c]`.
   d. Optimize a dummy image from zeros to match `h` (L-BFGS).
   e. Save as PNG.
3. Arrange the 10 patches by their recovered labels into a grid.
4. Read the string → flag.

## 6. Lesson learned

- Gradients leak training data — a major issue for federated/private ML.
- iDLG makes the attack simple and deterministic when the label can be inferred from the bias gradient.
- Defenses include gradient noise, clipping, compression, or secure aggregation.

## 7. Why a laptop is enough

The model is tiny (three small conv layers), images are 32×32, and there are only 10 of them. A few thousand L-BFGS steps per patch on CPU finishes in a couple of minutes.
