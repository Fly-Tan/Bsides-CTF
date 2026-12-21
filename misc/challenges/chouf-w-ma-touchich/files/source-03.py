def b_import(fn):
    class Y:
        __class_getitem__ = __import__
    return Y

@b_import
def z(): pass

os = z["os"]
