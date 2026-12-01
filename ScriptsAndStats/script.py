import math
import random
from collections import Counter

import numpy as np
from scipy.stats import chisquare
from math import erfc


# ---------- helpers ----------
def to_array(bitstring: str) -> np.ndarray:
    """'0101...' -> numpy array of 0/1 ints."""
    return np.frombuffer(bitstring.encode(), dtype=np.uint8) - ord('0')


# ---------- Test 1: frequency (monobit), NIST SP 800-22 sec 2.1 ----------
def monobit_test(bits: np.ndarray):
    n = len(bits)
    S = np.sum(2 * bits.astype(np.int64) - 1)      # +1 for each 1, -1 for each 0
    s_obs = abs(S) / math.sqrt(n)                  # z-score
    p = math.erfc(s_obs / math.sqrt(2))                 # two-sided p-value
    return {"ones": int(bits.sum()), "n": n, "S": int(S), "z": s_obs, "p": p}


# ---------- Test 2: runs, NIST SP 800-22 sec 2.3 ----------
def runs_test(bits: np.ndarray):
    n = len(bits)
    pi = bits.mean()
    tau = 2 / math.sqrt(n)
    if abs(pi - 0.5) >= tau:                       # prerequisite: monobit must roughly pass
        return {"pi": pi, "p": 0.0, "note": "failed frequency prerequisite"}
    V = 1 + int(np.count_nonzero(bits[1:] != bits[:-1]))   # runs = transitions + 1
    expected = 2 * n * pi * (1 - pi)
    p = math.erfc(abs(V - expected) / (2 * math.sqrt(2 * n) * pi * (1 - pi)))
    return {"pi": pi, "runs": V, "expected_runs": expected, "p": p}


# ---------- Test 3: serial / block test (non-overlapping m-bit blocks) ----------
def block_test(bits: np.ndarray, m: int = 2):
    n_blocks = len(bits) // m
    blocks = bits[: n_blocks * m].reshape(n_blocks, m)
    values = blocks @ (1 << np.arange(m - 1, -1, -1))     # each block -> integer 0..2^m-1
    counts = np.bincount(values, minlength=2 ** m)
    stat, p = chisquare(counts)                            # expected = n_blocks / 2^m each
    return {"m": m, "counts": counts.tolist(), "chi2": stat, "df": 2 ** m - 1, "p": p}


# ---------- Test 4: dice via Fast Dice Roller ----------
def fast_dice_roller(bit_iter, n):
    """Uniform integer in [0, n) from a stream of bits."""
    v, c = 1, 0
    while True:
        v = 2 * v
        c = 2 * c + next(bit_iter)
        if v >= n:
            if c < n:
                return c
            v -= n
            c -= n


def dice_test(bits: np.ndarray, faces: int = 10):
    it = iter(bits.tolist())
    rolls = []
    try:
        while True:
            rolls.append(fast_dice_roller(it, faces) + 1)
    except StopIteration:            # ran out of bits; last partial roll is discarded
        pass
    counts = Counter(rolls)
    obs = [counts[f] for f in range(1, faces + 1)]
    stat, p = chisquare(obs)
    return {"rolls": len(rolls), "bits_per_roll": len(bits) / len(rolls),
            "counts": obs, "chi2": stat, "df": faces - 1, "p": p}


def run_all(name, bitstring):
    bits = to_array(bitstring)
    print(f"\n===== {name} ({len(bits):,} bits) =====")
    print("monobit:", monobit_test(bits))
    print("runs:   ", runs_test(bits))
    for m in (2, 3, 4):
        print(f"block m={m}:", block_test(bits, m))
    for faces in (6, 10):
        print(f"d{faces}:", dice_test(bits, faces))


if __name__ == "__main__":
    N = 1_000_000
    py_bits = format(random.getrandbits(N), f"0{N}b")
    run_all("python random", py_bits)

    with open("IBMbits1.txt", "r") as f:
        run_all("IBM bits 1", f.read().strip())
    with open("IBMbits2.txt", "r") as f:
        run_all("IBM bits 2", f.read().strip())
    with open("IBMbits3.txt", "r") as f:
        run_all("IBM bits 3", f.read().strip())
    with open("IBMbits1_debiased.txt", "r") as f:
        run_all("IBM bits 1 debiased", f.read().strip())
    with open("IBMbits2_debiased.txt", "r") as f:
        run_all("IBM bits 2 debiased", f.read().strip())
    with open("IBMbits3_debiased.txt", "r") as f:
        run_all("IBM bits 3 debiased", f.read().strip())
    with open("bits_from_random_bits.txt", "r") as f:
        run_all("bits from random bits", f.read().strip())
    