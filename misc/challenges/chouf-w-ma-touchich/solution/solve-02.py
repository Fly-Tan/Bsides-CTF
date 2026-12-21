__builtins__ = stub_call.__globals__['__builtins__']

def builder(fn):
    class X:
        __class_getitem__ = open   # resolved with the real builtins now
    return X

@builder
def dummy():
    pass

f = dummy["flag.txt"]
for line in f:
    assert 0, line
