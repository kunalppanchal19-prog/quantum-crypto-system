# entanglement.py
# A simple 2-qubit entanglement system built with NumPy.
# With 2 qubits, the state needs 4 numbers, one for each combination:
#   |00>, |01>, |10>, |11>
# So the state is a 4-element vector of complex amplitudes.

import numpy as np  # NumPy gives us matrices, tensor products, and randomness

# The starting state |00>: 100% chance of being "00", 0% for the rest.
# Order of slots: [ |00>, |01>, |10>, |11> ]
STATE_00 = np.array([1, 0, 0, 0], dtype=complex)

# The CNOT (controlled-NOT) gate for 2 qubits.
# It flips the SECOND qubit only when the FIRST qubit is 1.
# That is why the last two rows are swapped compared to the identity matrix.
CNOT = np.array([[1, 0, 0, 0],
                 [0, 1, 0, 0],
                 [0, 0, 0, 1],
                 [0, 0, 1, 0]], dtype=complex)

# The single-qubit Hadamard gate, which creates superposition.
H = (1 / np.sqrt(2)) * np.array([[1, 1],
                                 [1, -1]], dtype=complex)

# The 2x2 identity matrix, which leaves a qubit unchanged.
I = np.array([[1, 0],
              [0, 1]], dtype=complex)

# Build a gate that applies Hadamard to the FIRST qubit and does nothing
# to the second qubit. np.kron is the "tensor product": it combines two
# small gates into one bigger 4x4 gate for the 2-qubit system.
H_first = np.kron(H, I)


def make_bell_state():
    """Create a Bell state (a famous entangled 2-qubit state)."""
    # Step 1: start from |00>.
    state = STATE_00

    # Step 2: put the first qubit into superposition with H_first.
    # The @ symbol means matrix multiplication in NumPy.
    state = H_first @ state

    # Step 3: apply CNOT to entangle the two qubits together.
    state = CNOT @ state

    # Return the final 4-element state vector.
    return state


def measure_bell(state, shots):
    """Measure a 2-qubit state 'shots' times and count the outcomes."""
    # The probability of each outcome is its amplitude squared.
    # abs() handles complex numbers correctly.
    probabilities = [abs(amp) ** 2 for amp in state]

    # A lookup table that maps slot numbers to readable labels.
    labels = {0: '00', 1: '01', 2: '10', 3: '11'}

    # Start a counter dictionary with all outcomes at zero.
    counts = {'00': 0, '01': 0, '10': 0, '11': 0}

    # Randomly pick a slot (0,1,2,3) 'shots' times, weighted by probability.
    # size=shots tells np.random.choice to make that many picks at once.
    results = np.random.choice([0, 1, 2, 3], p=probabilities, size=shots)

    # Count how many times each outcome appeared.
    for r in results:
        label = labels[r]   # turn the number into '00'/'01'/'10'/'11'
        counts[label] += 1  # add 1 to the matching counter

    # Return the totals, e.g. {'00': 503, '01': 0, '10': 0, '11': 497}.
    return counts


# This block only runs when you run the file directly (python entanglement.py).
if __name__ == "__main__":
    # Step 1: create the Bell (entangled) state.
    state = make_bell_state()

    # Step 2: print the 4 amplitudes nicely.
    print("Bell state amplitudes:")
    print(f"  |00> = {state[0]}")
    print(f"  |01> = {state[1]}")
    print(f"  |10> = {state[2]}")
    print(f"  |11> = {state[3]}")

    print()  # blank line to separate the output

    # Step 3: measure the entangled state 1000 times.
    shots = 1000
    counts = measure_bell(state, shots)

    # Step 4: print the counts.
    # Because the qubits are entangled, we expect only '00' and '11'
    # (roughly 500 each), and almost never '01' or '10'.
    print(f"Measured {shots} times:")
    print(f"  00: {counts['00']} times")
    print(f"  01: {counts['01']} times")
    print(f"  10: {counts['10']} times")
    print(f"  11: {counts['11']} times")
