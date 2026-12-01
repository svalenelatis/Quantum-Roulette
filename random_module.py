from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit_ibm_runtime import QiskitRuntimeService
from qiskit.transpiler import generate_preset_pass_manager
from qiskit_ibm_runtime import SamplerV2 as Sampler

class QuantumRNG:
    # Quantum Random Number Generator class using IBM Quantum backend or simulation
    # Supports both real quantum hardware and local simulation via AerSimulator
    # Prefer 1m_bits based methods for efficiency and actual IBM backend execution
    def __init__(self,size = 1_000_000,sim = True):
        #size overridden to 1m at default, though not enforced for backwards compatibility
        self.size = size # amount of bits the QRNG will hold for random generation
        self.bank = []
        self.sim = sim
        self.waiting = True
        self.last_bits = []    # bits drawn from the bank during the most recent random() call
        self.banks_generated = 0  # how many times a quantum circuit has been run to fill the bank
        if size == 1_000_000:
            self._1m_bank()
        elif size > 1_000:
            print("Large bank size requested, this may take a while...(also might fail)")
            self._refresh_bank()
        else:
            self._refresh_bank()
        
        #self.service = service

    def _get_bit_string(self,amt):
        #deprecated in favor of _get_1m_bits for efficiency, and actual IBM backend execution
        circ = QuantumCircuit(amt,amt)
        circ.h(range(amt))
        circ.measure(range(amt),range(amt))
        if self.sim:
            backend = AerSimulator()
        else:
            pass
            backend = AerSimulator()
            #TODO run on actual IBM backend for final project
        job = backend.run(circ,shots=1)
        results = job.result()
        return list(dict(results.get_counts()).keys())[0] #format result to bitstring

    def _get_1m_bits(self):
        #internal helper that generates 1 million bits, but this time with memory enabled for efficiency
        self.waiting = True
        circ = QuantumCircuit(32,32)
        circ.h(range(32))
        circ.measure(range(32),range(32))
        if self.sim:
            backend = AerSimulator()
            job = backend.run(circ,shots=31250,memory=True).result()
            results = [x for x in job.get_memory()]
            #concatenate bits
            cat_bits = "".join(results)
            list_bits = list(cat_bits)
            return list_bits
        else:
            service = QiskitRuntimeService()
            backend = service.least_busy(simulator=False, operational=True)
            # Convert to an ISA circuit and layout-mapped observables.
            pm = generate_preset_pass_manager(backend=backend, optimization_level=1)
            isa_circuit = pm.run(circ)
            sampler = Sampler(mode=backend)
            job = sampler.run([isa_circuit], shots=31250)
            pub_result = job.result()[0].data.c.get_bitstrings()
            cat_bits = "".join(pub_result)
            list_bits = list(cat_bits)
            #return the list of bits
            return list_bits
        


    def _refresh_bank(self):
        if self.size == 1_000_000:
            self._1m_bank()
        else:
            print("Warn: Using deprecated _get_bit_string, these will be simulated qubits. Consider setting size to 1_000_000 for efficiency and actual IBM backend execution.")
            for b in self._get_bit_string(self.size - len(self.bank)):
                self.bank.append(b)
        self.banks_generated += 1
        self.waiting = False

    def _1m_bank(self):
        self.bank = self._get_1m_bits()

    def get_bits(self, amt):
        if amt > len(self.bank):
            self._refresh_bank()
        return [self.bank.pop() for _ in range(amt)]


    def random(self, i1=0,i2=8):
        #implements the Lumbroso's Fast Dice Roller algorithm with bits from the bank
        # i2 HAS to be a positive integer, and i1 has to be less than i2
        if i1 > i2:
            raise ValueError("Failed random draw. The first argument must be less than the second.")
        self.last_bits = []
        v = 1
        c = 0
        #first, normalize range to 0
        delta = i1
        n = i2 - delta + 1
        #we're now generating a random value from 0 to n
        #Lumbroso's Fast Dice Roller
        while(True):
            if (not self.bank):
                #print("Bank ran out mid-roll, regenerating...")
                self._refresh_bank()
                #print("New bank acquired: ",self.bank)
            b = self.bank.pop()
            self.last_bits.append(b)
            #print("Drew a ",b)
            v = 2*v
            c = 2*c + int(b)
            if(v >= n): #if our possible states is at, or exceeds, our ceiling
                if(c < n): #if we have a valid value
                    #print(f"Accepted {c}, returning {c+delta}")
                    return c + delta #return with removed delta
                #print(f"Rejecting value. v: {v}, c: {c}, ceiling: {ceiling}") #if no balid value, reject and roll-down
                v -= n
                c -= n


"""
q = QuantumRNG(20,True)
#print(q.bank)
results = {}
test = 10
results = {str(x+1): 0 for x in range(test)}
times = 10000
for x in range(times):
    result = q.random(1,test)
    results[str(result)] += 1

print(results)
probability = {k: v/times for k,v in results.items()}
print(probability)

# compare chisquare test of random values
vals = {str(x+1): 0 for x in range(test)}
for x in range(times):
    vals[str(random.randint(1,test))] += 1
print(chisquare(list(vals.values())))

print(chisquare(list(results.values())))
"""