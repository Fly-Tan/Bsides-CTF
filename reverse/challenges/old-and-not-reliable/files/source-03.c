uint8_t k = ((i << 5) - i) ^ header[0x0b];   // i.e. 31*i ^ seed
for (j = 0; j < len; j++) {
    data[j] ^= k;
    k = k * 13 + 0x5b;                        // modulo 256
}
