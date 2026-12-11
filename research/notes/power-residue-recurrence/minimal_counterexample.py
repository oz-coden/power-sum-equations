#!/usr/bin/env python3
"""Standalone exact counterexample; Python standard library only."""
import json


def main():
    p, k, e = 2, 2, 3
    images = {j: sorted({pow(x, k, p**j) for x in range(p**j)})
              for j in range(e + 1)}
    counts = {j: len(image) for j, image in images.items()}
    lhs = counts[e]
    rhs = p * counts[e-1] + counts[e-k] - p * counts[e-k-1]
    if images != {0: [0], 1: [0, 1], 2: [0, 1], 3: [0, 1, 4]}:
        raise ValueError('Unexpected exact image')
    if (lhs, rhs) != (3, 4):
        raise ValueError('Counterexample not reproduced')
    return {'p': p, 'k': k, 'e': e, 'images': images, 'counts': counts,
            'left': lhs, 'right': rhs, 'difference': lhs-rhs,
            'scope': 'one exact counterexample; not a uniqueness proof'}


if __name__ == '__main__':
    print(json.dumps(main(), indent=2))
