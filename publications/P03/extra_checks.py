"""Small independent tests of (5) and the label argument. No general proof."""
from itertools import product
from math import gcd


# Coefficient tuples over F_3, starting with the constant term.
def multiply(a, b):
    result = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            result[i+j] = (result[i+j] + x*y) % 3
    return tuple(result)


def trim(poly):
    while poly and not poly[-1]:
        poly = poly[:-1]
    return poly


def initial_forms():
    # If deg f <= 2 then deg f(1+Wf^2) <= 7. A sum of two squares
    # over F_3 has no leading cancellation. Degrees <= 3 suffice for g,k.
    squares = {multiply(a, a) for a in product(range(3), repeat=4)}
    sums = {trim(tuple((x+y) % 3 for x,y in zip(a,b)))
            for a in squares for b in squares}
    seen = 0
    for coeffs in product(range(3), repeat=3):
        f = trim(coeffs)
        if not f:
            continue
        rhs = multiply(f, (1,) + multiply(f, f))
        for unit in (1, 2):
            for delta in (0, 1):
                if delta and rhs[0]:
                    continue  # RHS not divisible by W
                assert multiply(rhs[delta:], (unit,)) not in sums
                seen += 1
    assert seen == 68
    print("Equation (5), deg f <= 2: 68 exclusions after divisibility test")


def check_labels():
    labels = set()
    groups = set()
    for x in range(1, 71):
        for d in range(x):
            h = x-d
            for b in range(d+1):
                for a in range(b+1):
                    c = x**3 - d**3 - b**3 - a**3
                    s = a+b
                    L = 4*c - h**3
                    if L == 0 or s**3 < 2*abs(L) or h*s < 36:
                        continue
                    X, Y = h*(x+d), b-a
                    D, M = h*s, h*(s**3 + L)//3
                    assert X*X - D*Y*Y == M
                    g = gcd(X,Y)
                    m = M//(g*g)
                    r = X//g * pow(Y//g, -1, m) % m
                    assert (r*r-D) % m == 0
                    label = (h,c,s,g,r)
                    assert label not in labels
                    labels.add(label)
                    groups.add((h,c,s))
    assert (len(labels), len(groups)) == (137349, 127492)
    print("H <= 70: 137349 distinct labels in 127492 groups (h,c,s)")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    initial_forms()
    check_labels()
