for tup in itertools.product(alpha, repeat=4):
    s = ''.join(tup)
    if hashlib.md5(s.encode()).hexdigest() == 'c509fdd0714e635f19595cb161253ef5':
        print(s)
