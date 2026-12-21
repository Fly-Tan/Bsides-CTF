import numpy as np
import numpy.fft as fft

blob = open("buffer_A.bin", "rb").read()
arr = np.frombuffer(blob, dtype="<u4")

# non-white mask: white is 0xFFFFFFFF in this buffer
mask = (arr != 0xFFFFFFFF).astype(np.float32)

m = mask[:4_000_000]
m = m - m.mean()

n = 1
while n < 2 * len(m):
    n <<= 1

F = fft.rfft(m, n)
ac = fft.irfft(F * np.conj(F), n)[:6000]
ac /= ac[0]

peaks = []
for lag in range(200, 5000):
    if ac[lag] > ac[lag - 1] and ac[lag] >= ac[lag + 1] and ac[lag] > 0.05:
        peaks.append((float(ac[lag]), lag))

peaks.sort(reverse=True)
print(peaks[:10])
