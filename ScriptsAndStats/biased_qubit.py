import math

# After measuring superpositioned qubits, our bitstrings are not completely random.
# This script will demonstrate attempting to find the biased qubit, and 'de-biasing' a bit string
# Bitstrings are made up of 32 qubits measured in superposition, and concatenated to form a single bit string.
# We can get the bitstring from each single qubit by taking the first, thirty-third, and so on.
# This allows us to analyze the bias of each qubit individually.

def extract_qubit_bits(bitstring: str, qubit_index: int) -> str:
    """Extract the bits corresponding to a specific qubit from the concatenated bitstring."""
    return bitstring[qubit_index::32]

def analyze_qubit_bias(bitstring: str, qubit_index: int) -> dict:
    """Analyze the bias of a specific qubit by counting the number of 1s and 0s."""
    bits = extract_qubit_bits(bitstring, qubit_index)
    ones = bits.count('1')
    zeros = bits.count('0')
    total = ones + zeros
    bias = (ones - zeros) / total if total > 0 else 0
    return {"qubit_index": qubit_index, "ones": ones, "zeros": zeros, "bias": bias}

files = ["IBMbits1.txt", "IBMbits2.txt", "IBMbits3.txt"]

one_million_bits = open(files[2]).read()
biases = {}
for qubit in range(32):
    biases[qubit] = analyze_qubit_bias(one_million_bits, qubit)
    print(biases[qubit])

# Qubit one shows a 6 percent bias!! We'll flag each bias > 3 percent absolute value from 0

print("Flagged qubits with bias > 3%:")
for qubit, bias_info in biases.items():
    if abs(bias_info["bias"]) > 0.035:
        print(qubit, bias_info)

# What happens to our data set if we remove the biased qubit?
def remove_qubit(bitstring: str, qubit_index: int) -> str:
    """Remove the bits corresponding to a specific qubit from the concatenated bitstring."""
    return bitstring[:qubit_index] + bitstring[qubit_index + 1:]


# We'll now remove each of qubit ones results, starting from the highest index to avoid shifting the remaining qubit indices.
for bit in range(len(one_million_bits),0, -32):
    one_million_bits = remove_qubit(one_million_bits, bit)

print(len(one_million_bits))
with open("IBMbits2_debiased.txt", "w") as file:
    file.write(one_million_bits)

"""
`
debiased_bits = remove_qubit(one_million_bits, 1)
print("Removed qubit 1, biases are now:")
for qubit in range(31):
    print(analyze_qubit_bias(debiased_bits, qubit))
with open("IBMbits2_debiased.txt", "w") as file:
    file.write(debiased_bits)

"""