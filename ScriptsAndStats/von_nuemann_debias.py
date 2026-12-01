import numpy as np

# We'll Von Neumann debias a bitstring by processing pairs of bits and keeping only 01 and 10 pairs.

def von_neumann_debias(bitstring: str) -> str:
    bits = np.frombuffer(bitstring.encode(), dtype=np.uint8) - ord("0")
    pairs = bits.reshape(-1, 2)
    valid = pairs[:, 0] != pairs[:, 1]
    return "".join(map(str, pairs[valid, 0]))

with open("IBMbits3.txt", "r") as file:
    bitstring = file.read().strip()
    debiased_bits = von_neumann_debias(bitstring)
    with open("IBMbits3_debiased.txt", "w") as file:
        file.write(debiased_bits)