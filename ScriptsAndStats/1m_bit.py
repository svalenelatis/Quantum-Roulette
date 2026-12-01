#import quantRoulette.random_module
from qiskit_ibm_runtime import QiskitRuntimeService
import random
import math
import numpy as np
# THIS SECTION GETS A PREVIOUSLY RUN JOB AND WRITES TO A TXT FILE- RENAME THE FILE TO NOT OVERWRITE THE PREVIOUS FILE

service = QiskitRuntimeService(
    channel='ibm_quantum_platform',
    instance='crn:v1:bluemix:public:quantum-computing:us-east:a/98903217824a4a1da4a369b80da67701:b2772d37-87a8-4ba7-b64c-a44ed0bd0230::'
)
job = service.job('dc7erolhdvas73bu0sj0')
bitstring = job.result()[0].data.c.get_bitstrings()
bitstring = "".join(bitstring)
bitstring = list(bitstring)
with open("IBMbits3.txt", "w") as f:
    f.write("".join(bitstring))
print("Bitstring written to IBMbits3.txt")
""" 
"""

""" THIS SECTION GENERATES 1 MILLION BITS FROM AN IBM QUANTUM COMPUTER
q = random_module.QuantumRNG(1_000_000, sim=False)
# this will send a real quantum circuit to an IBM backend for execution
# this may take some time to complete
# we will need to async wait until the job completes


print(len(q.bank))
print(q.bank[:10])



def generate_bits_with_random():
    for i in range(3):
        with open(f"random_bits_{i}.txt", "w") as f:
            bits = [str(random.randint(0, 1)) for _ in range(1_000_000)]
            f.write("".join(bits))
        print(f"Random bits written to random_bits_{i}.txt")
    print("Random bits generation complete.")

generate_bits_with_random()
""" 