import random

seed = 0
with open("IBMbits3_debiased.txt",'r') as f:
    seed = int(f.read().strip(), 2)
    print("The seed is big")
random.seed(seed)

bits = [str(random.randint(0, 1)) for _ in range(1_000_000)]
with open("bits_from_random_bits.txt",'w') as f:
    f.write("".join(bits))