def affine_solutions(partic, basis):
    sols = [partic]
    for vec in basis:
        sols = sols + [s ^ vec for s in sols]
    return sols
