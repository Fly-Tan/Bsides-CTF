p = ...
R.<x> = GF(p)[]
f = ...
g = gcd(f, f.derivative())
h = f // (g**2)

N = p
for r, _ in g.roots():
    a = h(r)
    if a == 0:
        chi = 0
    else:
        chi = 1 if a.is_square() else -1
    N -= chi

print(N)
