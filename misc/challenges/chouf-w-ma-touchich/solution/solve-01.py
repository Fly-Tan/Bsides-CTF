class X:
    __class_getitem__ = open

f = X["flag.txt"]
for line in f:
    assert 0, line
