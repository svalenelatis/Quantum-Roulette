import random
import time

start = time.perf_counter()

one_million_bits = ''.join(random.choice('01') for _ in range(1_000_000))
elapsed = time.perf_counter() - start
print(f"Time taken to generate 1 million bits: {elapsed:.4f} seconds")
print(f"Semi-random bits per second: {1_000_000 / elapsed:.2f}")
