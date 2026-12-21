p = sum(A[i] << (32 * i) for i in range(16))
q = sum(Bw[i] << (32 * i) for i in range(16))
if p * q == n:
    solutions.append((p, q))
