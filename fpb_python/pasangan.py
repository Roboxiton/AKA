"""Pembentukan pasangan input (a, b) dari ukuran input n = min(a, b).
Python memakai bilangan bulat tak terbatas, jadi tidak ada risiko integer overflow."""
import random

from fpb_iteratif import fpb as _fpb_it
import fpb_iteratif as _it


def best(n):
    """a = 2n, b = n: sisa langsung 0 (satu modulo)."""
    return 2 * n, n


def worst(n):
    """Dua bilangan Fibonacci berurutan (F(k+1), F(k)) dengan F(k) terbesar yang <= n."""
    p, q = 1, 1
    while p + q <= n:
        p, q = q, p + q
    return p + q, q


def average(n):
    """101 pasangan acak (seed tetap) dengan b = n dan n < a < 2n; dipakai yang bermodulo median."""
    if n < 3:
        return 2 * n, n
    rng = random.Random(12345 + n)
    kandidat = []
    for _ in range(101):
        a = n + 1 + rng.randrange(n - 1)
        _it.jumlah_modulo = 0
        _fpb_it(a, n)
        kandidat.append((_it.jumlah_modulo, a))
    kandidat.sort()
    return kandidat[50][1], n


KASUS = {"best": best, "average": average, "worst": worst}
