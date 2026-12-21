# Patchwork

Ten clients trained the same model for one round. Each one worked on a single picture and sent back a single gradient.

- `client.py`: the code they ran
- `global.pt`: the weights they all started from
- `updates/`: what they sent back, under random names

Know these before you start:

- Why a gradient computed on one example says so much about that example.
- What cross-entropy does to the last layer, for the right class and for all the others.
- Why a search that starts from noise does not always arrive.

A laptop CPU is enough.

## Reading

- B. McMahan, E. Moore, D. Ramage, S. Hampson, B. Agüera y Arcas. [Communication-Efficient Learning of Deep Networks from Decentralized Data](https://arxiv.org/abs/1602.05629). 2017.
- L. Zhu, Z. Liu, S. Han. [Deep Leakage from Gradients](https://arxiv.org/abs/1906.08935). 2019.
- B. Zhao, K. R. Mopuri, H. Bilen. [iDLG: Improved Deep Leakage from Gradients](https://arxiv.org/abs/2001.02610). 2020.
- M. Noroozi, P. Favaro. [Unsupervised Learning of Visual Representations by Solving Jigsaw Puzzles](https://arxiv.org/abs/1603.09246). 2016.
